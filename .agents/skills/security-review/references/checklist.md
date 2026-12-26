# Review checklist

## Kirish nazorati (ball kamayadi!)
- [ ] User boshqa foydalanuvchining arizasini API orqali ko'ra olmaydi (list, detail, comments, attachments, history, download).
- [ ] User boshqa foydalanuvchining arizasini BOT orqali ko'ra olmaydi (`/bot/applications/{number}/?chat_id=`).
- [ ] Operator boshqa bo'lim arizasini ko'ra va boshqara olmaydi.
- [ ] Operator o'ziga biriktirilmagan arizaning statusini/priority'sini o'zgartira olmaydi.
- [ ] Manager boshqa bo'limga biriktira olmaydi; rol bera olmaydi.
- [ ] Begona obyekt → 404 (403 emas — mavjudlik oshkor bo'lmasin).
- [ ] Har bir ariza bilan bog'liq endpoint obyektni selector orqali oladi.
- [ ] `has_permission` bilan cheklanmagan — object-level tekshiruv bor.

## Ma'lumot sizishi
- [ ] Ichki izohlar user'ga ko'rinmaydi: izohlar ro'yxati, tarix `note`, bot javoblari, Telegram xabarlari.
- [ ] Fayllar `/media/` orqali ochiq emas; download ruxsatni tekshiradi; fayl nomi UUID.
- [ ] Serializer'larda `fields = "__all__"` yo'q (parol, token, `telegram_link_token` chiqmaydi).

## Status va tarix
- [ ] `status` barcha serializer'larda `read_only`.
- [ ] Status faqat `services.change_status` / `provide_info` orqali.
- [ ] `ApplicationHistory` faqat servis/task'da; update/delete endpoint yo'q; admin read-only.
- [ ] Admin'da `Application.status` `readonly_fields` da.
- [ ] `take` race condition'dan himoyalangan.

## Ro'yxatdan o'tish va rollar
- [ ] `register` da `role`, `department`, `is_staff`, `is_superuser` qabul qilinmaydi.
- [ ] `/auth/me/` PATCH rol/bo'limni o'zgartira olmaydi.
- [ ] Bloklangan foydalanuvchi login qila olmaydi.

## Bot / Telegram
- [ ] `X-Bot-Secret` `secrets.compare_digest` bilan tekshiriladi; noto'g'ri → 403.
- [ ] `telegram_link_token` bir martalik, ishlatilgach o'chiriladi.
- [ ] Telegram yiqilsa API javobi buzilmaydi (faqat Celery orqali).

## Fayl yuklash
- [ ] Hajm, kengaytma + MIME, soni tekshiriladi; xato kodlari to'g'ri.
- [ ] User yakuniy/`in_review` holatda yuklay/o'chira olmaydi.

## Celery
- [ ] Task'larga ID beriladi; `on_commit` ishlatiladi; retry bor.

## Konfiguratsiya
- [ ] `.env`, token, `SECRET_KEY` repoda yo'q; `.env.example` bor.
- [ ] Prod: `DEBUG=False`, `ALLOWED_HOSTS`, `CORS_ALLOWED_ORIGINS`, `CSRF_TRUSTED_ORIGINS`.
- [ ] Docker'da `localhost` o'rniga servis nomlari.

## Sifat
- [ ] N+1 yo'q (`select_related`, `annotate`).
- [ ] Holat/ruxsat keshlanmagan.
- [ ] Swagger'da tag, tavsif, xato javoblari.
