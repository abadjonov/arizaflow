---
trigger: model_decision
description: >-
  Git commit/branch konvensiyasi, .gitignore, Docker compose va deployment qoidalari.
  Commit, branch, PR, Dockerfile, docker-compose, entrypoint yoki deploy bilan ishlaganda yukla.
---

# Git, Docker va deployment (README §20, §22, §25)

## Git

- `main` — har doim ishlaydigan holatda. Katta funksiya → branch:
  `feature/auth`, `feature/applications`, `feature/status-flow`, `feature/attachments`,
  `feature/celery`, `feature/bot`, `feature/sla`, `feature/dashboard`.
- `main` ga Pull Request orqali; PR tavsifida nima qilingani.
- Commit — kichik va ma'noli, Conventional Commits, o'zbekcha:
  ```
  feat(applications): status o'tishlari uchun change_status servisi
  fix(permissions): operator boshqa bo'lim arizasini ko'ra olishi tuzatildi
  test(applications): ruxsat etilmagan o'tishlar uchun parametrlangan testlar
  chore(docker): worker va beat servislari qo'shildi
  docs: README ga Docker bo'yicha ko'rsatma
  ```
- Agent foydalanuvchi so'ramaguncha `git push` qilmaydi; commit'dan oldin `git status` ko'rsatadi.
- Hech qachon commit qilinmaydi: `.env`, `media/`, `.venv/`, `__pycache__/`, `*.pyc`,
  `.pytest_cache/`, `.coverage`, `htmlcov/`, `celerybeat-schedule*`, `.idea/`, `.vscode/`.
- Bir kunlik ish — kun oxirida commit + push (bitta katta oxirgi commit qabul qilinmaydi).

## Docker

- Servislar: `web`, `db` (postgres:16), `redis` (redis:7-alpine), `worker`, `beat`, `bot`.
- Konteynerlar bir-biriga servis nomi bilan murojaat qiladi: `db`, `redis`, `web` — `localhost` EMAS.
- `db` uchun `healthcheck` (`pg_isready`), `web` → `depends_on: db: service_healthy`.
- `media_data` va `postgres_data` — nomlangan volume'lar.
- `.dockerignore`: `.git`, `.env`, `.venv`, `media`, `__pycache__`, `.pytest_cache`.
- Windows'da `docker/entrypoint.sh` LF qator oxiri bilan saqlanadi (`.gitattributes`: `*.sh text eol=lf`).

## Production (`docker-compose.prod.yml`)

- `gunicorn config.wsgi:application -w 3 -b 0.0.0.0:8000`, `runserver` emas.
- Kod volume sifatida ulanmaydi; `DEBUG=False`; `DJANGO_SETTINGS_MODULE=config.settings.prod`.
- `restart: unless-stopped`; Nginx: statik, `client_max_body_size 6M`, HTTPS.
- `entrypoint.sh`: `migrate` → `collectstatic --noinput` → gunicorn.
- Checklist: `ALLOWED_HOSTS`, `CSRF_TRUSTED_ORIGINS`, `CORS_ALLOWED_ORIGINS`, `/health/` →
  `{"db": "ok", "redis": "ok"}`, worker/beat/bot `docker compose ps` da ishlayapti.
