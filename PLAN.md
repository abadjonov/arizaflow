# ArizaFlow — 7 kunlik ish rejasi va checklist

> **Manba:** [README.md](README.md) (20–25 kunlik reja 1 haftaga zichlashtirilgan, **hech bir MVP talabi qisqartirilmagan**).
> **Muhit:** To'liq Docker (`docker compose`).
> **Foydalanish:** Har bir band bajarilib tekshirilgach `- [ ]` → `- [x]` qilib belgilang.
> **Kunlik odat:** Har funksiya alohida `feature/*` branch'da, kun oxirida `pytest` + `ruff` + commit + `git push`.

---

## Umumiy jadval

| Kun | Fokus | Branch(lar) | Asosiy natija |
| :---: | --- | --- | --- |
| **0** | Tayyorgarlik (`.agents/`, Docker) | `main` | ✅ Bajarilgan (`f26e8fa`) |
| **1** | Skelet, Custom User, Auth, Swagger | `feature/auth` | ✅ Bajarilgan (`docker compose up`, JWT, Swagger) |
| **2** | Department, Category, Staff, Permissions | `feature/organization`, `feature/staff` | 4 ta rol, bo'lim/kategoriya/xodim CRUD ishlaydi |
| **3** | `Application`, Selectors, Filterlar, Tarix, `take`/`assign` | `feature/applications` | Qamrov (404), filterlar, concurrency va tarix |
| **4** | Status mashinasi, Izohlar, Fayllar, `seed_data` | `feature/status-flow`, `feature/attachments` | To'liq hayot sikli, himoyalangan fayllar, demo ma'lumot |
| **5** | Redis kesh, Celery/Beat, SLA, Dashboard | `feature/sla-dashboard` | `redis`/`worker`/`beat`, `check_sla_overdue`, statistika |
| **6** | Telegram T1–T7 va `aiogram 3` Bot | `feature/bot` | 6 ta servis ishlaydi, bot `/my`, `/status`, xabarnomalar |
| **7** | Testlar (80%+), Review, Prod, Deploy, Himoya | `feature/deploy` | HTTPS deploy, README, himoya repetitsiyasi |

> **Eng muhim kunlar — 3 va 4.** Ruxsatlar, queryset qamrovi va status o'tishlari to'g'ri bo'lmasa, qolgan barcha qismlar (bot, SLA, dashboard) noto'g'ri ishlaydi.

---

## 0-kun: Tayyorgarlik ✅

- [x] Git repozitoriy va `README.md` spetsifikatsiyasini o'rganish
- [x] Antigravity sozlamalarini yaratish (`AGENTS.md`, `.agents/rules/`, `.agents/skills/`, `commit-guard` hook)
- [x] Docker Desktop + Docker Compose (`Docker Server 29.8.0`) ishlayotganini tekshirish

---

## 1-kun: Loyiha skeleti, Custom User, Auth va Swagger ✅

> Branch: `feature/auth` · README §10.2, §11.1, §13.2, §18–§20 (1–2-kunlar)

### Skelet va Docker bazasi
- [x] `requirements.txt`, `.env.example`, `.env` (git'ga tushmaydi), `.gitignore`, `.dockerignore`, `.gitattributes` (`*.sh text eol=lf`), `pytest.ini`, `ruff.toml` fayllarini yaratish
- [x] Django 5 loyihasini yaratish va `config/settings/{base,dev,prod}.py` ga bo'lish (`django-environ`, `TIME_ZONE=Asia/Tashkent`, `SLA_HOURS_*`, `MAX_UPLOAD_*`)
- [x] `apps/` tuzilmasini yaratish: `users`, `organization`, `applications`, `dashboard`, `notifications`, `core`
- [x] **Custom `User`** modelini **birinchi `migrate` dan oldin** yaratish (`AbstractUser`, `email` login, `phone_number`, `role`, `telegram_chat_id`, `telegram_link_token`, `UserManager`, `AUTH_USER_MODEL = "users.User"`)
- [x] `Dockerfile` va `docker-compose.yml` (`web` + `db` postgres:16 + `healthcheck` + `postgres_data`, `media_data` volume'lar) yozish
- [x] `GET /health/` endpointini yozish (DB ulanish tekshiruvi)
- [x] `BusinessError` + custom `EXCEPTION_HANDLER` (`{"detail", "code"}` yagona formati) yozish

### Auth, JWT va Swagger
- [x] `djangorestframework-simplejwt`, `drf-spectacular`, `django-cors-headers`, `PageNumberPagination` sozlash
- [x] `POST /api/v1/auth/register/` — rol har doim `user` (BR-8, `role`/`department` `read_only`), `validate_password`, telefon regex `^\+998\d{9}$`
- [x] `POST /api/v1/auth/login/` (bloklangan `is_active=False` user login qila olmaydi — BR-20) va `POST /api/v1/auth/token/refresh/`
- [x] `GET /api/v1/auth/me/` va `PATCH /api/v1/auth/me/` (faqat ism, telefon; `role`/`department` o'zgarmaydi)
- [x] Swagger UI (`/api/docs/`) va OpenAPI schema (`/api/schema/`) ulash

### 1-kun testlari va tekshiruv
- [x] `conftest.py` (`api_as` fixture) va `factories.py` (`UserFactory`, `OperatorFactory`, `ManagerFactory`, `AdminFactory`) yaratish
- [x] Auth testlari: `role="admin"` yuborilsa ham `user` bo'ladi; bloklangan user login qila olmaydi; `/auth/me/` profilni qaytaradi va `role` ni o'zgartira olmaydi
- [x] Tekshiruv: `docker compose up -d --build`, `migrate`, `createsuperuser`, `/api/docs/` da login ishlaydi, `pytest` va `ruff` yashil, PR/commit

---

## 2-kun: Bo'limlar, Kategoriyalar, Xodimlar va Ruxsatlar

> Branchlar: `feature/organization`, `feature/staff` · README §6, §10.3–10.4, §11.2–11.3, §14 (3–4-kunlar)

### Modellar va constraint'lar
- [ ] `Department` modeli (`name`, `code`, `description`, `is_active`)
- [ ] `Category` modeli (`department` `PROTECT`, `name`, `description`, `default_priority`, `is_active`, `UniqueConstraint(department, name)`)
- [ ] `User.department` FK (`null=True`, `on_delete=PROTECT`) va DB `CheckConstraint`: `role in (operator, manager)` bo'lsa `department` bo'sh bo'lmasin (BR-9)
- [ ] Django Admin'da `User`, `Department`, `Category` ni qulay ro'yxatdan o'tkazish

### Ruxsatlar (Permissions)
- [ ] `IsApplicant`, `IsStaff`, `IsManagerOrAdmin`, `IsAdmin` permission class'larini yozish
- [ ] `CanManageApplication` object-level permission class'ini yozish (admin → hammasi, manager → o'z bo'limi, operator → o'ziga biriktirilgan)

### Bo'limlar, Kategoriyalar va Xodimlar API
- [ ] `GET/POST /api/v1/departments/`, `PATCH/DELETE /api/v1/departments/{id}/` (CRUD faqat admin; bog'liq ariza/xodim bo'lsa `409 has_related_objects`)
- [ ] `GET/POST /api/v1/categories/`, `PATCH/DELETE /api/v1/categories/{id}/` (user — faqat faollari; xodim — barchasi; `?department=`; bog'liq ariza bo'lsa `409 has_related_objects`)
- [ ] `GET/POST /api/v1/staff/`, `GET/PATCH /api/v1/staff/{id}/` (manager — o'z bo'limi + yuklama/faol arizalar soni; admin — hammasi, yaratish/rol/bo'lim/`is_active`; filterlar `?role=&department=&is_active=`)
- [ ] `GET /api/v1/users/` va `PATCH /api/v1/users/{id}/role/` (faqat admin; operator/manager uchun `department` majburiy)

### 2-kun testlari va tekshiruv
- [ ] Testlar: faqat admin rol bera oladi (manager → `403`); operator yaratishda `department` majburiy; manager faqat o'z bo'limi xodimlarini ko'radi; bog'liq obyektli bo'lim/kategoriya o'chirilmaydi (`409`); user nofaol kategoriyani ko'rmaydi
- [ ] Tekshiruv: Swagger tag/tavsiflar to'liq, `pytest` va `ruff` yashil, commit

---

## 3-kun: `Application`, Qamrov (Selectors), Filterlar, Tarix va `take`/`assign`

> Branch: `feature/applications` · README §8, §9.1–9.2, §10.5, §10.8, §11.4, §14 (5–7-kunlar)

### Modellar, SLA bazasi va Tarix
- [ ] `apps/applications/choices.py` (`Status`, `Priority`, `HistoryAction`)
- [ ] `apps/applications/sla.py` (`calculate_sla_deadline`, `time_left_seconds` — `settings.SLA_HOURS_*` dan)
- [ ] `Application` modeli (`number = AF-{yil}-{pk:06d}` `unique`, `applicant`/`category`/`department` `PROTECT`, `assigned_to` `SET_NULL`, `title`, `description`, `status`, `priority`, `rejection_reason`, `sla_deadline`, `is_overdue`, `sla_met`, `reviewed_at`, `resolved_at`, `closed_at`, 4 ta kompozit indeks)
- [ ] `ApplicationHistory` modeli (`actor` `null=True`, `action`, `from_status`, `to_status`, `details` JSON, `note`, `created_at`) — **o'zgarmas** (BR-5): update/delete endpoint YO'Q, Admin'da `has_change_permission`/`has_delete_permission` → `False`, `Application.status` Admin'da `readonly_fields`

### Selectors va Services (1-qism)
- [ ] `apps/applications/selectors.py`: rolga qarab queryset (`user` → `applicant`, `operator`/`manager` → `department`, `admin` → hammasi; `select_related` + `annotate(attachments_count, comments_count)`). Begona obyekt → avtomatik `404`!
- [ ] `services.create_application`: faqat `user`, faqat faol kategoriya (`400 category_inactive`), `department` va `priority` kategoriyadan (BR-12, BR-13), `sla_deadline`, `created` tarix yozuvi
- [ ] `services.update_application`: faqat egasi, faqat `new` holatida (aks holda `409 application_locked` — BR-6), `updated` tarix yozuvi
- [ ] `services.take`: shartli atomik `update()` bilan race condition himoyasi (BR-17; allaqachon olingan → `409 already_assigned`), `assigned` tarix yozuvi
- [ ] `services.assign`: manager/admin (bo'limi) yoki biriktirilgan operator; yakuniy holat → `409 application_closed`; boshqa bo'lim → `400 assignee_wrong_department` (BR-10); bloklangan xodim → `400 assignee_inactive` (BR-20); `assigned` tarix yozuvi

### Endpointlar va Filterlar
- [ ] `POST /api/v1/applications/`, `GET /api/v1/applications/`, `GET /api/v1/applications/{number}/`, `PATCH /api/v1/applications/{number}/` (`lookup_field = "number"`, barcha `status`/`priority`/`department`/`sla_deadline` `read_only`, javobda `time_left_seconds`)
- [ ] `apps/applications/filters.py`: `status` (ko'p qiymat: `new,in_review`), `category`, `department`, `priority`, `assigned_to` (`id`/`me`/`none`), `is_overdue`, `created_from`, `created_to`, `search` (`number`, `title`, `description`), `ordering` (`-created_at`, `sla_deadline`, `priority`)
- [ ] `POST /api/v1/applications/{number}/take/`, `POST /api/v1/applications/{number}/assign/`, `GET /api/v1/applications/{number}/history/`

### 3-kun testlari va tekshiruv
- [ ] Qamrov testlari (BR-1, BR-2): user begona arizaga → `404`; operator boshqa bo'lim arizasiga → `404`; manager o'z bo'limi; admin hammasi
- [ ] Yaratish testlari: noyob `number`, `department`/`priority` kategoriyadan, nofaol kategoriya → `400`, `sla_deadline`, `created` tarix
- [ ] Tahrirlash va biriktirish testlari: `new` da tahrir ✅, `in_review` da `409`; `take` ✅ va ikkinchi operatorga `409`; boshqa bo'lim/nofaol xodimga `assign` → `400`; tarix yozuvlari
- [ ] Tekshiruv: `pytest` va `ruff` yashil, commit

---

## 4-kun: Status hayot sikli, Izohlar, Fayllar va `seed_data`

> Branchlar: `feature/status-flow`, `feature/attachments` · README §7, §10.6–10.7, §11.4–11.5, §15, §20.3 (8–12-kunlar)

### Status mashinasi (`transitions.py` + `services.py`)
- [ ] `apps/applications/transitions.py`: `ALLOWED_TRANSITIONS` yagona lug'ati
- [ ] `services.change_status`: `atomic` + `select_for_update()`, `CanManageApplication`, `ALLOWED_TRANSITIONS` (`409 invalid_status_transition`), `need_info → in_review` bu yerda taqiqlangan, `new → in_review` da `assigned_to` shart (`400 not_assigned`), `rejected` → `reason` 10–1000 (`400`), `need_info` → `comment` 10–1000 (`400` + ochiq izoh), `reviewed_at`/`resolved_at`/`closed_at`, `sla_met`, `status_changed` tarix yozuvi
- [ ] `services.provide_info`: faqat egasi, faqat `need_info` (`409`), `comment` majburiy → ochiq izoh, `in_review` ga qaytish, `info_provided` tarix yozuvi
- [ ] `services.change_priority`: xodim, yakuniy holat → `409 application_closed`, `sla_deadline` qayta hisoblanadi, `priority_changed` tarix yozuvi
- [ ] API: `POST .../change-status/`, `POST .../provide-info/`, `POST .../change-priority/`

### Izohlar (`ApplicationComment`)
- [ ] `ApplicationComment` modeli (`text` 1–2000, `is_internal`, `author` `PROTECT`)
- [ ] `services.add_comment`: egasi (faqat ochiq) yoki bo'lim xodimi; user `is_internal=True` yuborsa → `400`; yakuniy holat → `409 application_closed` (BR-16)
- [ ] `GET/POST /api/v1/applications/{number}/comments/` — user uchun `is_internal=False` filtr (BR-14); tarix endpointida ham ichki izohlar yashirinligini tekshirish

### Fayllar (`ApplicationAttachment`)
- [ ] `ApplicationAttachment` modeli (`upload_to`: `applications/<number>/<uuid>.<ext>`, `original_name`, `content_type`, `size`)
- [ ] `apps/applications/validators.py`: hajm ≤ 5 MB (`413 file_too_large`), kengaytma + MIME (`pdf, jpg, jpeg, png, docx` → `400 file_type_not_allowed`), arizada ≤ 5 fayl (`400 too_many_files`)
- [ ] `services.add_attachment` va `services.delete_attachment`: user faqat `new`/`need_info` (BR-15), yakuniy holat → `409` (BR-16), delete faqat yuklagan shaxs + diskdan o'chirish
- [ ] `GET/POST /api/v1/applications/{number}/attachments/`, `DELETE /api/v1/attachments/{id}/`, **himoyalangan** `GET /api/v1/attachments/{id}/download/` (selector orqali ruxsat tekshiruvi + `FileResponse(..., as_attachment=True, filename=original_name)` — BR-18; `MEDIA_URL` ochiq serve qilinmaydi)

### `seed_data` va keng testlar
- [ ] `python manage.py seed_data` (idempotent): 4 bo'lim, 8–10 kategoriya, 1 admin, har bo'limga 1 manager + 2 operator, 10 user, 40–50 ariza barcha statuslarda (ba'zilari muddati o'tgan) + izohlar + tarix + konsolda test login/parollar
- [ ] Parametrlangan status testlari: barcha ruxsat etilgan o'tishlar ✅, barcha ruxsat etilmaganlar → `409`; `not_assigned` → `400`; operator begona arizani o'zgartira olmaydi; `reason`/`comment` siz → `400`; `provide-info`; user `change-status` → `403`; tarix `from_status`/`to_status`
- [ ] Izoh va fayl testlari: user ichki izohni ko'rmaydi va yoza olmaydi; >5 MB → `413`; yaroqsiz tur → `400`; 6-fayl → `400`; begona fayl download → `404` (`tmp_path` + `SimpleUploadedFile`)
- [ ] Tekshiruv: `seed_data` ishlaydi, `pytest` va `ruff` yashil, Swagger to'liq, commit

---

## 5-kun: Redis kesh, Celery Worker/Beat, SLA Monitoring va Dashboard

> Branch: `feature/sla-dashboard` · README §9.3–9.4, §11.6, §16 (13, 16, 17-kunlar)

### Redis va Celery infratuzilmasi
- [ ] `docker-compose.yml` ga `redis` (`redis:7-alpine`), `worker` (`celery -A config worker -l info`), `beat` (`celery -A config beat -l info`) servislarini qo'shish
- [ ] `config/celery.py` + `config/__init__.py` (`celery_app`) + `CELERY_BEAT_SCHEDULE` (`check-sla-overdue`: `crontab(minute="*/10")`)
- [ ] `django-redis` kesh backend sozlash va `/health/` endpointiga Redis tekshiruvini qo'shish (`{"db": "ok", "redis": "ok"}`)

### Redis kesh va SLA Beat task
- [ ] `categories:active` keshi (TTL 1 soat) + kategoriya yaratilganda/o'zgarganda/o'chirilganda keshni tozalash
- [ ] `apps/applications/tasks.py` → `check_sla_overdue`: `status in (new, in_review, need_info)`, `is_overdue=False`, `sla_deadline < now` → bitta `update(is_overdue=True)` → har biriga `ApplicationHistory(action="sla_breached", actor=None)` → bo'lim manageriga T7 ogohlantirish (**bir ariza uchun faqat 1 marta**)

### Dashboard (`apps/dashboard/`)
- [ ] `GET /api/v1/dashboard/stats/` (Manager — o'z bo'limi, Admin — hammasi; `?date_from=&date_to=`; DB aggregation: `total`, `by_status`, `by_priority`, `by_category`, `overdue_count`, `sla_met_percent`, `avg_resolution_hours`, `cached_at`; Redis kesh `stats:{dept or 'all'}:{from}:{to}` 5 daqiqa)
- [ ] `GET /api/v1/dashboard/overdue/` (Manager/Admin; eng kechikkani birinchi)
- [ ] `GET /api/v1/dashboard/workload/` (Manager/Admin; har operatorda nechta faol ariza)
- [ ] `GET /api/v1/dashboard/my/` (Operator; o'ziga biriktirilganlar statuslar bo'yicha + yaqin muddatlar)

### 5-kun testlari va tekshiruv
- [ ] SLA testlari (`freezegun`): `check_sla_overdue` muddati o'tganlarni belgilaydi, qolganlarini yo'q; yakuniy holatlar (`approved`/`rejected`/`completed`) overdue bo'lmaydi; ikkinchi chaqiruvda qayta T7 ketmaydi; `priority` o'zgarganda `sla_deadline` qayta hisoblanadi
- [ ] Dashboard va kesh testlari: rol ruxsatlari (user → `403`, manager faqat o'z bo'limi), stats hisoblash va kesh, kategoriya o'zgarganda `categories:active` tozalanishi
- [ ] Tekshiruv: `docker compose ps` (`web`, `db`, `redis`, `worker`, `beat` up), `/health/` → `{"db": "ok", "redis": "ok"}`, `pytest` yashil, commit

---

## 6-kun: Telegram Xabarnomalar (T1–T7) va `aiogram 3` Bot

> Branch: `feature/bot` · README §6.7, §11.7, §16.2, §17 (14–15-kunlar)

### Xabarnomalar (`apps/notifications/`)
- [ ] `apps/notifications/telegram.py` (`send_message` — `httpx`, `TELEGRAM_BOT_TOKEN`)
- [ ] `apps/notifications/messages.py`: T1 (ariza qabul qilindi), T2 (holat o'zgardi), T3 (bo'lim operatorlariga yangi ariza), T4 (biriktirilgan operatorga), `info_provided` (operatorga), T7 (managerga SLA buzildi) matn shablonlari — **ichki izohlarsiz** (BR-14)
- [ ] `apps/notifications/tasks.py`: `send_telegram_message` (`autoretry_for=(httpx.HTTPError,)`, `retry_backoff=True`, `max_retries=5`), `notify_application_created`, `notify_status_changed`, `notify_assigned`, `notify_info_provided`, `notify_sla_overdue` (ID argument, `chat_id` yo'q bo'lsa jim chiqadi)
- [ ] `apps/applications/services.py` va `check_sla_overdue` dan barcha task'larni `transaction.on_commit(lambda: task.delay(app.id))` bilan chaqirish (Telegram o'chiq bo'lsa ham API buzilmaydi)

### Telegram / Bot Backend API
- [ ] `POST /api/v1/telegram/link/` (login qilgan user → bir martalik `telegram_link_token` → `https://t.me/<bot>?start=<token>`)
- [ ] `POST /api/v1/telegram/confirm/` (`X-Bot-Secret` `secrets.compare_digest` bilan; `telegram_chat_id` saqlaydi, tokenni o'chiradi)
- [ ] `GET /api/v1/bot/applications/?chat_id=` (`X-Bot-Secret`; oxirgi 5 ta ariza)
- [ ] `GET /api/v1/bot/applications/{number}/?chat_id=` (`X-Bot-Secret`; **faqat egasiniki** — BR-19, aks holda `404`; ichki izohlarsiz — BR-14)

### `aiogram 3` Bot (`bot/`)
- [ ] `bot/api_client.py` (`httpx.AsyncClient`, `BACKEND_API_URL`, `X-Bot-Secret` — bazaga ulanmaydi!)
- [ ] `bot/handlers.py` va `bot/main.py`: `/start` (oddiy va `<token>` bilan bog'lash), `/help`, `/my`, `/status AF-YYYY-NNNNNN` va faqat raqam yuborish (README §17.2 formati)
- [ ] `bot/Dockerfile` va `docker-compose.yml` da `bot` servisini ulash

### 6-kun testlari va tekshiruv
- [ ] Testlar: `send_message` mock; status/create/assign/provide-info da `on_commit` bilan task chaqiriladi; noto'g'ri `X-Bot-Secret` → rad (`403`); bot boshqa foydalanuvchining arizasini qaytarmaydi (`404`); xabar shablonlarida ichki izoh yo'q
- [ ] Tekshiruv: 6 ta servis (`web`, `db`, `redis`, `worker`, `beat`, `bot`) birga ishlaydi, real Telegram botda `/start`, `/my`, `/status` va T1–T4 xabarlari sinovdan o'tadi, `pytest` yashil, commit

---

## 7-kun: Testlar (80%+), Xavfsizlik Review, Prod, Deploy va Himoya

> Branch: `feature/deploy` · README §21, §22, §27–§29 (18–25-kunlar)

### Test coverage va kod sifati
- [ ] README §21 dagi barcha majburiy test holatlarini (`write-tests` skill checklisti) 100% yopish
- [ ] `docker compose exec web pytest -v --cov=apps --cov-report=term-missing` — `services.py` va `permissions.py` **≥ 80% coverage**
- [ ] `docker compose exec web ruff check .` va `ruff format --check .` — 0 ta xato
- [ ] `docker compose exec web python manage.py spectacular --validate --fail-on-warn --file /tmp/schema.yml` — 0 ta ogohlantirish

### Xavfsizlik review (`security-review` skill)
- [ ] Barcha §27 "ball kamaytiriladigan holatlar" va §30 xatolarini tekshirish: begona ariza `404` (API + bot), operator boshqa bo'limni ko'ra/boshqara olmaydi, ichki izoh sizmaydi, `/media/` ochiq emas, `status` faqat servisda, `ApplicationHistory` o'zgarmas, `.env`/token/`SECRET_KEY` repoda yo'q

### Production konfiguratsiya va Deployment
- [ ] `docker/entrypoint.sh` (LF: `migrate` → `collectstatic --noinput` → `gunicorn config.wsgi:application -w 3 -b 0.0.0.0:8000`)
- [ ] `docker-compose.prod.yml` (`DEBUG=False`, `DJANGO_SETTINGS_MODULE=config.settings.prod`, kod volume'siz, `restart: unless-stopped`, `postgres_data` va `media_data` volume'lar)
- [ ] Nginx konfiguratsiyasi (statik fayllar, `client_max_body_size 6M`, reverse proxy, HTTPS)
- [ ] Serverga (VPS / Render / Railway) deploy qilish, HTTPS (Let's Encrypt) ulash
- [ ] Production tekshiruvi: `ALLOWED_HOSTS`, `CSRF_TRUSTED_ORIGINS`, `CORS_ALLOWED_ORIGINS`, `/health/` (`db: ok`, `redis: ok`), `docker compose ps` (worker, beat, bot up), `/api/docs/` va `/admin/` statik bilan ochiladi, fayl yuklash va yuklab olish ishlaydi

### Hujjatlashtirish va Himoya (`defense-prep` skill)
- [ ] `README.md` ni o'z loyihangiz README'siga almashtirish (README §29: arxitektura, ER va status diagrammalari, texnologiyalar, Docker ishga tushirish, `.env`, rollar matritsasi, Celery/Beat jadvali, deploy havolasi, bot username, test/coverage natijasi, texnik qarorlar)
- [ ] 10 daqiqalik demo ssenariysini `seed_data` bilan boshidan oxirigacha o'tkazib tekshirish (README §28.2)
- [ ] Himoya kod savollarini (README §28.3 — 10 ta savol) o'z kodingiz fayl/qatorlari bo'yicha takrorlash
- [ ] Test hisoblarni alohida xavfsiz kanal uchun tayyorlash (README'da emas!) va barcha branch'larni `main` ga PR orqali birlashtirib `git push` qilish

---

## Yakuniy topshirish checklist'i (README §29)

### Rollar va ruxsatlar
- [ ] 4 ta rol, rolni faqat admin beradi
- [ ] Queryset qamrovi har bir rol uchun to'g'ri (begona → `404`)
- [ ] Object-level ruxsatlar (`CanManageApplication`)
- [ ] Ichki izohlar user'ga hech qayerda ko'rinmaydi

### Arizalar
- [ ] Noyob `number` (`AF-YYYY-NNNNNN`)
- [ ] 6 ta status, `ALLOWED_TRANSITIONS`, barcha o'tishlar service orqali
- [ ] Har bir o'zgarish `ApplicationHistory` da; tarix o'zgarmas
- [ ] Rad etish sababi majburiy (10–1000 belgi)
- [ ] `take` concurrency'dan himoyalangan

### Fayllar
- [ ] Hajm (5 MB), tur + MIME, son (≤ 5) cheklovlari
- [ ] UUID nomlar, himoyalangan yuklab olish (`/attachments/{id}/download/`)

### Redis / Celery / SLA
- [ ] Xabarnomalar Celery orqali, `on_commit` bilan, retry bilan
- [ ] Celery Beat — `check_sla_overdue` (har 10 daqiqada, T7 bir marta)
- [ ] Dashboard: `stats` (keshlangan), `overdue`, `workload`, `my`

### Telegram
- [ ] Deep link bog'lash, T1–T4, T7
- [ ] `/my`, `/status` — faqat o'z arizalari (BR-19)

### Infratuzilma va sifat
- [ ] `docker compose up -d --build` bilan 6 ta servis ishlaydi
- [ ] `seed_data` command ishlaydi
- [ ] Majburiy testlar o'tadi (`services.py`, `permissions.py` ≥ 80%)
- [ ] Swagger to'liq (tag'lar, tavsiflar, misollar)
- [ ] `.env.example` bor, `.env` repoda yo'q
- [ ] Deploy qilingan (HTTPS) va README to'liq

---

## Eslatma: MVP'dan keyingi qo'shimcha topshiriqlar (README §24)

**E1–E11** (SLA pauza, 7 kunlik avto-rad, `withdrawn`, avtomatik taqsimlash, kategoriya SLA override, baho/reyting, Excel/CSV eksport, dinamik maydonlar, bot inline tugmalar, rate limiting, GitHub Actions) — **MVP yakunlanib, mentor alohida topshirmaguncha QILINMAYDI.**
