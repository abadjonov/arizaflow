---
trigger: always_on
description: ArizaFlow loyihasining scope'i, texnologiyalari va app'lar tuzilmasi
---

# ArizaFlow — loyiha asoslari

## Scope (README §3)

- ✅ Django + DRF REST API, PostgreSQL, JWT (simplejwt), Swagger (drf-spectacular),
  fayl yuklash + himoyalangan yuklab olish, Redis (kesh + broker), Celery worker + Beat,
  aiogram 3 bot, SLA monitoring, Docker + docker compose, pytest testlar, deployment.
- ❌ Frontend/HTML/template, Email/SMS, multi-tenant, PDF/elektron imzo.
- API frontend developer uchun yozilgandek: izchil javoblar, tushunarli xatolar, to'liq Swagger.

## Texnologiyalar

Python 3.11+, Django 5.x, DRF, djangorestframework-simplejwt, drf-spectacular,
django-environ, psycopg[binary], django-filter, django-redis, django-cors-headers,
celery, redis, aiogram 3.x, httpx, gunicorn, pytest, pytest-django, pytest-cov,
factory-boy, freezegun, ruff.

## App'lar (README §18)

| Joy | Mas'uliyat |
| --- | --- |
| `config/settings/{base,dev,prod}.py` | Sozlamalar, hammasi `.env` dan |
| `config/celery.py` | Celery app + `CELERY_BEAT_SCHEDULE` |
| `apps/users/` | Custom `User` (email login), auth, staff/rol boshqaruvi |
| `apps/organization/` | `Department`, `Category` |
| `apps/applications/` | `Application`, `ApplicationComment`, `ApplicationAttachment`, `ApplicationHistory`; `choices`, `transitions`, `services`, `selectors`, `permissions`, `filters`, `validators`, `sla`, `tasks` |
| `apps/dashboard/` | Statistika (Redis kesh), overdue, workload, my |
| `apps/notifications/` | `telegram.py`, `messages.py`, `tasks.py`, `/telegram/*` va `/bot/*` view'lar |
| `bot/` | aiogram bot — bazaga ulanmaydi, faqat backend API orqali |

## Asosiy tushunchalar

- Rollar: `user`, `operator`, `manager`, `admin`. Ro'yxatdan o'tishda har doim `user`.
- Statuslar: `new`, `in_review`, `need_info`, `approved`, `rejected`, `completed`.
- Priority: `normal` (24 soat), `important` (8), `urgent` (2) — `settings.SLA_HOURS_*`.
- Ariza tashqi ID'si: `number = AF-{yil}-{id:06d}`; URL va botda `number` ishlatiladi.
- Barcha endpointlar `/api/v1/` prefiksi bilan.
