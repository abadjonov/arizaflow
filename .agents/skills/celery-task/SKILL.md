---
name: celery-task
description: >-
  Use when adding or changing a Celery task, a Celery Beat periodic job, or a Telegram
  notification (T1-T7) in ArizaFlow, including message templates and their tests.
---

# Celery task / Telegram xabarnoma qo'shish (README §16, §17)

## Bosqichlar

1. **Qaysi xabarnoma:** README §6.7 (T1–T7) va §16.2 jadvalidan task nomi, qabul qiluvchi, trigger.
2. **Matn shabloni:** `apps/notifications/messages.py` da sof funksiya
   (`def status_changed_text(app, old_status) -> str`), README §17.3 formatida. Ichki izoh YO'Q.
3. **Task:** `apps/notifications/tasks.py` (SLA — `apps/applications/tasks.py`):
   ```python
   @shared_task
   def notify_status_changed(application_id: int) -> None:
       app = Application.objects.select_related("applicant").filter(pk=application_id).first()
       if not app or not app.applicant.telegram_chat_id:
           return
       send_telegram_message.delay(app.applicant.telegram_chat_id, status_changed_text(app))
   ```
4. **Yuboruvchi:** `send_telegram_message` — `autoretry_for=(httpx.HTTPError,)`, `retry_backoff=True`,
   `max_retries=5`; ichida `apps/notifications/telegram.send_message()`.
5. **Chaqiruv joyi:** servis ichida `transaction.on_commit(lambda: notify_...delay(app.id))`.
6. **Davriy bo'lsa:** `config/celery.py` / settings `CELERY_BEAT_SCHEDULE` ga
   (`crontab(minute="*/10")`); task idempotent bo'lsin (qayta ishga tushsa ikki marta yubormasin).
7. **Testlar:**
   - Matn funksiyasi — kutilgan satrlar bor, ichki izoh yo'q.
   - Task — `send_message` mock; `chat_id` yo'q bo'lsa chaqirilmaydi.
   - Servis — `django_capture_on_commit_callbacks` bilan task `delay` chaqirilgani.
   - Beat (`check_sla_overdue`) — `freeze_time`; faqat ochiq va muddati o'tganlar; ikkinchi
     chaqiruvda qayta xabar yo'q.

## Tekshirish

```bash
docker compose exec web pytest apps/notifications apps/applications -k "notify or sla" -v
docker compose logs -f worker beat      # real ishga tushirishda task "succeeded"
```
