---
trigger: glob
globs: "**/tasks.py, apps/notifications/**, apps/dashboard/**, bot/**, config/celery.py"
description: Celery/Beat task'lar, Redis kesh, Telegram xabarnomalar va aiogram bot qoidalari
---

# Celery, Redis va Telegram (README §16, §17)

## Celery task'lar

- Argument — faqat ID va oddiy turlar: `notify_status_changed.delay(application.id)`.
- Chaqiruv — har doim commit'dan keyin: `transaction.on_commit(lambda: task.delay(app.id))`.
- Tarmoq chaqiruvi retry bilan:
  ```python
  @shared_task(bind=True, autoretry_for=(httpx.HTTPError,), retry_backoff=True, max_retries=5)
  def send_telegram_message(self, chat_id: int, text: str): ...
  ```
- Telegram ishlamasa ham API javobi kechikmaydi va xato bermaydi — HTTP so'rov ichida
  Telegram'ga sinxron murojaat YO'Q.
- Task ichida obyekt topilmasa (`DoesNotExist`) — log yoz va jim chiq, qayta urinma.
- `chat_id` yo'q foydalanuvchiga xabar yuborilmaydi (xato emas).

| Task | Joy | Vazifa |
| --- | --- | --- |
| `notify_application_created` | notifications | T1 user'ga, T3 bo'lim operatorlariga |
| `notify_status_changed` | notifications | T2 user'ga |
| `notify_assigned` | notifications | T4 operatorga |
| `notify_info_provided` | notifications | biriktirilgan operatorga |
| `send_telegram_message` | notifications | bitta xabar, retry |
| `check_sla_overdue` | applications | Beat, `crontab(minute="*/10")`, T7 managerga |

## Redis kesh

| Nima | Kalit | TTL | Tozalash |
| --- | --- | --- | --- |
| Dashboard stats | `stats:{department_id or 'all'}:{date_from}:{date_to}` | 300 s | muddat tugaganda |
| Faol kategoriyalar | `categories:active` | 3600 s | kategoriya yaratilganda/o'zgarganda |

- Ariza holati, ruxsatlar, foydalanuvchi ma'lumotlari KESHLANMAYDI.
- Stats javobida `cached_at`.

## Telegram xabarlar

- Matn shablonlari faqat `apps/notifications/messages.py` da (sof funksiyalar → oson test).
- Bot API'ga yuborish faqat `apps/notifications/telegram.py` → `send_message()` (testda mock).
- Ichki izohlar xabarlarga kirmaydi (BR-14).

## Hisobni bog'lash (deep link)

1. `POST /telegram/link/` → `telegram_link_token` (bir martalik) → `https://t.me/<bot>?start=<token>`.
2. Bot `/start <token>` → `POST /telegram/confirm/` (`X-Bot-Secret`) `{token, chat_id}`.
3. Backend `telegram_chat_id` saqlaydi, tokenni o'chiradi.

## aiogram bot (`bot/`)

- Alohida jarayon (`bot` servisi), bazaga ulanmaydi, Django import qilmaydi — faqat
  `bot/api_client.py` (httpx) orqali `BACKEND_API_URL` ga.
- Buyruqlar: `/start`, `/help`, `/my` (oxirgi 5), `/status AF-YYYY-NNNNNN`, faqat raqam yuborish.
- Begona yoki yo'q raqam → "Ariza topilmadi" (BR-19).
- Xabarnomalarni bot emas, Celery worker yuboradi.
- E9 (inline tugmalar) — foydalanuvchi so'ramaguncha qilinmaydi.
