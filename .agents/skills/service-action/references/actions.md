# Service amallari — shartlar jadvali

Manba: README §6, §7, §8, §13, §15. "Xodim" = boshqara oladigan xodim (`CanManageApplication`).

## create_application(*, applicant, category, title, description)

- Faqat `role == user`. `category.is_active` → aks holda `category_inactive` (400).
- `department = category.department`, `priority = category.default_priority`, `status = new`.
- `sla_deadline = created_at + SLA_HOURS[priority]`; `number` — `save()` da.
- Tarix: `created` (`to_status=new`). Task: `notify_application_created`.

## update_application(*, application, actor, title=None, description=None)

- Faqat egasi; faqat `new` → aks holda `application_locked` (409).
- Tarix: `updated` (`details` — o'zgargan maydonlar).

## take(*, application, actor)

- Operator (o'z bo'limi), manager (o'z bo'limi), admin. `status == new`, `assigned_to is None`.
- Shartli `update()` → 0 qator bo'lsa `already_assigned` (409).
- Tarix: `assigned` (`details={"from_assignee": None, "to_assignee": actor.id}`). Task: `notify_assigned`.

## assign(*, application, actor, operator)

- Manager/admin (bo'limi), yoki hozir biriktirilgan operator (o'zidan boshqaga o'tkazish).
- Yakuniy holat → `application_closed` (409).
- `operator.department_id != application.department_id` → `assignee_wrong_department` (400).
- `not operator.is_active` → `assignee_inactive` (400).
- Tarix: `assigned` (`from_assignee`, `to_assignee`). Task: `notify_assigned`.

## change_status(*, application, actor, new_status, comment=None, reason=None)

- Xodim. `ALLOWED_TRANSITIONS` → `invalid_status_transition` (409).
- `need_info → in_review` bu yerda TAQIQLANGAN (faqat `provide_info`).
- `new → in_review`: `assigned_to` → aks holda `not_assigned` (400).
- `rejected`: `reason` 10–1000 → 400; `rejection_reason`, `resolved_at`, `closed_at`, `sla_met`.
- `need_info`: `comment` 10–1000 → 400; ochiq `ApplicationComment` yaratiladi.
- `approved`: `resolved_at`, `sla_met`. `completed`: `closed_at`. Birinchi `in_review`: `reviewed_at`.
- Tarix: `status_changed` (`note` = reason/comment). Task: `notify_status_changed`.

## provide_info(*, application, actor, comment)

- Faqat egasi; faqat `need_info` → aks holda `invalid_status_transition` (409).
- `comment` majburiy → ochiq izoh; status → `in_review`.
- Tarix: `info_provided` (`from=need_info`, `to=in_review`). Task: `notify_info_provided`.

## change_priority(*, application, actor, priority, note=None)

- Xodim. Yakuniy holat → `application_closed` (409).
- `sla_deadline = created_at + SLA_HOURS[priority]`; `is_overdue` qayta baholanadi.
- Tarix: `priority_changed` (`details={"from": old, "to": new}`).

## add_comment(*, application, actor, text, is_internal=False)

- Egasi (faqat ochiq) yoki bo'lim xodimi. User `is_internal=True` → 400.
- Yakuniy holat → `application_closed` (409). `text` 1–2000.

## add_attachment(*, application, actor, file)

- Egasi — faqat `new`/`need_info` (BR-15); xodim — yakuniy bo'lmagan holatda.
- Yakuniy holat → `application_closed` (409).
- Hajm > `MAX_UPLOAD_SIZE_MB` → `file_too_large` (413).
- Kengaytma/MIME ruxsat etilmagan → `file_type_not_allowed` (400).
- Soni ≥ `MAX_ATTACHMENTS_PER_APPLICATION` → `too_many_files` (400).
- Saqlash: `applications/<number>/<uuid4().hex>.<ext>`; `original_name`, `content_type`, `size`.

## delete_attachment(*, attachment, actor)

- Faqat yuklagan shaxs; ariza `new`/`need_info` da → aks holda `application_locked` (409).
- Faylni diskdan ham o'chir (`attachment.file.delete(save=False)`).
