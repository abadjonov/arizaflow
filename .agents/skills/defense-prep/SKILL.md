---
name: defense-prep
description: >-
  Use when the user prepares for the ArizaFlow project defense, asks to explain how a part of
  the code works, wants a demo script, or wants to practice implementing a surprise requirement.
---

# Himoyaga tayyorgarlik (README §28)

## Rejimlar

### A. "Tushuntirib ber"
1. Savolga tegishli kodni top (fayl va qator havolasi bilan).
2. Javob tuzilmasi: **Nima** (1 jumla) → **Qayerda** (fayl:qator) → **Nega shunday** →
   **Buzilsa nima bo'ladi** → **Qaysi test isbotlaydi**.
3. Foydalanuvchidan o'z so'zi bilan qaytarib aytishni so'ra va to'ldir.

### B. Savol-javob mashqi
README §28.3 savollarini birma-bir ber, javobni kod bilan solishtir:
- Operator boshqa bo'lim arizasini ko'ra olmasligini nima ta'minlaydi?
- Ikki operator bir vaqtda "take" bossa nima bo'ladi?
- Nega task'ga ID beriladi? `on_commit` bo'lmasa qanday xato chiqadi?
- Celery worker o'chib qolsa xabarlar nima bo'ladi?
- Redis'da nima keshlangan va nimani keshlash xavfli?
- `ApplicationHistory` ni kim/qayerda yaratadi, o'zgarmasligi qanday ta'minlangan?
- Fayl yuklab olishda ruxsat qanday tekshiriladi?
- Bot boshqa odamning arizasini ko'rsatmasligi qanday ta'minlangan?
- SLA qayerda/qachon hisoblanadi, priority o'zgarsa nima bo'ladi?
- `PROTECT` va `CASCADE` qayerda va nega?

### C. Demo ssenariysi (10 daqiqa)
`seed_data` → user ariza yuboradi (fayl bilan) → operatorga Telegram → operator `take` →
`need_info` → user botda `/status` → `provide-info` → operator `rejected` (sabab) → tarix →
manager dashboard'da overdue → admin yangi kategoriya. Har qadam uchun aniq so'rov/hisob tayyorla.

### D. "Yangi talab" mashqi (20 daqiqa)
README §28.4 misollaridan birini tanla (masalan, `urgent` ni faqat manager tasdiqlaydi).
Foydalanuvchi o'zi reja tuzsin → agent faqat yo'naltiradi → qaysi fayllar o'zgarishi (transitions/
services/permissions/tests) → test bilan yakunlash. Kodni agent birinchi bo'lib yozmaydi.
