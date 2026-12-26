---
trigger: glob
globs: "**/tests/**, **/conftest.py, pytest.ini, **/factories.py"
description: pytest test muhiti, factory'lar, mock'lar va majburiy test holatlari
---

# Testlash (README §21)

## Muhit

- `pytest` + `pytest-django` + `factory-boy` + `pytest-cov` + `freezegun`.
- `pytest.ini`: `DJANGO_SETTINGS_MODULE = config.settings.dev` (yoki `test`), `python_files = test_*.py`.
- Ishga tushirish (default Docker): `docker compose exec web pytest -v --cov=apps`.
- Factory'lar: `UserFactory` (+ `OperatorFactory`, `ManagerFactory`, `AdminFactory`),
  `DepartmentFactory`, `CategoryFactory`, `ApplicationFactory`, `CommentFactory`.
- `conftest.py` da har rol uchun autentifikatsiyalangan `APIClient` fixture'lari.

## Tashqi tizimlar

- Telegram'ga haqiqiy so'rov YO'Q: `apps.notifications.telegram.send_message` mock qilinadi.
- Celery: `CELERY_TASK_ALWAYS_EAGER=True` yoki `task.delay` mock.
- `on_commit` callback'lari: `django_capture_on_commit_callbacks(execute=True)` fixture'i.
- Fayllar: `SimpleUploadedFile` + `settings.MEDIA_ROOT = tmp_path`.
- Vaqt (SLA): `freezegun.freeze_time`.
- Kesh: testlarda `LocMemCache` yoki har testdan oldin `cache.clear()`.

## Uslub

- Status o'tishlari — `@pytest.mark.parametrize` bilan: barcha ruxsat etilganlar ✅ va
  ruxsat etilmaganlar (masalan `new→approved`, `completed→in_review`) → 409.
- Har bir ruxsat testi: to'g'ri rol ✅, noto'g'ri rol 403, begona obyekt 404.
- Har bir yozish amali: tarix yozuvi (`from_status`/`to_status`) va task chaqirilgani tekshiriladi.
- Test nomi nimani isbotlashini aytadi: `test_operator_cannot_see_other_department_application`.

## Majburiy holatlar

To'liq ro'yxat: `.agents/skills/write-tests/references/test-checklist.md` (README §21).

## Maqsad

`services.py` va `permissions.py` uchun 80%+ coverage: `pytest --cov=apps --cov-report=term-missing`.
