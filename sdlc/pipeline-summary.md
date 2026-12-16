## 🤖 AI-generated feature: Add gluten-free flag to bread pages for editors, readers and API clients

### Design
I designed a `gluten_free` boolean (default False) for `BreadPage`. It comes with an admin panel, an API field, a "Gluten free" line in the detail template's meta block, migration 0012 and tests. Nothing has been run yet. The API path `/api/v2/pages/` is an assumption from the standard Wagtail setup

### Implementation
Build summary

### Code review
✅ approved

### Tests
I wrote 14 tests in `bakerydemo/breads/test_gluten_free.py`, and all of them pass. The full suite now runs 25 tests, which is the 11 baseline tests plus the 14 new ones, and all 25 pass. I ran it with the official command, `uv run python manage.py test`, using the test settings.

### QA
✅ approved

### Cost
Model spend for this run: $2.5407 of $7.00 budget (ModelGateway ledger).

---
See `sdlc/` for full agent reports.

### Criterion traceability

| Criterion | Probe(s) | Test file(s) | Status |
|---|---|---|---|
| **AC-1** Given an editor opens a bread page in the Wagtail admin, When they view the cont | - | app/bakerydemo/breads/test_gluten_free.py | test-linked |
| **AC-2** Given a bread page is saved with gluten free checked, When a reader opens its de | - | app/bakerydemo/breads/test_gluten_free.py | test-linked |
| **AC-3** Given a bread page is saved with gluten free unchecked, When a reader opens its  | - | app/bakerydemo/breads/test_gluten_free.py | test-linked |
| **AC-4** Given a bread page with gluten free set, When an API client requests the bread p | api-bread-gluten-free-field | app/bakerydemo/breads/test_gluten_free.py | verified |
| **AC-5** Given bread pages that existed before the migration, When the migration runs, Th | - | app/bakerydemo/breads/test_gluten_free.py | test-linked |

Test-linked criteria pass or fail with the suite: PASS
