---
name: write-tests
description: >-
  Use when writing or extending pytest tests for ArizaFlow, increasing coverage, or
  checking which mandatory test cases from README section 21 are still missing.
---

# Test yozish (README §21)

## Bosqichlar

1. **Nima testlanadi:** o'zgargan modul uchun [references/test-checklist.md](references/test-checklist.md)
   dan tegishli bandlarni tanla. Foydalanuvchiga ro'yxatni ko'rsat.
2. **Infratuzilma bormi:** `conftest.py` (rol bo'yicha `APIClient` fixture'lari), `factories.py`.
   Yo'q bo'lsa — avval shularni yoz:
   ```python
   @pytest.fixture
   def api_as():
       def _make(user):
           c = APIClient(); c.force_authenticate(user); return c
       return _make
   ```
3. **Mock'lar:** `send_message` (Telegram), `task.delay` yoki eager; `on_commit` uchun
   `django_capture_on_commit_callbacks(execute=True)`; fayl — `SimpleUploadedFile` + `tmp_path`;
   vaqt — `freeze_time`.
4. **Parametrlash:** status o'tishlari va rol × amal matritsasi `@pytest.mark.parametrize` bilan.
5. **Har test bitta narsani isbotlaydi**; nomi buni aytadi.
6. **Assert'lar:** status kodi + `code` (biznes xatoda) + bazadagi holat + tarix yozuvi.
7. **Ishga tushir va coverage ko'r:**
   ```bash
   docker compose exec web pytest -v --cov=apps --cov-report=term-missing
   ```
8. Checklistda bajarilgan bandlarni foydalanuvchiga belgilab ko'rsat.

## Namuna — ruxsat etilmagan o'tishlar

```python
INVALID = [("new", "approved"), ("new", "completed"), ("completed", "in_review"),
           ("rejected", "in_review"), ("approved", "rejected"), ("need_info", "approved")]

@pytest.mark.parametrize("from_status,to_status", INVALID)
def test_invalid_transition_returns_409(api_as, operator, from_status, to_status):
    app = ApplicationFactory(status=from_status, department=operator.department, assigned_to=operator)
    r = api_as(operator).post(f"/api/v1/applications/{app.number}/change-status/",
                              {"status": to_status, "reason": "x" * 20, "comment": "x" * 20})
    assert r.status_code == 409
    assert r.data["code"] == "invalid_status_transition"
```

## Tekshirish

- Barcha testlar yashil; `services.py`, `permissions.py` coverage ≥ 80%.
