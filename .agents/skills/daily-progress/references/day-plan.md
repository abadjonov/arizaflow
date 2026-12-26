# 7 kunlik ish rejasi (qisqa xarita — batafsil: `PLAN.md`)

> README §23 dagi 20–25 kunlik reja 7 kunga zichlashtirilgan. To'liq checkbox ro'yxati repo ildizidagi `PLAN.md` da.

| Kun | README §23 ekvivalenti | Asosiy vazifalar | Tekshiriladigan natija |
| :---: | :---: | --- | --- |
| **0** | Tayyorgarlik | Repo, Antigravity `.agents/`, Docker Server | ✅ Bajarilgan |
| **1** | 1–2-kunlar | Django skelet, settings split, Custom User, Docker (`web`+`db`), `BusinessError`, JWT auth, Swagger | `docker compose up`, Swagger'da login va auth testlari |
| **2** | 3–4-kunlar | `Department`, `Category`, `User.department` constraint, Permission class'lar, `/staff/`, `/users/{id}/role/` | 4 ta rol va CRUD/staff testlari |
| **3** | 5–7-kunlar | `Application` (noyob `number`, SLA), `ApplicationHistory` (o'zgarmas), `selectors.py`, filterlar, `take`/`assign` | Rolga qarab qamrov (404), concurrency, tarix |
| **4** | 8–12-kunlar | `ALLOWED_TRANSITIONS`, `change_status`, `provide_info`, `change_priority`, `Comment` (BR-14), `Attachment` (BR-15/18), `seed_data` | To'liq hayot sikli, himoyalangan fayllar, parametrlangan testlar |
| **5** | 13, 16–17-kunlar | `redis`, `worker`, `beat`, Redis kesh, `check_sla_overdue` (T7), Dashboard (`stats`, `overdue`, `workload`, `my`) | 5 ta servis, SLA avtomatik belgilash, keshlangan statistika |
| **6** | 14–15-kunlar | Telegram T1–T7 (`messages.py`, `tasks.py`, `on_commit`), `/telegram/*`, `/bot/*` (BR-19), `aiogram 3` bot | 6 ta servis, bot `/my` va `/status`, xabarnomalar |
| **7** | 18–25-kunlar | §21 testlar (80%+), `ruff`, `security-review`, `docker-compose.prod.yml` + Nginx, HTTPS deploy, README, himoya | Deploy jonli, §29 checklist 100%, demo tayyor |

**Eng muhim kunlar — 3 va 4.**
