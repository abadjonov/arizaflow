# Majburiy test holatlari (README §21)

## Auth va rollar
- [ ] Ro'yxatdan o'tishda `role="admin"` yuborilsa ham `user` bo'ladi.
- [ ] Faqat admin rol bera oladi; manager bera olmaydi.
- [ ] Operator yaratishda `department` majburiy.
- [ ] Bloklangan xodim login qila olmaydi.

## Ko'rish qamrovi (BR-1, BR-2)
- [ ] User faqat o'z arizalarini ko'radi; begona ariza → 404.
- [ ] Operator boshqa bo'lim arizasini ko'ra olmaydi → 404.
- [ ] Manager faqat o'z bo'limi arizalarini ko'radi.
- [ ] Admin hammasini ko'radi.

## Ariza yaratish
- [ ] Noyob `number` (`AF-YYYY-NNNNNN`).
- [ ] `department` va `priority` kategoriyadan; user yuborgani e'tiborsiz.
- [ ] Nofaol kategoriyaga ariza yuborib bo'lmaydi.
- [ ] `sla_deadline` priority'ga mos.
- [ ] `created` tarix yozuvi paydo bo'ladi.

## Biriktirish
- [ ] Operator biriktirilmagan arizani oladi.
- [ ] Olingan arizani ikkinchi operator ola olmaydi → 409.
- [ ] Boshqa bo'lim operatoriga biriktirib bo'lmaydi.
- [ ] Har bir biriktirish tarixga yoziladi.

## Status o'tishlari (BR-4, BR-5, BR-7)
- [ ] Har bir ruxsat etilgan o'tish ishlaydi (parametrlangan).
- [ ] Har bir ruxsat etilmagan o'tish → 409 (parametrlangan).
- [ ] Biriktirilmagan arizani `in_review` ga o'tkazib bo'lmaydi.
- [ ] Operator o'ziga biriktirilmagan arizaning statusini o'zgartira olmaydi.
- [ ] `rejected` — `reason` siz bo'lmaydi.
- [ ] `need_info` — `comment` siz bo'lmaydi.
- [ ] Har o'zgarish tarixga to'g'ri `from_status`/`to_status` bilan yoziladi.

## User cheklovlari (BR-6)
- [ ] `new` holatida user tahrirlaydi.
- [ ] `in_review` da tahrirlab bo'lmaydi → 409.
- [ ] `provide-info` faqat `need_info` da ishlaydi va `in_review` ga qaytaradi.
- [ ] User `change-status` chaqira olmaydi → 403.

## Izoh va fayllar
- [ ] User ichki izohlarni ko'rmaydi (ro'yxatda ham, tarixda ham).
- [ ] User ichki izoh yoza olmaydi.
- [ ] 5 MB dan katta fayl rad etiladi.
- [ ] Ruxsat etilmagan turdagi fayl rad etiladi.
- [ ] 6-fayl rad etiladi.
- [ ] Begona arizaning faylini yuklab olib bo'lmaydi → 404.

## SLA va Celery
- [ ] `check_sla_overdue` muddati o'tganlarni belgilaydi, qolganlarini — yo'q.
- [ ] Yakuniy holatdagilar overdue bo'lmaydi.
- [ ] SLA ogohlantirishi bir ariza uchun faqat bir marta.
- [ ] `priority` o'zgarganda `sla_deadline` qayta hisoblanadi.
- [ ] Status o'zgarganda `notify_status_changed` chaqiriladi (mock).

## Bot
- [ ] Noto'g'ri `X-Bot-Secret` → rad etiladi.
- [ ] Bot boshqa foydalanuvchining arizasini qaytarmaydi.

## Maqsad
- [ ] `services.py` va `permissions.py` coverage ≥ 80% (`pytest --cov=apps`).
