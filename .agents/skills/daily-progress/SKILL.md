---
name: daily-progress
description: >-
  Use when the user asks what to do today, where the project stands, what is left, or wants a
  progress check against the ArizaFlow 20-25 day plan and the final submission checklist.
---

# Kunlik holat va reja (README §23, §29)

## Bosqichlar

1. **Repo holatini yig':**
   ```powershell
   git log --oneline -15
   git status --short
   Get-ChildItem -Recurse apps -Include models.py,services.py,tasks.py,views.py -ErrorAction SilentlyContinue | Select-Object FullName
   ```
   Agar Docker ishlayotgan bo'lsa: `docker compose ps`, `docker compose exec web pytest -q`.
2. **Solishtir:** [references/day-plan.md](references/day-plan.md) dagi har kun natijasi
   repoda bormi — ✅ / 🟡 qisman / ❌.
3. **Hisobot ber** (qisqa):
   - Hozirgi taxminiy kun va bajarilganlar.
   - Orqada qolgan muhim narsalar (ayniqsa 6–8-kunlar: ruxsat va status logikasi).
   - **Bugungi 3–5 vazifa**, har biri uchun kun oxiridagi tekshiriladigan natija.
4. **Kun oxirida eslat:** testlar o'tishi, kichik commit'lar, `git push`.
5. Oxirgi kunlarda (19+) README §29 yakuniy checklistini ham tekshir.

## Eslatma

- E1–E11 ni mentor topshirmaguncha rejaga qo'shma.
- 2 soatdan ortiq bir muammoda qolinsa — mentorga savol shablonini taklif qil (README §30.11).
