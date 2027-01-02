# "Avval reja" qoidasini commit + push qilish

## Maqsad
`.agents/rules/05-plan-first.md` qoidasi, `AGENTS.md` yangilanishi va `docs/plans/` papkasini
GitHub'ga (`origin`) yuborish — qoida barcha keyingi ishlarda kuchga kirishi uchun.

## O'zgaradigan fayllar (commit tarkibi)
- [NEW] .agents/rules/05-plan-first.md — always_on qoida: reja → tushuntirish → tasdiq → ish
- [MODIFY] AGENTS.md — "Ish uslubi" bandi yangi qoidaga havola bilan
- [NEW] docs/plans/.gitkeep — reja fayllari papkasi
- [NEW] docs/plans/2027-01-02-plan-first-commit.md — shu reja fayli

## Qadamlar
- [ ] 1. `git status` ko'rsatish (maxfiy fayl yo'qligini tekshirish: `.env`, `media/`, `__pycache__/`)
- [ ] 2. Faqat yuqoridagi 4 faylni aniq nomi bilan `git add` qilish (`git add .` emas)
- [ ] 3. Commit: `docs(agents): avval reja, keyin ish qoidasi qo'shildi`
- [ ] 4. `git push origin main`
- [ ] 5. `git status` / `git log -1` bilan natijani tekshirish

## Xavf / e'tibor
- To'g'ridan-to'g'ri `main` ga commit: o'zgarish faqat hujjat/agent sozlamasi, kod yo'q —
  `main` ishlaydigan holatda qoladi (oldingi `docs: PLAN.md` commit ham shunday qilingan).
- Commit guard hook `.env`/`media/` tushib qolsa bloklaydi.
- Push oldidan `origin/main` bilan sinxron (hozir `main` = `origin/main` = c0c1e81).

## Tekshirish
- `git log --oneline -1` — yangi commit
- `git status -sb` — `## main...origin/main` (ahead/behind yo'q)

## Ochiq savollar
- `main` ga to'g'ridan-to'g'ri (tavsiya) yoki `docs/agents-rules` branch + PR orqalimi?
