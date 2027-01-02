# ArizaFlow — agent uchun yo'riqnoma

Bu repo — **ArizaFlow**'ning FAQAT backend qismi: Django 5 + DRF, PostgreSQL, Redis,
Celery + Beat, aiogram 3, Docker. To'liq spetsifikatsiya — [README.md](README.md).
Frontend, HTML sahifa, template **yozilmaydi**.

## Har doim

- Spetsifikatsiya manbai — `README.md`. Kod va README zid bo'lsa, README ustun.
  Noaniqlik bo'lsa — taxmin qilma, foydalanuvchidan so'ra.
- Qatlamlar: `views` → `serializers` → `services` (yozish) / `selectors` (o'qish).
  Batafsil: `.agents/rules/10-architecture.md`.
- `ApplicationHistory` FAQAT `services.py` ichida yaratiladi; tarix o'zgartirilmaydi va o'chirilmaydi.
- `status` hech bir serializer'da yozilmaydi (`read_only`). O'zgarish faqat `services.change_status()` orqali.
- Qamrovdan tashqaridagi (begona) obyekt → `404`, `403` emas. Ruxsat queryset darajasida.
- Biznes xato → `BusinessError(code, detail, status)` → javob `{"detail": "...", "code": "..."}`.
- Celery task'ga ORM obyekt emas, **ID** beriladi va `transaction.on_commit(...)` bilan chaqiriladi.
- Ichki izohlar (`is_internal=True`) ariza beruvchiga hech qayerda ko'rinmaydi (API, tarix, bot).
- Har yangi funksiya bilan birga test yoziladi (`pytest` + `factory-boy`).
- Maxfiy qiymatlar faqat `.env` da. `.env`, `media/`, `__pycache__/` hech qachon commit qilinmaydi.
- README §24 dagi **E1–E11** qo'shimcha topshiriqlarni foydalanuvchi aniq so'ramaguncha QILMA.
- Ish rejasi va progress — [PLAN.md](PLAN.md) (7 kunlik). Har bir band bajarilib tekshirilgach, `PLAN.md` dagi tegishli `- [ ]` ni `- [x]` ga o'zgartir.

## Ish uslubi (mentor rejimi)

- **Har qanday o'zgartirishdan oldin** rejani `docs/plans/` ga `.md` qilib yoz, qisqa
  tushuntir va **tasdiqni kut**. Tasdiqsiz fayl o'zgartirma.
  Batafsil: `.agents/rules/05-plan-first.md`.
- Tasdiqdan keyin kichik bo'laklarda yoz.
- Har bir yozilgan modul/funksiya uchun 3–5 qatorli "nima va nega" izohi ber —
  foydalanuvchi himoyada har bir qatorni tushuntira olishi kerak (README §26).
- Ruxsat va status logikasini yozgandan keyin uni test bilan isbotla.
- Javoblar o'zbek tilida; kod identifikatorlari, `code` qiymatlari inglizcha.

## Git

- Commit: `feat(applications): change_status servisi` (Conventional Commits, o'zbekcha matn).
- Branch: `feature/auth`, `feature/applications`, `feature/status-flow`, ...
- Batafsil: `.agents/rules/70-git-docker.md`.

## Buyruqlar (default — Docker)

```bash
docker compose up -d --build
docker compose exec web python manage.py migrate
docker compose exec web python manage.py seed_data
docker compose exec web pytest -v --cov=apps
docker compose exec web ruff check . ; docker compose exec web ruff format --check .
```

## Skill'lar (`.agents/skills/`)

`scaffold-project`, `add-endpoint`, `service-action`, `write-tests`, `security-review`,
`celery-task`, `daily-progress`, `defense-prep`.
