# ArizaFlow — arizalar va murojaatlarni boshqarish platformasi (Backend)

> **Backend Practice Program · 3-loyiha · FINAL PROJECT**
> Muddat: **20–25 kun** · Format: individual · Natija: Docker'da ishlaydigan REST API + Celery + Telegram bot + deployment

Bu repozitoriy — **ArizaFlow** loyihasining **faqat backend qismi** uchun. Frontend keyingi bosqichda alohida yaratiladi, shuning uchun bu yerda HTML sahifalar, template'lar yoki frontend kodi yozilmaydi. Sizning vazifangiz — frontend keyinchalik bemalol ulana oladigan, toza, xavfsiz va hujjatlashtirilgan **REST API** yaratish.

Bu — dasturning **yakuniy loyihasi**. **Evently**'da siz Django + DRF asoslarini, **NavbatGo**'da FastAPI, status lifecycle va concurrency'ni o‘rgandingiz. **ArizaFlow**'da shularning hammasi birlashadi va ustiga yangi qatlamlar qo‘shiladi: **4 ta rol**, **bo‘limlar bo‘yicha ruxsatlar**, **fayl yuklash**, **o‘zgarmas tarix (audit log)**, **Redis**, **Celery**, **Celery Beat**, **SLA monitoring** va **Docker**.

---

## Mundarija

1. [Loyiha ssenariysi](#1-loyiha-ssenariysi)
2. [Loyiha maqsadi — nimani o‘rganasiz](#2-loyiha-maqsadi--nimani-organasiz)
3. [Loyiha chegarasi (scope)](#3-loyiha-chegarasi-scope)
4. [Texnologiyalar](#4-texnologiyalar)
5. [Arxitektura](#5-arxitektura)
6. [Rollar va funksiyalar](#6-rollar-va-funksiyalar)
7. [Arizaning hayot sikli](#7-arizaning-hayot-sikli)
8. [Majburiy biznes qoidalari](#8-majburiy-biznes-qoidalari)
9. [SLA Monitoring (challenge)](#9-sla-monitoring-challenge)
10. [Database dizayni](#10-database-dizayni)
11. [API endpointlar](#11-api-endpointlar)
12. [Request / Response namunalari](#12-request--response-namunalari)
13. [Validation va xatolar](#13-validation-va-xatolar)
14. [Ruxsatlar (role-based access)](#14-ruxsatlar-role-based-access)
15. [Fayl yuklash](#15-fayl-yuklash)
16. [Redis va Celery](#16-redis-va-celery)
17. [Telegram bot](#17-telegram-bot)
18. [Tavsiya etilgan loyiha tuzilmasi](#18-tavsiya-etilgan-loyiha-tuzilmasi)
19. [Muhit o‘zgaruvchilari (.env)](#19-muhit-ozgaruvchilari-env)
20. [Docker va ishga tushirish](#20-docker-va-ishga-tushirish)
21. [Testlash](#21-testlash)
22. [Deployment](#22-deployment)
23. [Kunlik ish rejasi](#23-kunlik-ish-rejasi)
24. [MVP'dan keyingi qo‘shimcha topshiriqlar](#24-mvpdan-keyingi-qoshimcha-topshiriqlar)
25. [Git bilan ishlash qoidalari](#25-git-bilan-ishlash-qoidalari)
26. [AI Agentlardan foydalanish qoidalari](#26-ai-agentlardan-foydalanish-qoidalari)
27. [Baholash mezonlari](#27-baholash-mezonlari)
28. [Loyiha himoyasi](#28-loyiha-himoyasi)
29. [Topshirish tartibi va yakuniy checklist](#29-topshirish-tartibi-va-yakuniy-checklist)
30. [Ko‘p uchraydigan xatolar va maslahatlar](#30-kop-uchraydigan-xatolar-va-maslahatlar)
31. [Foydali manbalar](#31-foydali-manbalar)

---

## 1. Loyiha ssenariysi

Tasavvur qiling: bir **universitet**, **o‘quv markazi** yoki **kompaniya**da turli arizalar qog‘ozda yoki Telegram orqali qabul qilinadi. Masalan:

- Talaba o‘qish joyidan **ma’lumotnoma** so‘raydi.
- Xodim **ta’til** olish uchun ariza beradi.
- O‘quvchi **kursni almashtirishni** so‘raydi.
- Xodim **texnik yordamga** murojaat qiladi.
- Talaba **to‘lov bo‘yicha muammo** haqida xabar beradi.

Hozir esa ahvol shunday: arizalar yo‘qolib qoladi, kim mas’ulligi noma’lum, ariza beruvchi "arizam qayerda?" deb qayta-qayta so‘raydi, rahbar esa qaysi arizalar kechikayotganini bilmaydi.

Tashkilot quyidagini xohlaydi:

- Barcha murojaatlar **bitta platforma** orqali qabul qilinsin.
- Har bir ariza tegishli **bo‘limga** tushsin va **mas’ul xodimga** biriktirilsin.
- Ariza holati **shaffof** bo‘lsin: kim, qachon, nima qilgani tarixda saqlansin.
- Ariza beruvchi holatni **saytdan va Telegram botdan** kuzata olsin.
- Rahbar **statistika** va **muddati o‘tgan** arizalarni ko‘rsin.

Siz — shu tizimning **backend developeri**siz.

---

## 2. Loyiha maqsadi — nimani o‘rganasiz

| Ko‘nikma | Loyihada qayerda uchraydi |
| --- | --- |
| **Murakkab role-based access** | 4 ta rol + bo‘lim bo‘yicha cheklov (object-level permissions) |
| **Status management** | 6 ta holat, ruxsat etilgan o‘tishlar, har bir o‘tish uchun alohida huquq |
| **Audit log** | O‘zgarmas `ApplicationHistory` — har bir o‘zgarish yoziladi |
| **File upload** | Fayl biriktirish, validatsiya, himoyalangan yuklab olish |
| **Relational database** | 7 ta bog‘langan model, indekslar, constraint'lar |
| **Service layer** | Biznes logikani view'lardan ajratish |
| **Redis** | Kesh (statistika, kategoriyalar) va Celery broker |
| **Celery** | Fon vazifalari: Telegram xabarnomalar, retry |
| **Celery Beat** | Davriy vazifalar: SLA tekshiruvi |
| **Telegram bot** | Bog‘lash, xabarnomalar, bot orqali holatni tekshirish |
| **Aggregation** | Dashboard statistikasi |
| **Docker** | `docker compose` bilan 6 ta servis |
| **Testing** | Permission, status va biznes qoidalar testlari |
| **Deployment** | Production'ga yaqin muhit |

Loyiha yakunida siz **junior backend developer** sifatida real kompaniyadagi ichki tizimni noldan qura olishingizni isbotlaysiz.

---

## 3. Loyiha chegarasi (scope)

### ✅ Bu repoda qilinadi

- Django + DRF asosidagi REST API.
- PostgreSQL ma’lumotlar bazasi.
- JWT authentication.
- Swagger hujjatlari (drf-spectacular).
- Fayl yuklash va himoyalangan yuklab olish.
- Redis (kesh + broker), Celery (worker + beat).
- Telegram bot (aiogram).
- SLA monitoring.
- Docker + docker-compose.
- Avtomatik testlar.
- Deployment.

### ❌ Bu repoda qilinmaydi

- Frontend — keyingi bosqichda alohida qilinadi.
- Email / SMS xabarnomalar (ixtiyoriy bonus).
- Bir nechta tashkilot (multi-tenant) — tizim **bitta tashkilot** uchun.
- Elektron imzo, hujjat generatsiyasi (PDF ma’lumotnoma va h.k.).

> **Muhim:** API'ni **frontend developer uchun yozayotgandek** loyihalang. Keyinchalik shu API ustiga 4 xil rol uchun 4 xil interfeys quriladi — shuning uchun javoblar formati izchil, xatolar tushunarli va Swagger to‘liq bo‘lishi shart.

---

## 4. Texnologiyalar

### Majburiy

| Texnologiya | Vazifasi |
| --- | --- |
| **Python 3.11+** | Asosiy til |
| **Django 5.x** + **Django REST Framework** | REST API |
| **PostgreSQL** | Ma’lumotlar bazasi |
| **djangorestframework-simplejwt** | JWT authentication |
| **drf-spectacular** | Swagger / OpenAPI |
| **Redis** | Kesh va Celery broker |
| **Celery** + **Celery Beat** | Fon va davriy vazifalar |
| **aiogram 3.x** | Telegram bot |
| **Docker** + **docker compose** | Ishga tushirish va deployment |
| **Git / GitHub** | Versiyalarni boshqarish |

### Tavsiya etiladi

| Kutubxona | Vazifasi |
| --- | --- |
| `django-environ` | `.env` sozlamalari |
| `psycopg[binary]` | PostgreSQL drayveri |
| `django-filter` | Filtrlash |
| `django-redis` | Redis kesh backend |
| `django-cors-headers` | Frontend uchun CORS |
| `django-celery-beat` | Beat jadvalini bazada saqlash (ixtiyoriy) |
| `gunicorn` | Production WSGI server |
| `requests` / `httpx` | Celery task'dan Telegram'ga xabar yuborish |
| `python-magic` | Fayl turini mazmuniga qarab aniqlash (ixtiyoriy) |
| `pytest` + `pytest-django` + `factory-boy` | Testlar |
| `ruff` | Linter va formatlash |

### Bonus

- `flower` — Celery monitoring.
- GitHub Actions — testlar va linter avtomatik.
- `sentry-sdk` — xatolarni kuzatish.
- S3 / MinIO — fayllarni saqlash.

---

## 5. Arxitektura

```mermaid
flowchart LR
    FE[Frontend<br/>keyinchalik] -- HTTPS / JWT --> WEB[Django + DRF<br/>gunicorn]
    BOT[aiogram bot] -- "X-Bot-Secret" --> WEB
    WEB --> DB[(PostgreSQL)]
    WEB -- kesh --> R[(Redis)]
    WEB -- "task.delay()" --> R
    R -- navbat --> W[Celery worker]
    BEAT[Celery Beat] -- "har 10 daqiqada" --> R
    W --> DB
    W -- sendMessage --> TG[Telegram Bot API]
    TG --> BOT
    WEB -- fayllar --> M[/media volume/]
```

**docker compose** servislari:

| Servis | Vazifasi |
| --- | --- |
| `web` | Django API (gunicorn) |
| `db` | PostgreSQL |
| `redis` | Kesh + Celery broker |
| `worker` | Celery worker — xabarnomalarni yuboradi |
| `beat` | Celery Beat — SLA tekshiruvini davriy ishga tushiradi |
| `bot` | aiogram bot |

---

## 6. Rollar va funksiyalar

### 6.1. Rollar

| Rol | Kod | Kim | Qamrovi |
| --- | --- | --- | --- |
| **User** | `user` | Talaba, o‘quvchi, xodim — ariza beruvchi | Faqat o‘z arizalari |
| **Operator** | `operator` | Bo‘lim xodimi — arizani ko‘rib chiqadi | O‘z bo‘limi arizalari; boshqaradi — faqat o‘ziga biriktirilganlarini |
| **Manager** | `manager` | Bo‘lim rahbari | O‘z bo‘limining barcha arizalari va xodimlari |
| **Admin** | `admin` | Tizim administratori | Butun tizim |

> Ochiq ro‘yxatdan o‘tishda **har doim** `user` roli beriladi. `operator`, `manager`, `admin` rollarini **faqat admin** beradi. Operator va manager albatta bitta **bo‘limga** (`Department`) biriktirilgan bo‘lishi kerak.

### 6.2. Bo‘lim va kategoriya tushunchasi

```
Department (Bo‘lim)              Category (Ariza turi)              Default muhimlik
├── Dekanat                      ├── O‘qish joyidan ma’lumotnoma    normal
│                                ├── Kursni almashtirish            normal
├── Buxgalteriya                 ├── To‘lov bo‘yicha muammo         important
├── Kadrlar bo‘limi              ├── Ta’til uchun ariza             normal
└── IT bo‘limi                   └── Texnik yordam                  urgent
```

User ariza yuborganda **kategoriyani** tanlaydi → ariza avtomatik ravishda shu kategoriyaning **bo‘limiga** tushadi → bo‘lim operatorlari uni ko‘radi.

### 6.3. User (ariza beruvchi)

| # | Funksiya | Izoh |
| --- | --- | --- |
| U1 | Ro‘yxatdan o‘tish va login | JWT |
| U2 | Ariza kategoriyasini tanlash | Faqat faol kategoriyalar |
| U3 | Ariza yuborish | Sarlavha, matn, kategoriya |
| U4 | Arizaga fayl yoki rasm biriktirish | Cheklovlar 15-bo‘limda |
| U5 | O‘z arizalari tarixini ko‘rish | Filter, qidiruv, pagination |
| U6 | Ariza holatini kuzatish | Holat + tarix (ichki izohlarsiz) |
| U7 | Arizaga izoh yozish | Operator bilan muloqot |
| U8 | Qo‘shimcha ma’lumot yuborish | `need_info` holatida |
| U9 | Arizani tahrirlash | Faqat `new` holatida |
| U10 | Telegram hisobini bog‘lash | Xabarnomalar va bot orqali kuzatish |

### 6.4. Operator

| # | Funksiya | Izoh |
| --- | --- | --- |
| O1 | Yangi arizalarni ko‘rish | O‘z bo‘limining navbati |
| O2 | Arizani o‘ziga olish ("qabul qilish") | Biriktirilmagan arizani |
| O3 | Arizani ko‘rib chiqish | `new` → `in_review` |
| O4 | Arizani boshqa mas’ul xodimga o‘tkazish | Faqat o‘z bo‘limi operatoriga |
| O5 | Qo‘shimcha ma’lumot so‘rash | `in_review` → `need_info`, savol majburiy |
| O6 | Arizani tasdiqlash | `in_review` → `approved` |
| O7 | Arizani rad etish | Sabab **majburiy** |
| O8 | Ishni yakunlash | `approved` → `completed` |
| O9 | Izoh yozish | Ochiq yoki **ichki** (faqat xodimlar ko‘radi) |
| O10 | Muhimlik darajasini o‘zgartirish | SLA muddati qayta hisoblanadi |

### 6.5. Manager

| # | Funksiya | Izoh |
| --- | --- | --- |
| M1 | Bo‘limdagi barcha arizalarni ko‘rish | Filterlar bilan |
| M2 | Arizani operatorga biriktirish / qayta biriktirish | Faqat o‘z bo‘limi operatorlariga |
| M3 | Operator qila oladigan barcha amallar | O‘z bo‘limi arizalari uchun |
| M4 | Bo‘lim xodimlarini va ularning yuklamasini ko‘rish | Har bir operatorda nechta faol ariza |
| M5 | Bo‘lim statistikasi | Statuslar, kategoriyalar, o‘rtacha ko‘rib chiqish vaqti |
| M6 | Bajarilmagan va muddati o‘tgan arizalarni nazorat qilish | SLA dashboard |

### 6.6. Admin

| # | Funksiya | Izoh |
| --- | --- | --- |
| A1 | Xodimlarni boshqarish | Operator/manager yaratish, rol va bo‘lim berish, bloklash |
| A2 | Bo‘limlarni boshqarish | CRUD |
| A3 | Kategoriyalarni boshqarish | CRUD, faollashtirish/o‘chirish, default muhimlik |
| A4 | Barcha arizalarni ko‘rish va boshqarish | Barcha bo‘limlar bo‘yicha |
| A5 | Umumiy statistika | Butun tashkilot bo‘yicha |
| A6 | SLA nazorati | Barcha muddati o‘tgan arizalar |

### 6.7. Telegram bot

| # | Funksiya | Kimga |
| --- | --- | --- |
| T1 | Ariza muvaffaqiyatli yuborilganda xabar | Ariza beruvchiga |
| T2 | Ariza holati o‘zgarganda xabar | Ariza beruvchiga |
| T3 | Yangi ariza kelganda bildirishnoma | Bo‘lim operatorlariga |
| T4 | Ariza biriktirilganda bildirishnoma | Biriktirilgan operatorga |
| T5 | Bot orqali o‘z arizalari holatini tekshirish (`/my`) | Ariza beruvchiga |
| T6 | Ariza ID orqali murojaatni topish (`/status AF-2026-000123`) | Faqat **o‘z** arizasini |
| T7 | SLA muddati o‘tganda ogohlantirish | Bo‘lim manageriga |

---

## 7. Arizaning hayot sikli

### 7.1. Holatlar

| Status | Kod | Ma’nosi |
| --- | --- | --- |
| New | `new` | Yangi yuborilgan ariza |
| In Review | `in_review` | Ariza ko‘rib chiqilmoqda |
| Need More Information | `need_info` | Ariza beruvchidan qo‘shimcha ma’lumot so‘ralgan |
| Approved | `approved` | Ariza tasdiqlangan |
| Rejected | `rejected` | Ariza rad etilgan (yakuniy) |
| Completed | `completed` | Murojaat bo‘yicha ish yakunlangan (yakuniy) |

### 7.2. Holatlar diagrammasi

```mermaid
stateDiagram-v2
    [*] --> new: User yubordi
    new --> in_review: Operator ko‘rib chiqishni boshladi
    in_review --> need_info: Qo‘shimcha ma’lumot so‘raldi
    need_info --> in_review: User ma’lumot yubordi
    in_review --> approved: Tasdiqlandi
    in_review --> rejected: Rad etildi (sabab majburiy)
    need_info --> rejected: Rad etildi (sabab majburiy)
    approved --> completed: Ish yakunlandi
    rejected --> [*]
    completed --> [*]
```

### 7.3. O‘tishlar jadvali

| Dan | Ga | Kim | Shart / majburiy maydon |
| --- | --- | --- | --- |
| `new` | `in_review` | Biriktirilgan operator, manager, admin | Arizada `assigned_to` bo‘lishi shart |
| `in_review` | `need_info` | Biriktirilgan operator, manager, admin | `comment` — savol matni majburiy |
| `need_info` | `in_review` | **Faqat ariza egasi** (`provide-info` orqali) | `comment` — javob matni majburiy |
| `in_review` | `approved` | Biriktirilgan operator, manager, admin | — |
| `in_review` | `rejected` | Biriktirilgan operator, manager, admin | `reason` majburiy |
| `need_info` | `rejected` | Biriktirilgan operator, manager, admin | `reason` majburiy |
| `approved` | `completed` | Biriktirilgan operator, manager, admin | — |
| `rejected` / `completed` | — | Hech kim | Yakuniy holat |

Ruxsat etilmagan o‘tish → `409 Conflict`, `code = invalid_status_transition`.

Barcha o‘tishlar **bitta joyda** tavsiflanadi:

```python
ALLOWED_TRANSITIONS = {
    Status.NEW:       {Status.IN_REVIEW},
    Status.IN_REVIEW: {Status.NEED_INFO, Status.APPROVED, Status.REJECTED},
    Status.NEED_INFO: {Status.IN_REVIEW, Status.REJECTED},
    Status.APPROVED:  {Status.COMPLETED},
    Status.REJECTED:  set(),
    Status.COMPLETED: set(),
}
```

### 7.4. Holat o‘zgarishi algoritmi (service layer)

```
change_status(application, actor, new_status, comment=None, reason=None)
│
├── transaction.atomic() ichida arizani QULFLAB olish (select_for_update)
├── actor bu arizani boshqara oladimi?                        yo‘q → 403 / 404
├── new_status ALLOWED_TRANSITIONS[current] ichidami?          yo‘q → 409 invalid_status_transition
├── Majburiy maydonlar bormi? (rejected → reason, need_info → comment)  yo‘q → 400
├── new → in_review bo‘lsa: assigned_to bormi?                 yo‘q → 400 not_assigned
│
├── application.status = new_status (+ reviewed_at / resolved_at / closed_at)
├── ApplicationHistory yozuvi (from_status, to_status, actor, note)
├── comment bo‘lsa — ApplicationComment yaratish
├── SLA: yakuniy qaror bo‘lsa — sla_met hisoblash
│
└── transaction.on_commit → notify_status_changed.delay(application.id)
```

---

## 8. Majburiy biznes qoidalari

### 8.1. Topshiriqda berilgan qoidalar

| # | Qoida | Qanday amalga oshiriladi |
| --- | --- | --- |
| **BR-1** | Foydalanuvchi **faqat o‘z** arizalarini ko‘ra oladi | `get_queryset()` rol bo‘yicha filtrlanadi; begona ariza → `404` |
| **BR-2** | Operator **faqat o‘ziga tegishli yoki ruxsat berilgan** arizalarni boshqaradi | O‘z bo‘limi arizalarini **ko‘radi**, faqat o‘ziga biriktirilganlarini **boshqaradi** |
| **BR-3** | Har bir arizaga **noyob ID** beriladi | `number` maydoni: `AF-2026-000123`, `unique=True` |
| **BR-4** | Ariza holati **ruxsat etilgan ketma-ketlikda** o‘zgaradi | `ALLOWED_TRANSITIONS` + service layer |
| **BR-5** | Har bir status o‘zgarishi **tarixda** saqlanadi | `ApplicationHistory` — faqat yaratiladi, hech qachon o‘zgartirilmaydi/o‘chirilmaydi |
| **BR-6** | Foydalanuvchi ariza ko‘rib chiqilayotganda uni **o‘zboshimchalik bilan o‘zgartira olmaydi** | Tahrirlash faqat `new` holatida; `need_info` da faqat `provide-info` orqali |
| **BR-7** | Rad etilgan ariza uchun **sabab ko‘rsatilishi shart** | `rejection_reason` majburiy, kamida 10 belgi |

### 8.2. Qo‘shimcha qoidalar (tizim to‘g‘ri ishlashi uchun zarur)

| # | Qoida |
| --- | --- |
| **BR-8** | Ochiq ro‘yxatdan o‘tishda faqat `user` roli beriladi. Rolni faqat admin o‘zgartiradi. |
| **BR-9** | Operator va manager albatta bo‘limga biriktirilgan bo‘ladi; `user` va `admin` — bo‘limsiz. |
| **BR-10** | Ariza faqat **o‘sha bo‘lim** operatoriga biriktiriladi. |
| **BR-11** | Faqat **faol** kategoriyaga ariza yuborish mumkin. |
| **BR-12** | Ariza `department` maydoni kategoriyadan avtomatik olinadi — user tanlamaydi. |
| **BR-13** | `priority` ni user tanlamaydi — kategoriyadan olinadi; uni faqat xodim o‘zgartiradi. |
| **BR-14** | **Ichki izohlar** (`is_internal = true`) ariza beruvchiga hech qachon ko‘rinmaydi — API'da ham, botda ham. |
| **BR-15** | User fayl yuklashi va o‘chirishi faqat `new` va `need_info` holatlarida mumkin. |
| **BR-16** | Yakuniy holatdagi (`rejected`, `completed`) arizaga izoh ham, fayl ham qo‘shilmaydi. |
| **BR-17** | Ikki operator bir vaqtda bitta arizani "o‘ziga ola" olmaydi — faqat bittasi muvaffaqiyatli bo‘ladi. |
| **BR-18** | Fayllar ommaviy URL orqali emas, **ruxsat tekshiriladigan** endpoint orqali yuklab olinadi. |
| **BR-19** | Bot arizani **faqat uning egasiga** ko‘rsatadi — begona ID yuborilsa "topilmadi". |
| **BR-20** | Bloklangan (`is_active = false`) xodimga ariza biriktirilmaydi; bloklangan foydalanuvchi login qila olmaydi. |

---

## 9. SLA Monitoring (challenge)

**SLA** (Service Level Agreement) — arizani ko‘rib chiqish uchun belgilangan **maksimal muddat**.

### 9.1. Muhimlik darajalari

| Priority | Kod | Muddat (default) |
| --- | --- | --- |
| Oddiy | `normal` | 24 soat |
| Muhim | `important` | 8 soat |
| Shoshilinch | `urgent` | 2 soat |

Muddatlar kodga "qattiq" yozilmaydi — `.env` / settings orqali sozlanadi (`SLA_HOURS_NORMAL`, `SLA_HOURS_IMPORTANT`, `SLA_HOURS_URGENT`).

### 9.2. Qoidalar

- Ariza yaratilganda: `sla_deadline = created_at + SLA_HOURS[priority]`.
- Xodim `priority` ni o‘zgartirsa: `sla_deadline = created_at + SLA_HOURS[yangi_priority]` (tarixga yoziladi).
- SLA **yakuniy qaror** (`approved` yoki `rejected`) qabul qilinganda to‘xtaydi. Shu payt `resolved_at` yoziladi va `sla_met = resolved_at <= sla_deadline` hisoblanadi.
- Qaror qabul qilinmagan va `now > sla_deadline` bo‘lgan ariza — **muddati o‘tgan** (`is_overdue = true`).

### 9.3. Celery Beat vazifasi

`check_sla_overdue` — har **10 daqiqada** ishlaydi:

1. `status in (new, in_review, need_info)`, `is_overdue = false`, `sla_deadline < now` bo‘lgan arizalarni topadi.
2. Ularni `is_overdue = true` deb belgilaydi (bitta `update()` so‘rovi bilan).
3. Har bir bunday ariza uchun `ApplicationHistory` ga `sla_breached` yozuvi qo‘shadi.
4. Bo‘lim manageriga Telegram orqali ogohlantirish yuboradi (T7) — **bir ariza uchun faqat bir marta**.

### 9.4. Dashboard'da ko‘rinishi

- `GET /api/v1/dashboard/overdue/` — muddati o‘tgan arizalar, eng kechikkani birinchi.
- `GET /api/v1/dashboard/stats/` — `overdue_count`, `sla_met_percent`.
- Arizalar ro‘yxatida filter: `?is_overdue=true`.
- Har bir ariza javobida: `sla_deadline`, `is_overdue`, `time_left_seconds` (manfiy bo‘lsa — kechikkan).

---

## 10. Database dizayni

Topshiriqda berilgan 7 ta model: **`User`**, **`Department`**, **`Category`**, **`Application`**, **`ApplicationComment`**, **`ApplicationAttachment`**, **`ApplicationHistory`**.

### 10.1. ER diagramma

```mermaid
erDiagram
    DEPARTMENT ||--o{ USER : "xodimlari"
    DEPARTMENT ||--o{ CATEGORY : "kategoriyalari"
    DEPARTMENT ||--o{ APPLICATION : "arizalari"
    CATEGORY ||--o{ APPLICATION : "turi"
    USER ||--o{ APPLICATION : "ariza beruvchi"
    USER ||--o{ APPLICATION : "mas'ul xodim"
    APPLICATION ||--o{ APPLICATION_COMMENT : "izohlar"
    APPLICATION ||--o{ APPLICATION_ATTACHMENT : "fayllar"
    APPLICATION ||--o{ APPLICATION_HISTORY : "tarix"
    USER ||--o{ APPLICATION_COMMENT : "muallif"
    USER ||--o{ APPLICATION_ATTACHMENT : "yuklagan"
    USER ||--o{ APPLICATION_HISTORY : "bajaruvchi"

    USER {
        int id PK
        string email UK
        string first_name
        string last_name
        string phone_number
        string role "user | operator | manager | admin"
        int department_id FK "null"
        bool is_active
        bigint telegram_chat_id UK "null"
        string telegram_link_token UK "null"
    }

    DEPARTMENT {
        int id PK
        string name UK
        string code UK
        text description
        bool is_active
    }

    CATEGORY {
        int id PK
        int department_id FK
        string name
        text description
        string default_priority "normal | important | urgent"
        bool is_active
    }

    APPLICATION {
        int id PK
        string number UK "AF-2026-000123"
        int applicant_id FK
        int category_id FK
        int department_id FK
        int assigned_to_id FK "null"
        string title
        text description
        string status
        string priority
        text rejection_reason "null"
        datetime sla_deadline
        bool is_overdue
        bool sla_met "null"
        datetime created_at
        datetime updated_at
        datetime reviewed_at "null"
        datetime resolved_at "null"
        datetime closed_at "null"
    }

    APPLICATION_COMMENT {
        int id PK
        int application_id FK
        int author_id FK
        text text
        bool is_internal
        datetime created_at
    }

    APPLICATION_ATTACHMENT {
        int id PK
        int application_id FK
        int uploaded_by_id FK
        file file
        string original_name
        string content_type
        int size
        datetime created_at
    }

    APPLICATION_HISTORY {
        int id PK
        int application_id FK
        int actor_id FK "null = tizim"
        string action
        string from_status "null"
        string to_status "null"
        json details
        text note "null"
        datetime created_at
    }
```

### 10.2. `User`

`AbstractUser` dan meros oling, login — `email` orqali. **Custom User'ni birinchi `migrate` dan oldin yarating.**

| Maydon | Turi | Izoh |
| --- | --- | --- |
| `email` | `EmailField(unique=True)` | `USERNAME_FIELD` |
| `first_name`, `last_name` | `CharField` | |
| `phone_number` | `CharField(blank=True)` | `+998XXXXXXXXX` |
| `role` | `CharField(choices)` | `user` (default), `operator`, `manager`, `admin` |
| `department` | `FK(Department, null=True, on_delete=PROTECT)` | Operator/manager uchun majburiy |
| `telegram_chat_id` | `BigIntegerField(null=True, unique=True)` | |
| `telegram_link_token` | `CharField(null=True, unique=True)` | |

`CheckConstraint`: `role in (operator, manager)` bo‘lsa `department` bo‘sh bo‘lmasligi kerak.

### 10.3. `Department`

| Maydon | Turi | Izoh |
| --- | --- | --- |
| `name` | `CharField(unique=True)` | "Buxgalteriya" |
| `code` | `SlugField(unique=True)` | `accounting` |
| `description` | `TextField(blank=True)` | |
| `is_active` | `BooleanField` | |

### 10.4. `Category`

| Maydon | Turi | Izoh |
| --- | --- | --- |
| `department` | `FK(Department, on_delete=PROTECT)` | Ariza qaysi bo‘limga tushishi |
| `name` | `CharField` | "To‘lov bo‘yicha muammo" |
| `description` | `TextField(blank=True)` | User uchun ko‘rsatma: "Chek nusxasini biriktiring" |
| `default_priority` | `CharField(choices)` | `normal` / `important` / `urgent` |
| `is_active` | `BooleanField` | |

`UniqueConstraint(department, name)`.

### 10.5. `Application`

| Maydon | Turi | Izoh |
| --- | --- | --- |
| `number` | `CharField(unique=True, db_index=True)` | `AF-{yil}-{id:06d}` — tashqi ID |
| `applicant` | `FK(User, on_delete=PROTECT, related_name="applications")` | |
| `category` | `FK(Category, on_delete=PROTECT)` | |
| `department` | `FK(Department, on_delete=PROTECT)` | Kategoriyadan nusxa — kategoriya boshqa bo‘limga ko‘chsa ham ariza joyida qoladi |
| `assigned_to` | `FK(User, null=True, on_delete=SET_NULL, related_name="assigned_applications")` | |
| `title` | `CharField(max_length=200)` | |
| `description` | `TextField` | |
| `status` | `CharField(choices, db_index=True)` | |
| `priority` | `CharField(choices)` | |
| `rejection_reason` | `TextField(null=True)` | |
| `sla_deadline` | `DateTimeField` | |
| `is_overdue` | `BooleanField(default=False, db_index=True)` | |
| `sla_met` | `BooleanField(null=True)` | Qaror qabul qilingunga qadar `null` |
| `created_at`, `updated_at` | `DateTimeField` | |
| `reviewed_at` | `DateTimeField(null=True)` | Birinchi marta `in_review` ga o‘tgan vaqt |
| `resolved_at` | `DateTimeField(null=True)` | `approved` / `rejected` vaqti |
| `closed_at` | `DateTimeField(null=True)` | `completed` / `rejected` vaqti |

**Indekslar:** `(department, status)`, `(assigned_to, status)`, `(applicant, created_at)`, `(is_overdue, status)`.

> **Nega `on_delete=PROTECT`?** Arizasi bor foydalanuvchi yoki kategoriya o‘chirilsa, tarix yo‘qolmasligi kerak. O‘chirish o‘rniga `is_active = false` qilinadi.

**Noyob raqam generatsiyasi:**

```python
def save(self, *args, **kwargs):
    creating = self.pk is None
    super().save(*args, **kwargs)
    if creating and not self.number:
        self.number = f"AF-{self.created_at:%Y}-{self.pk:06d}"
        super().save(update_fields=["number"])
```

> Nega `id` ning o‘zini emas? `number` — inson o‘qiy oladigan, telefonda aytsa bo‘ladigan va botga yozsa bo‘ladigan identifikator. URL'larda va botda aynan `number` ishlatiladi.

### 10.6. `ApplicationComment`

| Maydon | Turi | Izoh |
| --- | --- | --- |
| `application` | `FK(Application, on_delete=CASCADE, related_name="comments")` | |
| `author` | `FK(User, on_delete=PROTECT)` | |
| `text` | `TextField` | 1–2000 belgi |
| `is_internal` | `BooleanField(default=False)` | `true` — faqat xodimlar ko‘radi; user `true` yubora olmaydi |
| `created_at` | `DateTimeField(auto_now_add=True)` | |

### 10.7. `ApplicationAttachment`

| Maydon | Turi | Izoh |
| --- | --- | --- |
| `application` | `FK(Application, on_delete=CASCADE, related_name="attachments")` | |
| `uploaded_by` | `FK(User, on_delete=PROTECT)` | |
| `file` | `FileField(upload_to=attachment_upload_path)` | `applications/<number>/<uuid>.<ext>` |
| `original_name` | `CharField` | Foydalanuvchi yuklagan asl nom |
| `content_type` | `CharField` | |
| `size` | `PositiveIntegerField` | Baytlarda |
| `created_at` | `DateTimeField(auto_now_add=True)` | |

### 10.8. `ApplicationHistory`

| Maydon | Turi | Izoh |
| --- | --- | --- |
| `application` | `FK(Application, on_delete=CASCADE, related_name="history")` | |
| `actor` | `FK(User, null=True, on_delete=SET_NULL)` | `null` — tizim (masalan, Celery Beat) |
| `action` | `CharField(choices)` | Pastdagi jadvalga qarang |
| `from_status`, `to_status` | `CharField(null=True)` | |
| `details` | `JSONField(default=dict)` | Masalan: `{"from_assignee": 4, "to_assignee": 7}` |
| `note` | `TextField(null=True)` | Sabab, izoh |
| `created_at` | `DateTimeField(auto_now_add=True)` | |

| `action` | Qachon yoziladi |
| --- | --- |
| `created` | Ariza yaratildi |
| `updated` | User `new` holatida arizani tahrirladi |
| `status_changed` | Har bir status o‘zgarishi |
| `assigned` | Ariza biriktirildi / qayta biriktirildi |
| `priority_changed` | Muhimlik o‘zgardi (SLA qayta hisoblandi) |
| `info_provided` | User qo‘shimcha ma’lumot yubordi |
| `sla_breached` | SLA muddati o‘tdi (tizim) |

> **Tarix o‘zgarmas:** `ApplicationHistory` uchun **update** va **delete** endpointlari bo‘lmaydi. Django Admin'da ham faqat o‘qish rejimida bo‘lsin (`has_change_permission`, `has_delete_permission` → `False`).

---

## 11. API endpointlar

Barcha endpointlar `/api/v1/` prefiksi bilan. Ariza URL'larida `{number}` — `AF-2026-000123` ko‘rinishidagi noyob ID.

### 11.1. Auth

| Method | Endpoint | Kim | Tavsif |
| --- | --- | --- | --- |
| `POST` | `/auth/register/` | Hamma | Ro‘yxatdan o‘tish (rol har doim `user`) |
| `POST` | `/auth/login/` | Hamma | `access` + `refresh` |
| `POST` | `/auth/token/refresh/` | Hamma | Yangi `access` |
| `GET` | `/auth/me/` | Login qilgan | O‘z profili (rol, bo‘lim) |
| `PATCH` | `/auth/me/` | Login qilgan | Ism, telefon |

### 11.2. Bo‘limlar va kategoriyalar

| Method | Endpoint | Kim | Tavsif |
| --- | --- | --- | --- |
| `GET` | `/departments/` | Login qilgan | Bo‘limlar ro‘yxati |
| `POST` | `/departments/` | Admin | Bo‘lim yaratish |
| `PATCH` | `/departments/{id}/` | Admin | Tahrirlash |
| `DELETE` | `/departments/{id}/` | Admin | Arizasi/xodimi bo‘lsa — `409` |
| `GET` | `/categories/` | Login qilgan | User — faqat faollari; xodim — barchasi (`?department=`) |
| `POST` | `/categories/` | Admin | Kategoriya yaratish |
| `PATCH` | `/categories/{id}/` | Admin | Tahrirlash, `is_active` |
| `DELETE` | `/categories/{id}/` | Admin | Arizasi bo‘lsa — `409`, nofaol qilish kerak |

### 11.3. Xodimlarni boshqarish

| Method | Endpoint | Kim | Tavsif |
| --- | --- | --- | --- |
| `GET` | `/staff/` | Manager, Admin | Manager — o‘z bo‘limi; admin — hammasi (`?role=&department=&is_active=`) |
| `POST` | `/staff/` | Admin | Operator/manager yaratish |
| `GET` | `/staff/{id}/` | Manager, Admin | Xodim + yuklamasi (faol arizalar soni) |
| `PATCH` | `/staff/{id}/` | Admin | Rol, bo‘lim, `is_active` |
| `GET` | `/users/` | Admin | Barcha foydalanuvchilar |
| `PATCH` | `/users/{id}/role/` | Admin | Rolni o‘zgartirish (masalan, userni operator qilish) |

### 11.4. Arizalar

| Method | Endpoint | Kim | Tavsif |
| --- | --- | --- | --- |
| `POST` | `/applications/` | User | Ariza yuborish |
| `GET` | `/applications/` | Hamma (rolga qarab) | Ro‘yxat — qamrov 14-bo‘limda |
| `GET` | `/applications/{number}/` | Ruxsati borlar | Batafsil |
| `PATCH` | `/applications/{number}/` | Ariza egasi | Faqat `new` holatida: `title`, `description` |
| `POST` | `/applications/{number}/take/` | Operator | Biriktirilmagan arizani o‘ziga olish |
| `POST` | `/applications/{number}/assign/` | Manager, Admin, biriktirilgan operator | `{ "operator_id": 7 }` |
| `POST` | `/applications/{number}/change-status/` | Xodimlar | `{ "status": "...", "comment": "...", "reason": "..." }` |
| `POST` | `/applications/{number}/provide-info/` | Ariza egasi | `need_info` → `in_review`, `{ "comment": "..." }` |
| `POST` | `/applications/{number}/change-priority/` | Xodimlar | `{ "priority": "urgent", "note": "..." }` |
| `GET` | `/applications/{number}/history/` | Ruxsati borlar | Tarix (user uchun ichki ma’lumotlarsiz) |

**`GET /applications/` filterlari:**

| Parametr | Misol |
| --- | --- |
| `status` | `?status=in_review` (bir nechtasi: `?status=new,in_review`) |
| `category` | `?category=4` |
| `department` | `?department=2` (admin uchun) |
| `priority` | `?priority=urgent` |
| `assigned_to` | `?assigned_to=7`, `?assigned_to=me`, `?assigned_to=none` |
| `is_overdue` | `?is_overdue=true` |
| `created_from`, `created_to` | `?created_from=2026-12-01&created_to=2026-12-31` |
| `search` | `?search=ma'lumotnoma` — `number`, `title`, `description` bo‘yicha |
| `ordering` | `?ordering=-created_at`, `sla_deadline`, `priority` |

### 11.5. Izohlar va fayllar

| Method | Endpoint | Kim | Tavsif |
| --- | --- | --- | --- |
| `GET` | `/applications/{number}/comments/` | Ruxsati borlar | User ichki izohlarni ko‘rmaydi |
| `POST` | `/applications/{number}/comments/` | Ruxsati borlar | `{ "text": "...", "is_internal": false }` |
| `GET` | `/applications/{number}/attachments/` | Ruxsati borlar | Fayllar ro‘yxati |
| `POST` | `/applications/{number}/attachments/` | Ariza egasi, xodimlar | `multipart/form-data`, maydon: `file` |
| `GET` | `/attachments/{id}/download/` | Ruxsati borlar | Faylni yuklab olish (ruxsat tekshiriladi) |
| `DELETE` | `/attachments/{id}/` | Yuklagan shaxs | Faqat `new` / `need_info` holatida |

### 11.6. Dashboard

| Method | Endpoint | Kim | Tavsif |
| --- | --- | --- | --- |
| `GET` | `/dashboard/stats/` | Manager, Admin | Umumiy statistika (Redis kesh, 5 daqiqa) |
| `GET` | `/dashboard/overdue/` | Manager, Admin | Muddati o‘tgan arizalar |
| `GET` | `/dashboard/workload/` | Manager, Admin | Operatorlar yuklamasi |
| `GET` | `/dashboard/my/` | Operator | Menga biriktirilganlar: statuslar bo‘yicha soni, yaqin muddatlar |

### 11.7. Telegram

| Method | Endpoint | Kim | Tavsif |
| --- | --- | --- | --- |
| `POST` | `/telegram/link/` | Login qilgan | Bog‘lash havolasi |
| `POST` | `/telegram/confirm/` | Bot (`X-Bot-Secret`) | Hisobni bog‘lash |
| `GET` | `/bot/applications/?chat_id=` | Bot (`X-Bot-Secret`) | Shu chat egasining oxirgi 5 ta arizasi |
| `GET` | `/bot/applications/{number}/?chat_id=` | Bot (`X-Bot-Secret`) | Faqat egasiga tegishli bo‘lsa |

### 11.8. Hujjatlar va xizmat

| Endpoint | Tavsif |
| --- | --- |
| `/api/docs/` | Swagger UI |
| `/api/schema/` | OpenAPI schema |
| `/admin/` | Django Admin |
| `/health/` | DB va Redis holati: `{"db": "ok", "redis": "ok"}` |

---

## 12. Request / Response namunalari

### 12.1. Ariza yuborish

**Request** — `POST /api/v1/applications/`

```json
{
  "category_id": 4,
  "title": "Stipendiya to‘lovi kelmadi",
  "description": "Noyabr oyi stipendiyasi kartaga tushmadi. Karta raqami: 8600 **** **** 1234."
}
```

**Response** — `201 Created`

```json
{
  "number": "AF-2026-000123",
  "title": "Stipendiya to‘lovi kelmadi",
  "description": "Noyabr oyi stipendiyasi kartaga tushmadi. Karta raqami: 8600 **** **** 1234.",
  "category": { "id": 4, "name": "To‘lov bo‘yicha muammo" },
  "department": { "id": 2, "name": "Buxgalteriya" },
  "status": "new",
  "priority": "important",
  "assigned_to": null,
  "sla_deadline": "2026-12-02T18:30:00+05:00",
  "is_overdue": false,
  "time_left_seconds": 28800,
  "attachments_count": 0,
  "comments_count": 0,
  "created_at": "2026-12-02T10:30:00+05:00"
}
```

> `department`, `priority`, `status`, `sla_deadline` ni **backend** belgilaydi. User ularni yuborsa ham e’tiborga olinmaydi (`read_only`).

### 12.2. Arizani o‘ziga olish (operator)

**Request** — `POST /api/v1/applications/AF-2026-000123/take/`

**Response** — `200 OK`

```json
{
  "number": "AF-2026-000123",
  "status": "new",
  "assigned_to": { "id": 7, "full_name": "Dilnoza Rahimova" }
}
```

Agar boshqa operator allaqachon olgan bo‘lsa — `409`:

```json
{ "detail": "Ariza allaqachon boshqa xodimga biriktirilgan.", "code": "already_assigned" }
```

### 12.3. Qo‘shimcha ma’lumot so‘rash

**Request** — `POST /api/v1/applications/AF-2026-000123/change-status/`

```json
{
  "status": "need_info",
  "comment": "Iltimos, bank kartangizning to‘liq rekvizitlari va talaba guvohnomasi nusxasini biriktiring."
}
```

### 12.4. Qo‘shimcha ma’lumot yuborish (user)

**Request** — `POST /api/v1/applications/AF-2026-000123/provide-info/`

```json
{
  "comment": "Talaba guvohnomasi va karta rekvizitlarini biriktirdim."
}
```

**Response** — `200 OK` — ariza holati `in_review` ga qaytadi, operatorga xabar ketadi.

### 12.5. Rad etish

**Request** — `POST /api/v1/applications/AF-2026-000123/change-status/`

```json
{
  "status": "rejected",
  "reason": "Stipendiya 5-dekabrgacha to‘lanadi. Muddat hali o‘tmagan."
}
```

`reason` bo‘lmasa — `400`:

```json
{ "reason": ["Rad etish sababi majburiy."] }
```

### 12.6. Ariza tarixi

**Request** — `GET /api/v1/applications/AF-2026-000123/history/`

**Response** — `200 OK`

```json
[
  { "action": "created", "actor": "Aziz Karimov", "to_status": "new", "created_at": "2026-12-02T10:30:00+05:00" },
  { "action": "assigned", "actor": "Dilnoza Rahimova", "details": { "to_assignee": "Dilnoza Rahimova" }, "created_at": "2026-12-02T10:45:00+05:00" },
  { "action": "status_changed", "actor": "Dilnoza Rahimova", "from_status": "new", "to_status": "in_review", "created_at": "2026-12-02T10:46:00+05:00" },
  { "action": "status_changed", "actor": "Dilnoza Rahimova", "from_status": "in_review", "to_status": "need_info", "note": "Iltimos, bank kartangizning...", "created_at": "2026-12-02T11:10:00+05:00" },
  { "action": "info_provided", "actor": "Aziz Karimov", "from_status": "need_info", "to_status": "in_review", "created_at": "2026-12-02T14:02:00+05:00" },
  { "action": "status_changed", "actor": "Dilnoza Rahimova", "from_status": "in_review", "to_status": "rejected", "note": "Stipendiya 5-dekabrgacha to‘lanadi...", "created_at": "2026-12-02T15:20:00+05:00" }
]
```

### 12.7. Dashboard statistikasi

**Request** — `GET /api/v1/dashboard/stats/?date_from=2026-12-01&date_to=2026-12-31`

**Response** — `200 OK`

```json
{
  "total": 214,
  "by_status": {
    "new": 12, "in_review": 31, "need_info": 9,
    "approved": 48, "rejected": 27, "completed": 87
  },
  "by_priority": { "normal": 150, "important": 49, "urgent": 15 },
  "by_category": [
    { "category": "O‘qish joyidan ma’lumotnoma", "count": 96 },
    { "category": "To‘lov bo‘yicha muammo", "count": 41 }
  ],
  "overdue_count": 6,
  "sla_met_percent": 91.4,
  "avg_resolution_hours": 9.7,
  "cached_at": "2026-12-20T12:00:00+05:00"
}
```

---

## 13. Validation va xatolar

### 13.1. HTTP status kodlari

| Kod | Qachon |
| --- | --- |
| `200` / `201` / `204` | Muvaffaqiyat |
| `400` | Validation yoki biznes qoida buzildi |
| `401` | Token yo‘q / yaroqsiz |
| `403` | Rol yetarli emas (masalan, user `change-status` chaqirdi) |
| `404` | Topilmadi **yoki foydalanuvchining qamrovidan tashqarida** |
| `409` | Holat bilan to‘qnashuv: noto‘g‘ri o‘tish, allaqachon biriktirilgan |
| `413` | Fayl hajmi juda katta |

> Begona arizaga `403` emas, `404` qaytaring — aks holda "bunday raqamli ariza mavjud" degan ma’lumot oshkor bo‘ladi.

### 13.2. Biznes xatolar uchun yagona format

```json
{ "detail": "Inson o‘qiy oladigan xabar", "code": "mashina_oqiy_oladigan_kod" }
```

DRF'da buni custom exception + `EXCEPTION_HANDLER` orqali qiling:

```python
class BusinessError(APIException):
    status_code = 400
    def __init__(self, code: str, detail: str, status_code: int | None = None):
        super().__init__(detail=detail, code=code)
        if status_code:
            self.status_code = status_code
```

| `code` | Status | Misol `detail` |
| --- | --- | --- |
| `invalid_status_transition` | 409 | Arizani bu holatga o‘tkazib bo‘lmaydi. |
| `not_assigned` | 400 | Avval arizani mas’ul xodimga biriktiring. |
| `already_assigned` | 409 | Ariza allaqachon boshqa xodimga biriktirilgan. |
| `not_your_application` | 403 | Bu ariza sizga biriktirilmagan. |
| `assignee_wrong_department` | 400 | Xodim boshqa bo‘limga tegishli. |
| `assignee_inactive` | 400 | Bloklangan xodimga ariza biriktirib bo‘lmaydi. |
| `category_inactive` | 400 | Bu kategoriya bo‘yicha ariza qabul qilinmaydi. |
| `application_locked` | 409 | Ko‘rib chiqilayotgan arizani tahrirlab bo‘lmaydi. |
| `application_closed` | 409 | Yopilgan arizaga o‘zgartirish kiritib bo‘lmaydi. |
| `file_too_large` | 413 | Fayl hajmi 5 MB dan oshmasligi kerak. |
| `file_type_not_allowed` | 400 | Faqat PDF, JPG, PNG, DOCX fayllar qabul qilinadi. |
| `too_many_files` | 400 | Bitta arizaga ko‘pi bilan 5 ta fayl biriktiriladi. |
| `has_related_objects` | 409 | Bog‘langan arizalar bor — o‘chirish o‘rniga nofaol qiling. |

### 13.3. Validation qoidalari

**User / xodim:**

- `email` unikal; `password` — `validate_password`; `phone_number` — `^\+998\d{9}$`.
- `role` va `department` — ro‘yxatdan o‘tishda va `/auth/me/` da `read_only`.
- Operator/manager yaratishda `department` majburiy.

**Application:**

- `title` — 5–200 belgi; `description` — 10–5000 belgi.
- `category` — mavjud va faol.

**Comment:**

- `text` — 1–2000 belgi.
- `is_internal = true` — faqat xodimlar uchun; user yuborsa → `400` (yoki e’tiborsiz qoldirilib `false` saqlanadi — tanlovingizni README'da yozing).

**Status o‘zgarishi:**

- `rejected` → `reason` 10–1000 belgi.
- `need_info` → `comment` 10–1000 belgi.

---

## 14. Ruxsatlar (role-based access)

### 14.1. Kim nimani ko‘radi (queryset qamrovi)

| Rol | `GET /applications/` nimani qaytaradi |
| --- | --- |
| `user` | `applicant = request.user` |
| `operator` | `department = request.user.department` |
| `manager` | `department = request.user.department` |
| `admin` | Hammasi |

```python
def get_queryset(self):
    user = self.request.user
    qs = Application.objects.select_related("category", "department", "applicant", "assigned_to")
    if user.role == Role.ADMIN:
        return qs
    if user.role in (Role.OPERATOR, Role.MANAGER):
        return qs.filter(department_id=user.department_id)
    return qs.filter(applicant=user)
```

> Ruxsatni **queryset** darajasida qo‘llang — shunda begona ariza `get_object()` da avtomatik `404` bo‘ladi va hech bir endpointda "unutib qoldirish" xavfi kamayadi.

### 14.2. Amallar matritsasi

| Amal | User | Operator | Manager | Admin |
| --- | :---: | :---: | :---: | :---: |
| Ariza yuborish | ✅ | ❌ | ❌ | ❌ |
| O‘z arizasini tahrirlash (`new`) | ✅ | ❌ | ❌ | ❌ |
| `provide-info` | ✅ (egasi) | ❌ | ❌ | ❌ |
| Arizani ko‘rish | o‘ziniki | bo‘limi | bo‘limi | hammasi |
| `take` (o‘ziga olish) | ❌ | ✅ bo‘limi, biriktirilmagan | ✅ | ✅ |
| `assign` | ❌ | ✅ faqat o‘ziga biriktirilganni o‘tkazish | ✅ bo‘limi | ✅ |
| `change-status` | ❌ | ✅ faqat o‘ziga biriktirilgan | ✅ bo‘limi | ✅ |
| `change-priority` | ❌ | ✅ faqat o‘ziga biriktirilgan | ✅ bo‘limi | ✅ |
| Ochiq izoh | ✅ (egasi) | ✅ bo‘limi | ✅ bo‘limi | ✅ |
| Ichki izoh (yozish/o‘qish) | ❌ | ✅ | ✅ | ✅ |
| Fayl yuklash | ✅ (egasi, `new`/`need_info`) | ✅ | ✅ | ✅ |
| Tarixni ko‘rish | ✅ (ichki izohlarsiz) | ✅ | ✅ | ✅ |
| Bo‘lim/kategoriya CRUD | ❌ | ❌ | ❌ | ✅ |
| Xodimlarni ko‘rish | ❌ | ❌ | ✅ bo‘limi | ✅ |
| Xodim yaratish / rol berish | ❌ | ❌ | ❌ | ✅ |
| Dashboard | ❌ | `/dashboard/my/` | bo‘limi | hammasi |

### 14.3. Permission class'lar

`apps/applications/permissions.py` da kichik, qayta ishlatiladigan class'lar yozing:

```python
class IsApplicant(BasePermission): ...          # role == user
class IsStaff(BasePermission): ...              # operator | manager | admin
class IsManagerOrAdmin(BasePermission): ...
class IsAdmin(BasePermission): ...

class CanManageApplication(BasePermission):
    """
    Object-level:
      admin   → har doim
      manager → application.department == user.department
      operator→ application.assigned_to == user
    """
```

---

## 15. Fayl yuklash

### 15.1. Cheklovlar

| Parametr | Qiymat | Sozlama |
| --- | --- | --- |
| Maksimal hajm | 5 MB | `MAX_UPLOAD_SIZE_MB` |
| Ruxsat etilgan turlar | `pdf`, `jpg`, `jpeg`, `png`, `docx` | `ALLOWED_UPLOAD_EXTENSIONS` |
| Bitta arizaga | ko‘pi bilan 5 ta fayl | `MAX_ATTACHMENTS_PER_APPLICATION` |

### 15.2. Xavfsizlik talablari

- Faqat kengaytmani emas, **MIME turini** ham tekshiring (bonus: `python-magic` bilan fayl mazmuni bo‘yicha).
- Faylni **asl nomi bilan saqlamang** — `uuid4().hex + kengaytma`. Asl nom `original_name` maydonida saqlanadi.
- Fayllar `MEDIA_URL` orqali **ochiq tarqatilmaydi**. Yuklab olish faqat `GET /attachments/{id}/download/` orqali — u ruxsatni tekshiradi va `FileResponse(..., as_attachment=True, filename=original_name)` qaytaradi.
- Docker'da `media` — alohida **volume**, konteyner qayta yaratilganda fayllar yo‘qolmasligi kerak.

> **Bonus:** Production'da `X-Accel-Redirect` (Nginx) yoki S3 presigned URL bilan fayl uzatish.

---

## 16. Redis va Celery

### 16.1. Redis — kesh

| Nima keshlanadi | Kalit | Muddat | Qachon tozalanadi |
| --- | --- | --- | --- |
| Dashboard statistikasi | `stats:{department_id or 'all'}:{date_from}:{date_to}` | 5 daqiqa | Muddati tugaganda |
| Faol kategoriyalar ro‘yxati | `categories:active` | 1 soat | Kategoriya yaratilganda/o‘zgarganda (`post_save` signal yoki service) |

```python
from django.core.cache import cache

def get_stats(department_id, date_from, date_to):
    key = f"stats:{department_id or 'all'}:{date_from}:{date_to}"
    data = cache.get(key)
    if data is None:
        data = _calculate_stats(department_id, date_from, date_to)
        cache.set(key, data, timeout=300)
    return data
```

> Keshni **noto‘g‘ri ma’lumot ko‘rsatmaydigan** joyda ishlating. Ariza holatini yoki ruxsatlarni keshlamang.

### 16.2. Celery — fon vazifalari

| Task | Qachon chaqiriladi | Nima qiladi |
| --- | --- | --- |
| `notify_application_created` | Ariza yaratilganda | T1 — user'ga, T3 — bo‘lim operatorlariga |
| `notify_status_changed` | Status o‘zgarganda | T2 — user'ga |
| `notify_assigned` | Biriktirilganda | T4 — operatorga |
| `notify_info_provided` | User ma’lumot yuborganda | Biriktirilgan operatorga |
| `send_telegram_message` | Yuqoridagilar ichidan | Telegram'ga bitta xabar, retry bilan |

**Qoidalar:**

- Task'larga **ORM obyekt emas, ID** bering: `notify_status_changed.delay(application.id)`.
- Task'ni **tranzaksiya commit bo‘lgandan keyin** yuboring:
  ```python
  transaction.on_commit(lambda: notify_status_changed.delay(app.id))
  ```
- Tarmoq xatolarida qayta urinish:
  ```python
  @shared_task(bind=True, autoretry_for=(httpx.HTTPError,), retry_backoff=True, max_retries=5)
  def send_telegram_message(self, chat_id: int, text: str): ...
  ```
- Telegram ishlamay qolsa ham API javobi **kechikmasligi va buzilmasligi** kerak — aynan shuning uchun Celery ishlatiladi.

### 16.3. Celery Beat — davriy vazifalar

| Task | Jadval | Vazifasi |
| --- | --- | --- |
| `check_sla_overdue` | Har 10 daqiqada | SLA muddati o‘tgan arizalarni belgilash, managerga xabar (9-bo‘lim) |
| `send_daily_digest` *(bonus)* | Har kuni 09:00 | Managerga: kechagi yangi arizalar, ochiq arizalar, kechikkanlar |

```python
CELERY_BEAT_SCHEDULE = {
    "check-sla-overdue": {
        "task": "apps.applications.tasks.check_sla_overdue",
        "schedule": crontab(minute="*/10"),
    },
}
```

---

## 17. Telegram bot

### 17.1. Hisobni bog‘lash

Oldingi loyihalardagi kabi **deep link** orqali:

1. `POST /api/v1/telegram/link/` → `{ "link": "https://t.me/ArizaFlowBot?start=<token>" }`
2. User havolani ochadi → bot `/start <token>` oladi.
3. Bot → `POST /api/v1/telegram/confirm/` (`X-Bot-Secret` header bilan) `{ token, chat_id }`.
4. Backend `telegram_chat_id` ni saqlaydi, tokenni o‘chiradi.

### 17.2. Bot buyruqlari

| Buyruq | Tavsif |
| --- | --- |
| `/start` | Salomlashish yoki hisobni bog‘lash (token bilan) |
| `/help` | Buyruqlar ro‘yxati |
| `/my` | Oxirgi 5 ta arizam va ularning holati |
| `/status AF-2026-000123` | Bitta arizaning holati va oxirgi o‘zgarishlar |
| Faqat raqam yuborish: `AF-2026-000123` | `/status` bilan bir xil |

**`/status` javobi:**

```
📄 AF-2026-000123
📌 Stipendiya to‘lovi kelmadi
🗂 Buxgalteriya · To‘lov bo‘yicha muammo

Holat: 🟡 Qo‘shimcha ma’lumot kerak
💬 "Iltimos, bank kartangizning to‘liq rekvizitlari va talaba guvohnomasi nusxasini biriktiring."

🕓 Oxirgi o‘zgarish: 2-dekabr, 11:10
```

> **Xavfsizlik (BR-19):** Bot backend'ga `chat_id` ni yuboradi, backend esa arizani **faqat shu chat'ga bog‘langan foydalanuvchiga tegishli** bo‘lsa qaytaradi. Aks holda — "Ariza topilmadi". Aks holda har kim boshqalarning arizalarini raqam terib ko‘ra oladi.
> Botda **ichki izohlar ko‘rsatilmaydi** (BR-14).

### 17.3. Xabarnomalar

**T1 — Ariza qabul qilindi (user'ga):**

```
✅ Arizangiz qabul qilindi!

📄 Raqam: AF-2026-000123
📌 Stipendiya to‘lovi kelmadi
🗂 Buxgalteriya

Holatini /status AF-2026-000123 orqali kuzatishingiz mumkin.
```

**T2 — Holat o‘zgardi (user'ga):**

```
🔔 AF-2026-000123 arizangiz holati o‘zgardi

🔵 Ko‘rib chiqilmoqda  →  🔴 Rad etildi
💬 Sabab: Stipendiya 5-dekabrgacha to‘lanadi. Muddat hali o‘tmagan.
```

**T3 — Yangi ariza (bo‘lim operatorlariga):**

```
🆕 Yangi ariza — Buxgalteriya

📄 AF-2026-000123 · ⚠️ Muhim
📌 Stipendiya to‘lovi kelmadi
👤 Aziz Karimov
⏰ Muddat: bugun 18:30 gacha
```

**T7 — SLA buzildi (managerga):**

```
⏰ Muddati o‘tgan ariza!

📄 AF-2026-000123 · ⚠️ Muhim
👤 Mas’ul: Dilnoza Rahimova
⌛ Muddat: 2-dekabr, 18:30 (1 soat 20 daqiqa kechikdi)
```

### 17.4. Texnik talablar

- Bot — alohida jarayon (`bot` servisi), bazaga to‘g‘ridan-to‘g‘ri ulanmaydi, faqat backend API orqali ishlaydi.
- Xabarnomalarni **Celery worker** yuboradi (Bot API `sendMessage` orqali), botning o‘zi emas.
- Xabar matnlari alohida modulda (`apps/notifications/messages.py`) — test qilish oson.
- Tokenlar faqat `.env` da.

---

## 18. Tavsiya etilgan loyiha tuzilmasi

```
arizaflow/
├── config/
│   ├── settings/
│   │   ├── base.py
│   │   ├── dev.py
│   │   └── prod.py
│   ├── celery.py                  # Celery app
│   ├── urls.py
│   └── wsgi.py
├── apps/
│   ├── users/                     # User, auth, staff boshqaruvi
│   │   ├── models.py
│   │   ├── serializers.py
│   │   ├── views.py
│   │   ├── permissions.py
│   │   └── tests/
│   ├── organization/              # Department, Category
│   │   ├── models.py
│   │   ├── serializers.py
│   │   ├── views.py
│   │   └── tests/
│   ├── applications/              # Application, Comment, Attachment, History
│   │   ├── models.py
│   │   ├── choices.py             # Status, Priority, HistoryAction
│   │   ├── transitions.py         # ALLOWED_TRANSITIONS
│   │   ├── services.py            # create, take, assign, change_status, provide_info ...
│   │   ├── selectors.py           # rolga qarab queryset'lar
│   │   ├── serializers.py
│   │   ├── views.py
│   │   ├── permissions.py
│   │   ├── filters.py
│   │   ├── validators.py          # fayl validatsiyasi
│   │   ├── sla.py                 # SLA hisoblash
│   │   ├── tasks.py               # check_sla_overdue
│   │   └── tests/
│   ├── dashboard/                 # Statistika, kesh
│   │   ├── services.py
│   │   ├── views.py
│   │   └── tests/
│   └── notifications/             # Telegram
│       ├── telegram.py            # send_message
│       ├── messages.py            # matn shablonlari
│       ├── tasks.py               # notify_* task'lar
│       ├── views.py               # /telegram/*, /bot/*
│       └── tests/
├── bot/
│   ├── main.py
│   ├── handlers.py
│   ├── api_client.py
│   └── Dockerfile
├── docker/
│   └── entrypoint.sh              # migrate + collectstatic + gunicorn
├── Dockerfile
├── docker-compose.yml
├── docker-compose.prod.yml
├── manage.py
├── requirements.txt
├── pytest.ini
├── .env.example
├── .dockerignore
├── .gitignore
└── README.md
```

### Kod qayerda yozilishi kerak?

| Qatlam | Vazifasi |
| --- | --- |
| `models.py` | Jadvallar, constraint'lar, oddiy property'lar |
| `serializers.py` | Kirish validatsiyasi va javob shakli |
| `selectors.py` | "Kim nimani ko‘radi" — o‘qish so‘rovlari |
| `services.py` | Barcha **yozish** amallari: status, biriktirish, tarix, xabarnomalarni rejalashtirish |
| `views.py` | Faqat: ruxsat → serializer → service → javob |
| `tasks.py` | Celery task'lar — ichida faqat service yoki notification funksiyalarini chaqiradi |

> **Oltin qoida:** `ApplicationHistory` yozuvi **faqat `services.py` ichida** yaratiladi. Agar view'da `Application.objects.filter(...).update(status=...)` ko‘rsangiz — bu xato, chunki tarix yozilmay qoladi.

---

## 19. Muhit o‘zgaruvchilari (.env)

```env
# Django
DJANGO_SETTINGS_MODULE=config.settings.dev
DEBUG=True
SECRET_KEY=change-me
ALLOWED_HOSTS=localhost,127.0.0.1
TIME_ZONE=Asia/Tashkent

# PostgreSQL
POSTGRES_DB=arizaflow
POSTGRES_USER=arizaflow
POSTGRES_PASSWORD=arizaflow
POSTGRES_HOST=db
POSTGRES_PORT=5432

# Redis / Celery
REDIS_URL=redis://redis:6379/0
CELERY_BROKER_URL=redis://redis:6379/1
CELERY_RESULT_BACKEND=redis://redis:6379/2

# JWT
ACCESS_TOKEN_LIFETIME_MINUTES=60
REFRESH_TOKEN_LIFETIME_DAYS=7

# CORS
CORS_ALLOWED_ORIGINS=http://localhost:3000,http://localhost:5173

# Telegram
TELEGRAM_BOT_TOKEN=123456:ABC-DEF...
TELEGRAM_BOT_USERNAME=ArizaFlowBot
BOT_API_SECRET=random-long-secret-string
BACKEND_API_URL=http://web:8000/api/v1

# SLA (soatlarda)
SLA_HOURS_NORMAL=24
SLA_HOURS_IMPORTANT=8
SLA_HOURS_URGENT=2

# Fayllar
MAX_UPLOAD_SIZE_MB=5
MAX_ATTACHMENTS_PER_APPLICATION=5
ALLOWED_UPLOAD_EXTENSIONS=pdf,jpg,jpeg,png,docx
```

> Docker ichida servislar bir-biriga **servis nomi** orqali murojaat qiladi (`db`, `redis`, `web`), `localhost` orqali emas.

---

## 20. Docker va ishga tushirish

### 20.1. `docker-compose.yml` (namuna)

```yaml
services:
  db:
    image: postgres:16
    env_file: .env
    volumes: [postgres_data:/var/lib/postgresql/data]
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U $${POSTGRES_USER}"]
      interval: 5s
      retries: 10

  redis:
    image: redis:7-alpine

  web:
    build: .
    env_file: .env
    command: python manage.py runserver 0.0.0.0:8000
    ports: ["8000:8000"]
    volumes: [.:/app, media_data:/app/media]
    depends_on:
      db: { condition: service_healthy }
      redis: { condition: service_started }

  worker:
    build: .
    env_file: .env
    command: celery -A config worker -l info
    volumes: [.:/app, media_data:/app/media]
    depends_on: [db, redis]

  beat:
    build: .
    env_file: .env
    command: celery -A config beat -l info
    depends_on: [db, redis]

  bot:
    build: .
    env_file: .env
    command: python -m bot.main
    depends_on: [web]

volumes:
  postgres_data:
  media_data:
```

### 20.2. Ishga tushirish

```bash
# 1. Klonlash
git clone https://github.com/<username>/arizaflow.git
cd arizaflow

# 2. .env
cp .env.example .env               # qiymatlarni to‘ldiring

# 3. Barcha servislarni ko‘tarish
docker compose up -d --build

# 4. Migratsiyalar va admin
docker compose exec web python manage.py migrate
docker compose exec web python manage.py createsuperuser

# 5. Namunaviy ma’lumotlar (majburiy!)
docker compose exec web python manage.py seed_data

# 6. Loglar
docker compose logs -f web worker beat bot

# 7. Testlar
docker compose exec web pytest
```

Shundan keyin:

- Swagger: http://localhost:8000/api/docs/
- Admin: http://localhost:8000/admin/
- Health: http://localhost:8000/health/

### 20.3. `seed_data` command (majburiy)

Himoya va tekshiruv uchun bir buyruq bilan quyidagilarni yaratadi:

- 4 ta bo‘lim, 8–10 ta kategoriya (turli `default_priority` bilan).
- 1 admin, har bo‘limga 1 manager va 2 operator, 10 ta user.
- Barcha statuslardagi 40–50 ta ariza, izohlar va tarix bilan; bir nechtasi — muddati o‘tgan.
- Har bir rol uchun test login/parol konsolga chiqariladi.

---

## 21. Testlash

```bash
docker compose exec web pytest -v
```

### Test muhiti

- `pytest-django` + `factory-boy` (`UserFactory`, `ApplicationFactory`, ...).
- Celery testlarda: `CELERY_TASK_ALWAYS_EAGER = True` yoki `.delay` ni `mock` qiling.
- Telegram'ga haqiqiy so‘rov **yuborilmaydi** — `send_message` mock qilinadi.
- Fayl testlari uchun `SimpleUploadedFile` va vaqtinchalik `MEDIA_ROOT` (`tmp_path`).
- Vaqtga bog‘liq testlar (SLA) uchun `freezegun` yoki `time_machine`.

### Majburiy test holatlari (minimum)

**Auth va rollar:**

- [ ] Ro‘yxatdan o‘tishda `role="admin"` yuborilsa ham `user` bo‘ladi.
- [ ] Faqat admin rol bera oladi; manager bera olmaydi.
- [ ] Operator yaratishda `department` majburiy.
- [ ] Bloklangan xodim login qila olmaydi.

**Ko‘rish qamrovi (BR-1, BR-2):**

- [ ] User faqat o‘z arizalarini ko‘radi; begona ariza → `404`.
- [ ] Operator boshqa bo‘lim arizasini ko‘ra olmaydi → `404`.
- [ ] Manager faqat o‘z bo‘limi arizalarini ko‘radi.
- [ ] Admin hammasini ko‘radi.

**Ariza yaratish:**

- [ ] Ariza yaratilganda noyob `number` beriladi (`AF-YYYY-NNNNNN`).
- [ ] `department` va `priority` kategoriyadan olinadi, user yuborgani e’tiborga olinmaydi.
- [ ] Nofaol kategoriyaga ariza yuborib bo‘lmaydi.
- [ ] `sla_deadline` priority'ga mos hisoblanadi.
- [ ] `created` tarix yozuvi paydo bo‘ladi.

**Biriktirish:**

- [ ] Operator biriktirilmagan arizani oladi.
- [ ] Allaqachon olingan arizani ikkinchi operator ola olmaydi → `409`.
- [ ] Boshqa bo‘lim operatoriga biriktirib bo‘lmaydi.
- [ ] Har bir biriktirish tarixga yoziladi.

**Status o‘tishlari (BR-4, BR-5, BR-7):**

- [ ] Har bir **ruxsat etilgan** o‘tish ishlaydi (parametrlangan test).
- [ ] Har bir **ruxsat etilmagan** o‘tish → `409` (parametrlangan test, masalan `new → approved`, `completed → in_review`).
- [ ] Biriktirilmagan arizani `in_review` ga o‘tkazib bo‘lmaydi.
- [ ] Operator o‘ziga biriktirilmagan arizaning statusini o‘zgartira olmaydi.
- [ ] `rejected` — `reason` siz bo‘lmaydi.
- [ ] `need_info` — `comment` siz bo‘lmaydi.
- [ ] Har bir o‘zgarish `ApplicationHistory` ga to‘g‘ri `from_status` / `to_status` bilan yoziladi.

**User cheklovlari (BR-6):**

- [ ] `new` holatida user arizani tahrirlaydi.
- [ ] `in_review` holatida tahrirlab bo‘lmaydi → `409`.
- [ ] `provide-info` faqat `need_info` holatida ishlaydi va arizani `in_review` ga qaytaradi.
- [ ] User `change-status` chaqira olmaydi → `403`.

**Izoh va fayllar:**

- [ ] User ichki izohlarni ko‘rmaydi (ro‘yxatda ham, tarixda ham).
- [ ] User ichki izoh yoza olmaydi.
- [ ] 5 MB dan katta fayl rad etiladi.
- [ ] Ruxsat etilmagan turdagi fayl rad etiladi.
- [ ] 6-fayl rad etiladi.
- [ ] Begona arizaning faylini yuklab olib bo‘lmaydi → `404`.

**SLA va Celery:**

- [ ] `check_sla_overdue` muddati o‘tgan arizalarni belgilaydi, qolganlarini — yo‘q.
- [ ] Yakuniy holatdagi arizalar overdue deb belgilanmaydi.
- [ ] SLA ogohlantirishi bir ariza uchun faqat bir marta yuboriladi.
- [ ] `priority` o‘zgarganda `sla_deadline` qayta hisoblanadi.
- [ ] Status o‘zgarganda `notify_status_changed` task chaqiriladi (mock bilan).

**Bot:**

- [ ] Noto‘g‘ri `X-Bot-Secret` → rad etiladi.
- [ ] Bot boshqa foydalanuvchining arizasini qaytarmaydi.

> **Maqsad:** `services.py` va `permissions.py` uchun **80%+ coverage** (`pytest --cov=apps`).

---

## 22. Deployment

Loyiha **Docker** orqali deploy qilinadi.

| Variant | Izoh |
| --- | --- |
| **VPS** (Hetzner, DigitalOcean, mahalliy) | Tavsiya etiladi: `docker compose -f docker-compose.prod.yml up -d` + Nginx + HTTPS (Let's Encrypt) |
| **Render / Railway** | Har bir servis (web, worker, beat, bot) alohida servis sifatida; Postgres va Redis — managed |

**Production farqlari (`docker-compose.prod.yml`):**

- `runserver` emas — `gunicorn config.wsgi:application -w 3 -b 0.0.0.0:8000`.
- Kod volume sifatida ulanmaydi (faqat image ichida).
- `DEBUG=False`, `DJANGO_SETTINGS_MODULE=config.settings.prod`.
- Nginx: statik fayllar, `client_max_body_size 6M`, HTTPS.
- `restart: unless-stopped` barcha servislarda.
- `media` va `postgres_data` — doimiy volume'lar.

**Deployment checklist:**

- [ ] `DEBUG=False`, maxfiy qiymatlar faqat `.env` da.
- [ ] `ALLOWED_HOSTS`, `CSRF_TRUSTED_ORIGINS`, `CORS_ALLOWED_ORIGINS` sozlangan.
- [ ] Migratsiyalar avtomatik (`entrypoint.sh`) yoki deploy skriptida.
- [ ] `collectstatic` — Admin va Swagger to‘g‘ri ko‘rinadi.
- [ ] Worker, beat va bot ishlayapti (`docker compose ps`).
- [ ] `/health/` — `db: ok`, `redis: ok`.
- [ ] Fayl yuklash production'da ishlaydi.
- [ ] HTTPS.

---

## 23. Kunlik ish rejasi

Har kun oxirida natijani GitHub'ga `push` qiling.

| Kun | Vazifa | Kun oxiridagi natija |
| --- | --- | --- |
| **1** | Repo, Django loyiha, settings (base/dev/prod), **custom User**, Dockerfile, `docker-compose` (web + db) | `docker compose up` bilan loyiha ochiladi |
| **2** | Auth: register, JWT, `me`; Swagger; rollar | Swagger'da login ishlaydi |
| **3** | `Department`, `Category` modellari va admin CRUD | Admin bo‘lim va kategoriya boshqaradi |
| **4** | Xodimlarni boshqarish: operator/manager yaratish, rol berish, permission class'lar | 4 ta rol ishlaydi |
| **5** | `Application` modeli, noyob raqam, yaratish, SLA deadline hisoblash | User ariza yuboradi |
| **6** | Ro‘yxat va batafsil: rolga qarab queryset, filterlar, qidiruv, pagination | Har bir rol faqat o‘z qamrovini ko‘radi |
| **7** | `ApplicationHistory`, `services.py` skeleti, `take` va `assign` (concurrency bilan) | Biriktirish tarixga yoziladi |
| **8** | Status o‘tishlari, `change-status`, `provide-info`, `change-priority` | To‘liq hayot sikli ishlaydi |
| **9** | Status va permission testlari (parametrlangan) | Asosiy biznes qoidalar test bilan qoplangan |
| **10** | `ApplicationComment` — ochiq va ichki izohlar | Muloqot ishlaydi, ichki izohlar yashirin |
| **11** | `ApplicationAttachment` — yuklash, validatsiya, himoyalangan yuklab olish | Fayllar xavfsiz ishlaydi |
| **12** | `seed_data` command, refactoring, Swagger tavsiflari | Bitta buyruq bilan demo ma’lumotlar |
| **13** | Redis + Celery: docker-compose'ga `redis`, `worker`; birinchi task | Task worker'da bajariladi |
| **14** | Telegram bot: bog‘lash, T1–T4 xabarnomalar Celery orqali | Xabarlar keladi |
| **15** | Bot buyruqlari: `/my`, `/status` | Bot orqali holat tekshiriladi |
| **16** | Celery Beat, `check_sla_overdue`, T7 | Muddati o‘tganlar belgilanadi |
| **17** | Dashboard: stats, overdue, workload, `my`; Redis kesh | Statistika ishlaydi |
| **18** | Qolgan testlar, coverage | Testlar o‘tadi |
| **19** | `docker-compose.prod.yml`, gunicorn, Nginx | Production konfiguratsiya tayyor |
| **20** | Deployment | Loyiha internetda ishlaydi |
| **21–25** | Zaxira: xatolarni tuzatish, README, ER diagramma, himoyaga tayyorgarlik | Topshirishga tayyor |

> **Eng muhim kunlar — 6, 7, 8.** Ruxsatlar va status logikasi to‘g‘ri bo‘lmasa, qolgan hamma narsa (bot, dashboard, SLA) noto‘g‘ri ma’lumot bilan ishlaydi.

---

## 24. MVP'dan keyingi qo‘shimcha topshiriqlar

MVP to‘liq tayyor bo‘lgandan keyin mentor sizga quyidagilardan **3–5 tasini** alohida topshiradi. Ularni oldindan qilmang.

| # | Qo‘shimcha talab | Nimani o‘rgatadi |
| --- | --- | --- |
| E1 | `need_info` holatida SLA **to‘xtab turadi** (pauza), user javob bergach davom etadi | Murakkab vaqt hisoblash |
| E2 | `need_info` da 7 kun javob bo‘lmasa ariza **avtomatik rad etiladi** | Celery Beat, tizim nomidan tarix |
| E3 | User `new` holatidagi arizasini **qaytarib olishi** — yangi `withdrawn` statusi | Status mashinasini kengaytirish, migratsiya |
| E4 | Yangi arizalarni operatorlarga **avtomatik taqsimlash** (eng kam yuklamaga) | Algoritm, concurrency |
| E5 | Kategoriya uchun **alohida SLA** (bo‘lim default'ini override qiladi) | Konfiguratsiyani modelga ko‘chirish |
| E6 | Yakunlangan arizaga user **baho (1–5)** qo‘yishi va operatorlar reytingi | Yangi model, aggregation |
| E7 | Arizalarni **Excel/CSV** ga eksport qilish (filterlar bilan) | Fayl generatsiyasi, Celery'da og‘ir vazifa |
| E8 | Kategoriyaga **qo‘shimcha maydonlar** (masalan, "Ta’til" uchun `date_from`, `date_to`) | `JSONField` + dinamik validatsiya |
| E9 | Botda **inline tugmalar**: operator botdan turib arizani "Qabul qilish" | Bot ↔ API integratsiyasi, callback'lar |
| E10 | **Rate limiting**: user kuniga 10 tadan ortiq ariza yubora olmaydi | DRF throttling, Redis |
| E11 | GitHub Actions: lint + testlar + Docker build | CI |

---

## 25. Git bilan ishlash qoidalari

- `main` — har doim ishlaydigan holatda.
- Har bir katta funksiya uchun branch: `feature/auth`, `feature/applications`, `feature/status-flow`, `feature/attachments`, `feature/celery`, `feature/bot`, `feature/sla`, `feature/dashboard`.
- Branch'ni `main` ga **Pull Request** orqali birlashtiring va PR tavsifida nima qilinganini yozing (o‘zingiz uchun ham bo‘lsa — bu odat).
- Kichik, ma’noli commit'lar:

```
feat(applications): status o‘tishlari uchun change_status servisi
feat(sla): check_sla_overdue Celery Beat vazifasi
fix(permissions): operator boshqa bo‘lim arizasini ko‘ra olishi tuzatildi
test(applications): ruxsat etilmagan status o‘tishlari uchun parametrlangan testlar
chore(docker): worker va beat servislari qo‘shildi
docs: README ga Docker bo‘yicha ko‘rsatma
```

- **Hech qachon** commit qilinmaydi: `.env`, `media/`, `.venv/`, `__pycache__/`, `*.pyc`, `.pytest_cache/`, `celerybeat-schedule`, IDE sozlamalari.
- Oxirgi kuni bitta katta commit — **qabul qilinmaydi**.

---

## 26. AI Agentlardan foydalanish qoidalari

AI Agentlar (Claude Code, Cursor, Codex va boshqalar) **taqiqlanmaydi**. Real ish muhitida ular bilan ishlay olish — muhim ko‘nikma.

### Sizning asosiy mas’uliyatingiz (backend)

- Database modellarini loyihalash.
- API endpointlarni yaratish.
- Business logic yozish.
- Validation va permissions.
- Xatolarni tuzatish.
- Test qilish.

### AI — texnik yordamchi

- Kodni tushuntirish.
- Xatolarni topish.
- Kodni review qilish.
- Muqobil yechim taklif qilish.
- Test case yozishda yordam berish.

### Qoidalar

1. **AI yozgan kod ham sizning javobgarligingizda.** Har bir qatorni tushunishingiz, ishga tushirishingiz va himoya qilishingiz kerak.
2. Tushunmagan kodni commit qilmang.
3. Vazifani kichik qismlarga bo‘ling. Yaxshi prompt: *"`change_status` servisini yoz. Talablar: ALLOWED_TRANSITIONS, select_for_update, ApplicationHistory yozuvi, on_commit bilan Celery task. Mana modellar: ..."*
4. **Ruxsatlar va status logikasini AI'ga ko‘r-ko‘rona ishonmang.** AI ko‘pincha "faqat o‘ziniki" tekshiruvini bitta endpointda qo‘shib, boshqasida unutadi. Har bir endpointni testlar bilan tekshiring.
5. AI'dan **kodingizni review qilishni** so‘rang: *"Bu view'da user boshqa odamning arizasini ko‘ra oladigan holat bormi?"*
6. AI'dan **test case'lar ro‘yxatini** so‘rang — keyin ularni o‘zingiz tekshirib, yozing.
7. Himoyada mentor istalgan fayl va qatorni so‘rashi mumkin. "Buni AI yozgan" — javob emas.

---

## 27. Baholash mezonlari

| Mezon | Ball | Nimaga qaraladi |
| --- | :---: | --- |
| **Funksionallik** | 25 | 4 ta rolning barcha funksiyalari, status hayot sikli, fayllar, izohlar, SLA |
| **Backend va API** | 25 | Ruxsatlar (queryset + object-level), service layer, validation, status kodlar, Swagger |
| **Database design** | 15 | 7 ta model, to‘g‘ri bog‘lanishlar, `PROTECT`, indekslar, constraint'lar, o‘zgarmas tarix |
| **Frontend'ga tayyorlik va integratsiya** | 10 | Yagona javob/xato formati, pagination, CORS, Docker'da bir buyruq bilan ishga tushish |
| **Telegram Bot + Celery** | 10 | Xabarnomalar Celery orqali, retry, `/my`, `/status` (xavfsiz), SLA ogohlantirish |
| **Testing** | 5 | Majburiy testlar, parametrlangan status testlari, coverage |
| **Project defense** | 10 | Arxitekturani tushuntirish, yangi talabni mustaqil kiritish |
| **Jami** | **100** | |

**Qo‘shimcha ballar (+10 gacha):** HTTPS bilan VPS'ga deploy, GitHub Actions, 80%+ coverage, Flower, E-ro‘yxatdan qo‘shimcha topshiriqlar, toza PR tarixi.

**Ball kamaytiriladigan holatlar:**

- `.env`, bot tokeni yoki `SECRET_KEY` GitHub'ga yuklangan.
- `docker compose up` bilan loyiha ishga tushmaydi.
- User boshqa foydalanuvchining arizasini (API yoki bot orqali) ko‘ra oladi.
- Operator boshqa bo‘lim arizasini boshqara oladi.
- User ichki izohlarni ko‘ra oladi.
- Status o‘zgarishi tarixga yozilmaydi yoki tarix o‘zgartirilishi mumkin.
- Fayllar ochiq `/media/` URL orqali ruxsatsiz yuklab olinadi.
- Telegram ishlamay qolsa API so‘rovi xato beradi.

---

## 28. Loyiha himoyasi

Himoya taxminan **40–50 daqiqa** davom etadi.

1. **Arxitektura (5 daq.)** — `docker compose ps` orqali servislarni ko‘rsatib, har biri nima qilishini tushuntirasiz. Ma’lumot oqimi: so‘rov → service → DB → `on_commit` → Redis → worker → Telegram.
2. **Demo (10 daq.)** — `seed_data` dan keyin to‘rt xil rol bilan:
   user ariza yuboradi (fayl bilan) → operatorga Telegram xabar → operator oladi → `need_info` → user botdan holatni ko‘radi → ma’lumot yuboradi → operator rad etadi (sabab bilan) → tarix → manager dashboard'da muddati o‘tgan arizalarni ko‘radi → admin yangi kategoriya qo‘shadi.
3. **Kod bo‘yicha savollar (10–15 daq.)** — masalan:
   - Operator boshqa bo‘lim arizasini ko‘ra olmasligini kodda nima ta’minlaydi?
   - Ikki operator bir vaqtda "take" bossa nima bo‘ladi?
   - Nega task'ga ID beriladi, obyekt emas? `on_commit` bo‘lmasa qanday xato chiqishi mumkin?
   - Celery worker o‘chib qolsa, xabarlar nima bo‘ladi?
   - Redis'da nimani keshladingiz va nimani keshlash xavfli?
   - `ApplicationHistory` ni kim va qayerda yaratadi? Uni o‘zgartirib bo‘lmasligini qanday ta’minladingiz?
   - Fayl yuklab olishda ruxsat qanday tekshiriladi?
   - Bot boshqa odamning arizasini ko‘rsatmasligini qanday ta’minladingiz?
   - SLA muddati qayerda va qachon hisoblanadi? Priority o‘zgarsa nima bo‘ladi?
   - `PROTECT` va `CASCADE` ni qayerda va nega tanladingiz?
4. **Yangi talab (20 daq.)** — loyihada bo‘lmagan **bitta yangi talab** beriladi va siz uni mustaqil (AI Agent yordamida ham mumkin) kiritasiz. Misollar:
   - Ariza yuborish uchun user'ning **telefon raqami majburiy** bo‘lsin.
   - **Shoshilinch** (`urgent`) arizani faqat manager **tasdiqlay** olsin, operator emas.
   - Rad etilgan arizani user **bir marta qayta ochishi** (`rejected → in_review`) mumkin bo‘lsin — sabab bilan.
   - Operator kuniga **20 tadan ortiq** faol arizani o‘ziga ola olmasin.
   - Ariza yopilganda (`completed`) user'ga botda **"Baho bering"** xabari yuborilsin.

---

## 29. Topshirish tartibi va yakuniy checklist

### Topshiriladigan narsalar

1. **GitHub repozitoriy** havolasi.
2. **Deploy qilingan** API, Swagger va `/health/` havolalari.
3. **Telegram bot** username'i.
4. Har bir rol uchun test hisoblar — alohida, xavfsiz kanal orqali (README'da emas).
5. **ER diagramma** va **status diagrammasi** (README ichida).
6. *(Bonus)* Postman collection va 5–7 daqiqalik demo video.

### Sizning README'ingizda bo‘lishi kerak

Loyihani tugatgach, bu topshiriq README'sini **o‘z loyihangiz README'si** bilan almashtiring:

- Loyiha tavsifi va arxitektura diagrammasi.
- Texnologiyalar.
- `docker compose` bilan ishga tushirish (qadam-baqadam).
- `.env` o‘zgaruvchilari tavsifi.
- Rollar va ruxsatlar jadvali.
- Status diagrammasi va ER diagramma.
- Celery task'lar va Beat jadvali ro‘yxati.
- Deploy havolasi, bot username'i.
- Testlarni ishga tushirish va coverage natijasi.
- Qabul qilgan muhim texnik qarorlaringiz va ularning sababi.

### Yakuniy checklist

**Rollar va ruxsatlar:**

- [ ] 4 ta rol, rolni faqat admin beradi.
- [ ] Queryset qamrovi har bir rol uchun to‘g‘ri.
- [ ] Object-level ruxsatlar (`CanManageApplication`).
- [ ] Ichki izohlar user'ga hech qayerda ko‘rinmaydi.

**Arizalar:**

- [ ] Noyob `number`.
- [ ] 6 ta status, `ALLOWED_TRANSITIONS`, barcha o‘tishlar service orqali.
- [ ] Har bir o‘zgarish `ApplicationHistory` da; tarix o‘zgarmas.
- [ ] Rad etish sababi majburiy.
- [ ] `take` concurrency'dan himoyalangan.

**Fayllar:**

- [ ] Hajm, tur va son cheklovlari.
- [ ] UUID nomlar, himoyalangan yuklab olish.

**Redis / Celery / SLA:**

- [ ] Xabarnomalar Celery orqali, `on_commit` bilan, retry bilan.
- [ ] Celery Beat — `check_sla_overdue`.
- [ ] Dashboard: stats (keshlangan), overdue, workload.

**Telegram:**

- [ ] Bog‘lash, T1–T4, T7.
- [ ] `/my`, `/status` — faqat o‘z arizalari.

**Infratuzilma va sifat:**

- [ ] `docker compose up` bilan 6 ta servis ishlaydi.
- [ ] `seed_data` command.
- [ ] Majburiy testlar o‘tadi.
- [ ] Swagger to‘liq: tag'lar, tavsiflar, misollar.
- [ ] `.env.example` bor, `.env` repoda yo‘q.
- [ ] Deploy qilingan.
- [ ] README to‘liq.

---

## 30. Ko‘p uchraydigan xatolar va maslahatlar

**1. Ruxsatni faqat `has_permission` da tekshirish.**
"Operator — `change-status` ga ruxsat bor" deyish yetarli emas. **Qaysi** arizaga? Object-level tekshiruv (`has_object_permission` yoki queryset filtri) bo‘lmasa, operator ID'ni o‘zgartirib boshqa bo‘lim arizasini boshqaradi.

**2. Statusni `serializer.save()` orqali o‘zgartirish.**
Agar `status` maydoni oddiy `PATCH` da yoziladigan bo‘lsa — barcha qoidalar chetlab o‘tiladi. `status` hamma serializer'larda `read_only`, o‘zgarish faqat `change-status` → `services.change_status()` orqali.

**3. Tarixni unutish.**
Har bir yozish amali service'da bo‘lsa, tarix ham bir joyda yoziladi. `queryset.update()` va admin panel orqali o‘zgartirishlar tarixni chetlab o‘tadi — Django Admin'da `status` ni `readonly_fields` ga qo‘shing.

**4. "Take" uchun race condition.**

```python
updated = Application.objects.filter(
    pk=app.pk, assigned_to__isnull=True, status=Status.NEW
).update(assigned_to=operator)
if updated == 0:
    raise BusinessError("already_assigned", "Ariza allaqachon boshqa xodimga biriktirilgan.", 409)
```

Shartli `update()` — atomik. Yoki `select_for_update()` bilan.

**5. Celery task'ga obyekt berish va `on_commit` siz chaqirish.**
Task tranzaksiya commit bo‘lishidan oldin ishga tushsa, bazada hali ariza yo‘q bo‘ladi → `DoesNotExist`. Har doim: `transaction.on_commit(lambda: task.delay(obj.id))`.

**6. N+1 so‘rovlar.**
Ro‘yxatda `select_related("category", "department", "applicant", "assigned_to")`, sanoqlar uchun `annotate(Count(...))`. Dashboard'da Python'da sanamang — `values("status").annotate(count=Count("id"))`.

**7. Fayllarni ochiq tarqatish.**
`MEDIA_URL` orqali fayl ochiq bo‘lsa, URL'ni bilgan har kim boshqalarning pasport nusxasini yuklab oladi. Faqat himoyalangan endpoint orqali.

**8. Botda ma’lumot sizishi.**
`/status AF-2026-000124` — bitta raqamni o‘zgartirib, boshqalarning arizasini ko‘rish. Bot har doim `chat_id` egasini tekshirsin.

**9. Docker'da `localhost`.**
Konteyner ichida `localhost` — konteynerning o‘zi. Bazaga `db`, Redis'ga `redis` orqali ulaning.

**10. Hamma narsani oxiriga qoldirish.**
Docker'ni 1-kundan, testlarni status logikasi bilan bir vaqtda yozing. Oxirgi 3 kunda Celery + Docker + deploy + testlarni boshlash — eng ko‘p uchraydigan muvaffaqiyatsizlik sababi.

**11. Mentor bilan bog‘lanmaslik.**
Bir muammo ustida 2 soatdan ortiq qolsangiz — savol bering: nima qilmoqchi edingiz, nima qildingiz, qanday xato chiqdi (to‘liq matn va log), nimalarni sinab ko‘rdingiz.

---

## 31. Foydali manbalar

- [Django hujjatlari](https://docs.djangoproject.com/)
- [Django — Custom User model](https://docs.djangoproject.com/en/stable/topics/auth/customizing/#substituting-a-custom-user-model)
- [Django — Database transactions (`on_commit`)](https://docs.djangoproject.com/en/stable/topics/db/transactions/)
- [Django — File uploads](https://docs.djangoproject.com/en/stable/topics/http/file-uploads/)
- [Django — Cache framework](https://docs.djangoproject.com/en/stable/topics/cache/)
- [Django REST Framework — Permissions](https://www.django-rest-framework.org/api-guide/permissions/)
- [Django REST Framework — Throttling](https://www.django-rest-framework.org/api-guide/throttling/)
- [drf-spectacular](https://drf-spectacular.readthedocs.io/)
- [django-filter](https://django-filter.readthedocs.io/)
- [Celery — First steps with Django](https://docs.celeryq.dev/en/stable/django/first-steps-with-django.html)
- [Celery — Periodic tasks (Beat)](https://docs.celeryq.dev/en/stable/userguide/periodic-tasks.html)
- [Celery — Task retry](https://docs.celeryq.dev/en/stable/userguide/tasks.html#retrying)
- [django-redis](https://github.com/jazzband/django-redis)
- [Docker Compose](https://docs.docker.com/compose/)
- [aiogram 3](https://docs.aiogram.dev/)
- [Telegram Bot API](https://core.telegram.org/bots/api)
- [OWASP — Broken Access Control](https://owasp.org/Top10/A01_2021-Broken_Access_Control/)

---

**Omad! 🚀** Bu — sizning yakuniy loyihangiz va portfoliongizdagi eng kuchli ish. Real kompaniyalarda backend developerning kundalik ishi aynan shu: **kim nimani ko‘ra oladi**, **holat qanday o‘zgaradi**, **iz qoladimi**, **fon jarayonlari ishonchlimi**. Shu to‘rt savolga kodingiz bilan ishonchli javob bera olsangiz — siz ishga tayyorsiz.
