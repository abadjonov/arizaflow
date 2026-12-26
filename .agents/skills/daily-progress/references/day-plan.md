# Kunlik ish rejasi (README §23)

| Kun | Vazifa | Tekshiriladigan natija |
| --- | --- | --- |
| 1 | Repo, Django, settings base/dev/prod, custom User, Dockerfile, compose (web+db) | `docker compose up` bilan loyiha ochiladi |
| 2 | Auth: register, JWT, me; Swagger; rollar | Swagger'da login ishlaydi |
| 3 | Department, Category modellari va admin CRUD | Admin bo'lim/kategoriya boshqaradi |
| 4 | Xodimlar: operator/manager yaratish, rol berish, permission class'lar | 4 ta rol ishlaydi |
| 5 | Application modeli, noyob raqam, yaratish, SLA deadline | User ariza yuboradi |
| 6 | Ro'yxat/batafsil: rolga qarab queryset, filter, qidiruv, pagination | Har rol faqat o'z qamrovini ko'radi |
| 7 | ApplicationHistory, services skeleti, take va assign (concurrency) | Biriktirish tarixga yoziladi |
| 8 | Status o'tishlari, change-status, provide-info, change-priority | To'liq hayot sikli ishlaydi |
| 9 | Status va permission testlari (parametrlangan) | Asosiy qoidalar test bilan qoplangan |
| 10 | ApplicationComment — ochiq va ichki | Ichki izohlar yashirin |
| 11 | ApplicationAttachment — yuklash, validatsiya, himoyalangan download | Fayllar xavfsiz |
| 12 | seed_data, refactoring, Swagger tavsiflari | Bir buyruq bilan demo ma'lumot |
| 13 | Redis + Celery: redis, worker; birinchi task | Task worker'da bajariladi |
| 14 | Telegram: bog'lash, T1–T4 Celery orqali | Xabarlar keladi |
| 15 | Bot: /my, /status | Bot orqali holat tekshiriladi |
| 16 | Celery Beat, check_sla_overdue, T7 | Muddati o'tganlar belgilanadi |
| 17 | Dashboard: stats, overdue, workload, my; Redis kesh | Statistika ishlaydi |
| 18 | Qolgan testlar, coverage | Testlar o'tadi |
| 19 | docker-compose.prod.yml, gunicorn, Nginx | Prod konfiguratsiya tayyor |
| 20 | Deployment | Loyiha internetda ishlaydi |
| 21–25 | Zaxira: xatolar, README, ER diagramma, himoyaga tayyorgarlik | Topshirishga tayyor |

**Eng muhim kunlar — 6, 7, 8.**
