---
name: daily-progress
description: >-
  Use when the user asks what to do today, where the project stands, what is left, or wants a
  progress check against the 7-day PLAN.md and the final submission checklist.
---

# Kunlik holat va reja (`PLAN.md`, README §23, §29)

## Bosqichlar

1. **Asosiy manbani o'qi:** repo ildizidagi `PLAN.md` (7 kunlik checklist) va [references/day-plan.md](references/day-plan.md).
2. **Repo holatini yig':**
   ```powershell
   git log --oneline -15
   git status --short
   Get-ChildItem -Recurse apps -Include models.py,services.py,tasks.py,views.py -ErrorAction SilentlyContinue | Select-Object FullName
   ```
   Agar Docker ishlayotgan bo'lsa: `docker compose ps`, `docker compose exec web pytest -q`.
3. **Solishtir va sinxronla:** `PLAN.md` dagi `- [ ]` / `- [x]` bandlarni real kod/testlar bilan solishtir. Haqiqatan bajarilgan va tekshirilgan bandlarni `- [x]` qilib yangilashni taklif qil (yoki bajarilgandan keyin yangila).
4. **Hisobot ber** (qisqa):
   - Hozirgi kun (`0–7`) va bajarilganlar foizi (`[x]` / jami).
   - Orqada qolgan muhim narsalar (ayniqsa **3–4-kunlar**: ruxsatlar va status mashinasi).
   - **Bugungi 3–5 vazifa**, har biri uchun kun oxiridagi tekshiriladigan natija.
5. **Kun oxirida eslat:** testlar o'tishi, `ruff`, `PLAN.md` ni `[x]` bilan yangilash, kichik commit'lar, `git push`.
6. 6–7-kunlarda `PLAN.md` oxiridagi yakuniy topshirish checklist'ini (README §29) ham tekshir.

## Eslatma

- E1–E11 ni mentor topshirmaguncha rejaga qo'shma.
- 2 soatdan ortiq bir muammoda qolinsa — mentorga savol shablonini taklif qil (README §30.11).
