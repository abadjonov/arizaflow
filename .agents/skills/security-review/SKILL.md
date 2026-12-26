---
name: security-review
description: >-
  Use when the user asks to review ArizaFlow code, before a commit/PR, or after changes to
  permissions, selectors, views, attachments, comments, Telegram/bot endpoints or settings.
  Finds access-control leaks, status bypasses, secret leaks and other point-losing mistakes.
---

# Xavfsizlik va sifat review (README §27, §30, OWASP A01)

## Bosqichlar

1. **Qamrovni aniqla:** `git diff --stat main...HEAD` (yoki `git status`) — qaysi fayllar o'zgargan.
2. **Checklist bo'yicha yur:** [references/checklist.md](references/checklist.md). Har band uchun:
   kodni o'qi → mos test bormi → yo'q bo'lsa xavf deb belgila.
3. **Tezkor qidiruvlar** (PowerShell):
   ```powershell
   # Servisdan tashqarida status/tarix yozish
   Get-ChildItem -Recurse apps -Include *.py | Select-String "update\(status|ApplicationHistory.objects.create" |
     Where-Object { $_.Path -notmatch "services.py|tasks.py|tests|migrations" }
   # View'da to'g'ridan-to'g'ri Application.objects (selector'siz)
   Get-ChildItem -Recurse apps -Include views.py | Select-String "Application.objects"
   # Secret'lar repoda
   git ls-files | Select-String "\.env$|media/"
   Get-ChildItem -Recurse -Include *.py | Select-String "SECRET_KEY\s*=\s*['""]|TELEGRAM_BOT_TOKEN\s*=\s*['""]"
   ```
4. **Hisobot** — jadval: `Jiddiylik (Kritik/Yuqori/O'rta/Past) | Fayl:qator | Muammo | Qanday tuzatish | Tekshiruvchi test`.
   Kritik: boshqa user/bo'lim ma'lumoti ko'rinishi, ichki izoh sizishi, status/tarix bypass, secret repoda.
5. **Tuzatish** — foydalanuvchi tasdiqlasa; har tuzatish bilan birga uni isbotlovchi test.

## Tekshirish

- Hisobotdagi har "Kritik/Yuqori" band uchun yozilgan test avval qizil (yoki mavjud emas), tuzatishdan keyin yashil.
