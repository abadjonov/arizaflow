---
trigger: always_on
description: Har qanday o'zgartirishdan oldin reja yozish va foydalanuvchi tasdig'ini kutish majburiy
---

# Avval reja, keyin ish (MAJBURIY)

## Qoida

Fayl yaratish/o'zgartirish/o'chirish yoki holatni o'zgartiruvchi buyruqdan
(`migrate`, `makemigrations`, `git commit`, `pip install`, fayl o'chirish,
`docker compose down -v` ...) OLDIN:

1. **O'rgan** — tegishli kod, README bo'limi, `PLAN.md` ni o'qi. Bu bosqichda faqat o'qish ruxsat.
2. **Reja yoz** — `docs/plans/YYYY-MM-DD-<qisqa-nom>.md` faylga, quyidagi shablon bo'yicha.
   Reja faylini yaratish — tasdiqsiz ruxsat etilgan yagona yozish amali.
3. **Tushuntir** — chatda 3–7 qatorli qisqa mazmun + reja fayliga havola + ochiq savollar.
4. **To'xta va kut** — shu javobda boshqa hech qanday o'zgartiruvchi amal qilma.
5. **Tasdiqdan keyin boshla.** Tasdiq = aniq "ha / boshla / tasdiqlayman / ok / davom et".
   Izoh yoki o'zgartirish so'ralsa — rejani yangila va yana kut.

## Reja shabloni

```markdown
# <Vazifa nomi>

## Maqsad
Nima va nega (1–3 gap).

## O'zgaradigan fayllar
- [NEW] path/to/file.py — qisqa izoh
- [MODIFY] path/to/file.py — qisqa izoh
- [DELETE] path/to/file.py — sabab

## Qadamlar
- [ ] 1. ...
- [ ] 2. ...

## Xavf / e'tibor
Migratsiya, ruxsat (404 vs 403), status o'tishlari, ma'lumot o'chishi, maxfiy qiymatlar.

## Tekshirish
Qaysi testlar/buyruqlar ishga tushiriladi (pytest, ruff, qo'lda tekshiruv).

## Ochiq savollar
Noaniq joylar — taxmin qilma, so'ra.
```

## Reja talab qilinmaydi

- Oddiy savol, tushuntirish, kodni ko'rib chiqish (o'zgartirishsiz).
- Faqat o'qish buyruqlari: `git status/log/diff`, `pytest`, `ruff check`, fayl o'qish.
- Foydalanuvchi aniq "reja shart emas, darhol qil" desa.

## Ish davomida

- Tasdiqlangan rejadan chiqma. Rejada yo'q katta o'zgarish kerak bo'lsa — to'xta,
  rejani yangila, qayta tasdiq so'ra.
- Tugagach: reja faylidagi qadamlarni `[x]` qil, oxiriga "Natija" bo'limini qo'sh
  (nima qilindi, test/ruff natijasi).
