---
trigger: glob
globs: "apps/**/*.py, config/**/*.py"
description: Qatlamlar (views/serializers/services/selectors), xato formati, ORM va sozlamalar qoidalari
---

# Arxitektura qoidalari

## Qatlamlar (README §18 "Kod qayerda")

| Qatlam | Nima bor | Nima YO'Q |
| --- | --- | --- |
| `models.py` | Maydonlar, `Meta.constraints`, `indexes`, oddiy `@property` | Biznes jarayonlar, xabarnomalar |
| `serializers.py` | Kirish validatsiyasi, javob shakli | `save()` ichida status/tarix/biriktirish |
| `selectors.py` | "Kim nimani ko'radi" — rolga qarab queryset | Yozish amallari |
| `services.py` | Barcha yozish amallari, `ApplicationHistory`, `on_commit` task | HTTP/Request obyektlari |
| `views.py` | ruxsat → serializer → service → javob | ORM `update()`, biznes `if`lar |
| `tasks.py` | Celery task — faqat service/notification funksiyalarini chaqiradi | Og'ir biznes logika |

- Service imzosi: faqat keyword argumentlar — `def take(*, application, actor) -> Application`.
- Ko'p jadvalga yoziladigan amal — `transaction.atomic()` ichida.

## Xato formati (README §13)

```python
# apps/core/exceptions.py (yoki config/exceptions.py)
class BusinessError(APIException):
    status_code = 400
    def __init__(self, code: str, detail: str, status_code: int | None = None): ...
```

- `REST_FRAMEWORK["EXCEPTION_HANDLER"]` orqali javob har doim `{"detail", "code"}`.
- `detail` — o'zbekcha, inson o'qiy oladigan; `code` — `snake_case`, README §13.2 jadvalidan.
- Validation xatolari DRF standart formatida qoladi: `{"field": ["xabar"]}`.

## ORM

- Ro'yxatlarda: `select_related("category", "department", "applicant", "assigned_to")`.
- Sanoqlar: `annotate(Count(...))`; dashboard'da `values("status").annotate(count=Count("id"))` —
  Python'da sanama.
- O'chirish o'rniga `is_active=False`; FK lar README §10 dagi `on_delete` bo'yicha (`PROTECT` asosan).
- Custom `User` — birinchi `migrate` dan OLDIN (`AUTH_USER_MODEL = "users.User"`).

## Sozlamalar

- Hammasi `django-environ` orqali `.env` dan; kodda qattiq yozilgan secret/raqam yo'q.
- `SLA_HOURS_NORMAL/IMPORTANT/URGENT`, `MAX_UPLOAD_SIZE_MB`, `MAX_ATTACHMENTS_PER_APPLICATION`,
  `ALLOWED_UPLOAD_EXTENSIONS`, `BOT_API_SECRET` — settings orqali o'qiladi.
- `TIME_ZONE = "Asia/Tashkent"`, `USE_TZ = True`; vaqt uchun `django.utils.timezone.now()`.

## API

- Pagination — har bir ro'yxatda (`PageNumberPagination`).
- Har bir view'da `@extend_schema` — `tags`, `summary`, request/response, xato javoblari.
- `department`, `priority`, `status`, `sla_deadline`, `number` — kirishda `read_only`.
