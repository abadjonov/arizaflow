---
name: service-action
description: >-
  Use when adding or changing a write operation for applications in
  apps/applications/services.py: create_application, update_application, take, assign,
  change_status, provide_info, change_priority, add_comment, add_attachment, delete_attachment.
---

# Service amali yozish (README §7.4, §18, §30)

## Bosqichlar

1. Amal shartlarini [references/actions.md](references/actions.md) dan o'qi
   (kim, qaysi holatda, qaysi xato kodi, qaysi tarix yozuvi, qaysi task).
2. Imzo — faqat keyword argumentlar:
   `def change_status(*, application: Application, actor: User, new_status: str, comment: str | None = None, reason: str | None = None) -> Application`.
3. `with transaction.atomic():` va arizani qayta qulflab ol:
   `app = Application.objects.select_for_update().get(pk=application.pk)`.
   (`take` uchun — shartli `filter(...).update(...)`, `.agents/rules/40-status-sla.md`.)
4. Tartib bilan tekshir: ruxsat → holat (yakuniy/`ALLOWED_TRANSITIONS`) → majburiy maydonlar →
   bog'liq obyektlar (bo'lim, faollik). Har biri → `BusinessError(code, detail, status)`.
5. Maydonlarni o'zgartir va `app.save(update_fields=[...])`.
6. `ApplicationHistory.objects.create(application=app, actor=actor, action=..., from_status=..., to_status=..., details={...}, note=...)`.
7. Xabarnoma: `transaction.on_commit(lambda: <task>.delay(app.id))`.
8. Kerak bo'lsa kesh tozalash (masalan, kategoriya o'zgarganda `categories:active`).
9. Testlar: muvaffaqiyat + har bir xato kodi + tarix yozuvi + task chaqirilgani (mock,
   `django_capture_on_commit_callbacks`) + concurrency (take).
10. Foydalanuvchiga izoh: nega `select_for_update`, nega `on_commit`, nega tarix shu yerda.

## Tekshirish

```bash
docker compose exec web pytest apps/applications/tests -k "<action>" -v
```

PowerShell'da tarix faqat servisda yaratilishini tekshirish:

```powershell
Get-ChildItem -Recurse apps -Include *.py | Select-String "ApplicationHistory.objects.create" |
  Where-Object { $_.Path -notmatch "services.py|tasks.py|tests" }
```

Natija bo'sh bo'lishi kerak.
