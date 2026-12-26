---
trigger: glob
globs: "**/permissions.py, **/selectors.py, **/views.py, **/serializers.py"
description: Rolga asoslangan ruxsatlar, queryset qamrovi, object-level tekshiruvlar va ichki izohlar
---

# Ruxsatlar (README §6, §14)

## 1. Queryset qamrovi — birinchi himoya chizig'i

```python
def applications_for(user):
    qs = Application.objects.select_related("category", "department", "applicant", "assigned_to")
    if user.role == Role.ADMIN:
        return qs
    if user.role in (Role.OPERATOR, Role.MANAGER):
        return qs.filter(department_id=user.department_id)
    return qs.filter(applicant=user)
```

- Har bir ariza bilan bog'liq view (`comments`, `attachments`, `history`, `download`, action'lar)
  arizani **shu selector orqali** oladi → begona ariza avtomatik `404`.
- `Application.objects.get(...)` ni view'da to'g'ridan-to'g'ri ishlatma.

## 2. Object-level — "qaysi arizani boshqara oladi"

`CanManageApplication`:
- `admin` → har doim
- `manager` → `application.department_id == user.department_id`
- `operator` → `application.assigned_to_id == user.id`
- `user` → hech qachon (faqat egasi uchun alohida amallar: tahrir, `provide-info`, izoh, fayl)

`has_permission` yetarli emas — har doim obyekt darajasida ham tekshir.

## 3. Amallar matritsasi (qisqa)

| Amal | user | operator | manager | admin |
| --- | --- | --- | --- | --- |
| Ariza yuborish / tahrir (`new`) / `provide-info` | egasi | ❌ | ❌ | ❌ |
| `take` | ❌ | bo'limi, biriktirilmagan | ✅ | ✅ |
| `assign` | ❌ | faqat o'ziga biriktirilganni o'tkazish | bo'limi | ✅ |
| `change-status`, `change-priority` | ❌ (403) | o'ziga biriktirilgan | bo'limi | ✅ |
| Ochiq izoh | egasi | bo'limi | bo'limi | ✅ |
| Ichki izoh (o'qish/yozish) | ❌ | ✅ | ✅ | ✅ |
| Fayl yuklash | egasi, `new`/`need_info` | ✅ | ✅ | ✅ |
| Bo'lim/kategoriya CRUD, xodim yaratish, rol berish | ❌ | ❌ | ❌ | ✅ |
| Xodimlar ro'yxati | ❌ | ❌ | bo'limi | ✅ |
| Dashboard | ❌ | `/dashboard/my/` | bo'limi | hammasi |

Permission class'lar: `IsApplicant`, `IsStaff`, `IsManagerOrAdmin`, `IsAdmin`, `CanManageApplication`.

## 4. Ichki izohlar (BR-14)

- User uchun izohlar queryset'i: `.filter(is_internal=False)`.
- Tarix (`history`) user uchun: ichki izoh matni bo'lgan `note`/yozuvlar yashiriladi.
- Bot endpointlari (`/bot/*`) hech qachon ichki izoh qaytarmaydi.

## 5. Fayl yuklab olish (BR-18)

- `MEDIA_URL` orqali ochiq tarqatilmaydi; prod'da `/media/` umuman serve qilinmaydi.
- `GET /attachments/{id}/download/`: attachment → uning arizasi selector qamrovida bo'lishi shart →
  `FileResponse(f, as_attachment=True, filename=original_name)`.

## 6. Bot endpointlari

- `X-Bot-Secret` header `settings.BOT_API_SECRET` bilan `secrets.compare_digest` orqali solishtiriladi.
- `chat_id` → `User` → faqat shu user'ning arizalari (BR-19). Begona raqam → "topilmadi" (404).

## Review savoli (har o'zgarishdan keyin)

"Bu endpoint'da user/operator ID yoki `number` ni o'zgartirib boshqa odamning/bo'limning
ma'lumotini ko'ra yoki o'zgartira oladimi?" — javob testlar bilan isbotlanadi.
