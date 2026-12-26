---
trigger: model_decision
description: >-
  ArizaFlow biznes qoidalari BR-1..BR-20, validation chegaralari va xato kodlari.
  Ariza, izoh, fayl, foydalanuvchi yoki rol bilan bog'liq logika yozilganda yoki tekshirilganda yukla.
---

# Biznes qoidalari (README §8, §13)

| # | Qoida | Amalga oshirish |
| --- | --- | --- |
| BR-1 | User faqat o'z arizalarini ko'radi | selector filtri; begona → 404 |
| BR-2 | Operator bo'limini **ko'radi**, faqat o'ziga biriktirilganni **boshqaradi** | selector + `CanManageApplication` |
| BR-3 | Noyob `number` | `AF-{yil}-{pk:06d}`, `unique=True` |
| BR-4 | Status faqat ruxsat etilgan ketma-ketlikda | `ALLOWED_TRANSITIONS` + service |
| BR-5 | Har status o'zgarishi tarixda | `ApplicationHistory` faqat create |
| BR-6 | User ko'rib chiqilayotgan arizani o'zgartira olmaydi | tahrir faqat `new`; `need_info` da faqat `provide-info` |
| BR-7 | Rad etish sababi majburiy | `reason` 10–1000 belgi |
| BR-8 | Ro'yxatdan o'tishda faqat `user`; rolni faqat admin beradi | `role` read_only |
| BR-9 | Operator/manager bo'limga biriktirilgan; user/admin bo'limsiz | `CheckConstraint` + serializer |
| BR-10 | Ariza faqat o'sha bo'lim operatoriga biriktiriladi | `assignee_wrong_department` |
| BR-11 | Faqat faol kategoriyaga ariza | `category_inactive` |
| BR-12 | `department` kategoriyadan avtomatik | user tanlamaydi |
| BR-13 | `priority` kategoriyadan; faqat xodim o'zgartiradi | `change-priority` |
| BR-14 | Ichki izohlar user'ga hech qachon ko'rinmaydi | serializer/selector + bot |
| BR-15 | User fayl yuklash/o'chirish faqat `new`/`need_info` da | service tekshiruvi |
| BR-16 | Yakuniy holatga izoh ham, fayl ham qo'shilmaydi | `application_closed` |
| BR-17 | Ikki operator bir arizani bir vaqtda ola olmaydi | shartli `update()` / `select_for_update` |
| BR-18 | Fayllar faqat ruxsat tekshiriladigan endpoint orqali | `/attachments/{id}/download/` |
| BR-19 | Bot arizani faqat egasiga ko'rsatadi | `chat_id` → user → `applicant` |
| BR-20 | Bloklangan xodimga biriktirilmaydi; bloklangan login qilmaydi | `assignee_inactive` |

## Validation chegaralari

- `email` unikal; `password` — `validate_password`; `phone_number` — `^\+998\d{9}$`.
- Application: `title` 5–200, `description` 10–5000.
- Comment: `text` 1–2000. User `is_internal=true` yuborsa → 400 (tanlov README'da hujjatlanadi).
- `rejected` → `reason` 10–1000; `need_info` → `comment` 10–1000; `provide-info` → `comment` majburiy.
- Fayl: ≤ 5 MB, `pdf, jpg, jpeg, png, docx` (kengaytma + MIME), bitta arizaga ≤ 5 ta.

## Xato kodlari

| `code` | HTTP |
| --- | --- |
| `invalid_status_transition` | 409 |
| `not_assigned` | 400 |
| `already_assigned` | 409 |
| `not_your_application` | 403 |
| `assignee_wrong_department` | 400 |
| `assignee_inactive` | 400 |
| `category_inactive` | 400 |
| `application_locked` | 409 |
| `application_closed` | 409 |
| `file_too_large` | 413 |
| `file_type_not_allowed` | 400 |
| `too_many_files` | 400 |
| `has_related_objects` | 409 |

HTTP: 401 — token yo'q; 403 — rol yetarli emas; 404 — topilmadi yoki qamrovdan tashqarida.
