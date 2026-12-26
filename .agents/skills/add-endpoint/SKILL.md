---
name: add-endpoint
description: >-
  Use when adding or changing a REST API endpoint in ArizaFlow (any route under /api/v1/):
  serializer, selector-based queryset, permissions, service call, drf-spectacular schema,
  URL registration and tests.
---

# Yangi endpoint qo'shish (README §11–§14)

## Bosqichlar

1. **Spetsifikatsiyani top:** README §11 jadvalidan method, URL, "Kim" ustuni; §12 dan
   request/response namunasi; §14.2 matritsasidan ruxsat. Topilmasa — foydalanuvchidan so'ra.
2. **Serializer:**
   - Kirish va chiqish serializerlarini ajrat (`ApplicationCreateSerializer`, `ApplicationDetailSerializer`).
   - `status`, `priority`, `department`, `number`, `sla_deadline`, `assigned_to` — `read_only`.
   - Validation chegaralari: `.agents/rules/20-business-rules.md`.
   - User uchun ichki izoh maydonlari chiqmaydi (BR-14).
3. **Queryset:** obyekt FAQAT `selectors` orqali olinadi (rolga qarab qamrov) → begona → 404.
   `lookup_field = "number"` ariza URL'lari uchun.
4. **Permission:** class darajasida (`IsStaff`, `IsAdmin`...) + obyekt darajasida
   (`CanManageApplication` yoki egalik).
5. **Yozish amali bo'lsa:** view faqat `services.<action>(...)` ni chaqiradi
   (`service-action` skill'iga qara). View ichida ORM `update()`/`create()` tarix uchun YO'Q.
6. **Javob:** README §12 shaklida; status kodlari: 201 yaratish, 200 action, 204 o'chirish.
7. **Swagger:** `@extend_schema(tags=[...], summary=..., request=..., responses={200: ..., 400: ..., 403: ..., 404: ..., 409: ...})`,
   kerak bo'lsa `OpenApiExample`.
8. **Filter/pagination** (ro'yxat bo'lsa): `django-filter` `FilterSet`, `SearchFilter`, `OrderingFilter`
   (README §11.4 parametrlari).
9. **URL:** router yoki `path(...)`, `/api/v1/` ostida.
10. **Testlar** (`write-tests` skill): muvaffaqiyat; har noto'g'ri rol → 403; begona obyekt → 404;
    har biznes xato kodi; yozish bo'lsa — tarix yozuvi.
11. **Izoh ber:** foydalanuvchiga 3–5 qatorda — qaysi qatlam nima qiladi, ruxsat qayerda tekshiriladi.

## Tekshirish

```bash
docker compose exec web python manage.py spectacular --validate --fail-on-warn --file /tmp/schema.yml
docker compose exec web pytest apps/<app>/tests -v
```
