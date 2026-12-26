---
trigger: glob
globs: "**/services.py, **/transitions.py, **/sla.py, **/choices.py, apps/applications/models.py"
description: Ariza status mashinasi, take/assign concurrency, audit log va SLA qoidalari
---

# Status, tarix va SLA (README §7, §9, §30)

## O'tishlar — yagona manba `apps/applications/transitions.py`

```python
ALLOWED_TRANSITIONS = {
    Status.NEW:       {Status.IN_REVIEW},
    Status.IN_REVIEW: {Status.NEED_INFO, Status.APPROVED, Status.REJECTED},
    Status.NEED_INFO: {Status.IN_REVIEW, Status.REJECTED},
    Status.APPROVED:  {Status.COMPLETED},
    Status.REJECTED:  set(),
    Status.COMPLETED: set(),
}
```

- `need_info → in_review` — FAQAT ariza egasi, `provide_info` servisi orqali (`change-status` orqali emas).
- Ruxsatsiz o'tish → `BusinessError("invalid_status_transition", ..., 409)`.

## `change_status` majburiy tartibi

1. `transaction.atomic()` + `Application.objects.select_for_update().get(pk=...)`
2. Ruxsat (`CanManageApplication`) → 403/404
3. `new_status in ALLOWED_TRANSITIONS[current]` → aks holda 409
4. Majburiy maydonlar: `rejected` → `reason`, `need_info` → `comment` → 400
5. `new → in_review`: `assigned_to` bo'lishi shart → 400 `not_assigned`
6. Timestamp'lar: `reviewed_at` (birinchi `in_review`), `resolved_at` (`approved`/`rejected`),
   `closed_at` (`completed`/`rejected`); `rejected` da `rejection_reason` saqlanadi
7. `ApplicationHistory(action="status_changed", from_status, to_status, actor, note)`
8. `comment` bo'lsa — `ApplicationComment` (need_info savoli user'ga ochiq izoh)
9. `approved`/`rejected` → `sla_met = resolved_at <= sla_deadline`
10. `transaction.on_commit(lambda: notify_status_changed.delay(app.id))`

## `take` — race condition'siz (BR-17)

```python
updated = Application.objects.filter(
    pk=app.pk, assigned_to__isnull=True, status=Status.NEW, department_id=actor.department_id,
).update(assigned_to=actor)
if updated == 0:
    raise BusinessError("already_assigned", "Ariza allaqachon boshqa xodimga biriktirilgan.", 409)
```

Keyin `assigned` tarix yozuvi + `notify_assigned` (`on_commit`).

## `assign`

- Maqsad operator: o'sha bo'lim (`assignee_wrong_department`), `is_active` (`assignee_inactive`),
  roli `operator` (yoki manager).
- Tarix: `action="assigned"`, `details={"from_assignee": old_id, "to_assignee": new_id}`.

## Audit log (BR-5)

- `ApplicationHistory` — faqat `services.py` (va `check_sla_overdue` task) ichida yaratiladi.
- Update/delete endpointi YO'Q; Django Admin'da `has_change_permission`/`has_delete_permission` → `False`.
- Admin'da `Application.status` — `readonly_fields`.
- `action` qiymatlari: `created`, `updated`, `status_changed`, `assigned`, `priority_changed`,
  `info_provided`, `sla_breached`. Tizim amali → `actor=None`.

## SLA (`apps/applications/sla.py`)

- Yaratishda: `sla_deadline = created_at + timedelta(hours=settings.SLA_HOURS[priority])`.
- `change_priority`: `sla_deadline = created_at + SLA_HOURS[yangi]`, tarix `priority_changed`.
- Qaror (`approved`/`rejected`) → SLA to'xtaydi, `sla_met` hisoblanadi.
- Javobda: `sla_deadline`, `is_overdue`, `time_left_seconds` (manfiy = kechikkan).
- `check_sla_overdue` (Beat, har 10 daqiqa): `status in (new, in_review, need_info)`,
  `is_overdue=False`, `sla_deadline < now` → bitta `update(is_overdue=True)` →
  har biriga `sla_breached` tarix → managerga T7, **bir ariza uchun bir marta**.

## TAQIQLANADI

- Servisdan tashqarida `Application.objects.filter(...).update(status=...)`.
- `status` ni serializer `save()` yoki oddiy `PATCH` orqali o'zgartirish.
- SLA soatlarini kodga qattiq yozish.
- E1 (SLA pauza), E2 (avto-rad), E3 (`withdrawn`) — foydalanuvchi so'ramaguncha.
