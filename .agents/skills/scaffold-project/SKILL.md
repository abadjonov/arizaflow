---
name: scaffold-project
description: >-
  Use when the ArizaFlow Django project is being created from scratch or its base
  skeleton is missing (day 1): config/settings split, apps/ layout, custom User,
  requirements, Dockerfile, docker-compose, .env.example, .gitignore, pytest and ruff setup.
---

# Loyiha skeletini yaratish (README §18–§20, 1-kun)

> Avval foydalanuvchiga reja ko'rsat va tasdiq ol. Mavjud fayllarni ustidan yozma.

## Bosqichlar

1. **Tekshir:** `manage.py`, `config/`, `apps/` bormi? Bor bo'lsa — faqat yetishmaganini qo'sh.
2. **Fayllar** (`resources/` dagi shablonlardan):
   - `requirements.txt` ← [requirements.txt](resources/requirements.txt)
   - `.gitignore` ← [gitignore.txt](resources/gitignore.txt)
   - `.dockerignore` ← [dockerignore.txt](resources/dockerignore.txt)
   - `.env.example` ← [env.example](resources/env.example) (README §19)
   - `pytest.ini` ← [pytest.ini](resources/pytest.ini)
   - `ruff.toml` ← [ruff.toml](resources/ruff.toml)
   - `.gitattributes` — `*.sh text eol=lf`
3. **Django:** `django-admin startproject config .` → `config/settings/` papkasiga
   `base.py`, `dev.py`, `prod.py` ga bo'l; `manage.py`/`wsgi.py`/`asgi.py` da default
   `config.settings.dev`. `django-environ` bilan `.env` o'qish.
4. **App'lar:** `apps/__init__.py`, keyin `apps/users`, `apps/organization`, `apps/applications`,
   `apps/dashboard`, `apps/notifications` (har birida `apps.py` → `name = "apps.<nom>"`, `tests/__init__.py`).
5. **Custom User — birinchi `migrate` DAN OLDIN:** `apps/users/models.py` da `AbstractUser`
   meros, `username = None`, `email` unikal, `USERNAME_FIELD = "email"`, `role`, `department`
   (FK keyinroq `organization` dan), `phone_number`, `telegram_chat_id`, `telegram_link_token`;
   custom `UserManager`; `AUTH_USER_MODEL = "users.User"`.
6. **DRF/JWT/Swagger/CORS** sozlamalari `base.py` da; `config/urls.py` da `/api/v1/`,
   `/api/schema/`, `/api/docs/`, `/admin/`, `/health/`.
7. **Celery:** `config/celery.py` + `config/__init__.py` da `celery_app` import.
8. **Docker:** `Dockerfile` (python:3.12-slim, `requirements.txt`, `WORKDIR /app`),
   `docker-compose.yml` README §20.1 bo'yicha (1-kunda kamida `web` + `db`), `docker/entrypoint.sh`.
9. **Git:** `git status` ko'rsat; `.env` yo'qligiga ishonch hosil qil; commit taklif qil:
   `chore: loyiha skeleti, custom User va docker-compose`.

## Tekshirish

```bash
docker compose up -d --build
docker compose exec web python manage.py check
docker compose exec web python manage.py makemigrations users
docker compose exec web python manage.py migrate
docker compose exec web pytest -q      # "no tests ran" — normal
```

- `http://localhost:8000/api/docs/` ochiladi.
- `git status` da `.env` ko'rinmaydi.
