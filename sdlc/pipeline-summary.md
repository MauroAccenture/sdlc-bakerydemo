## 🤖 AI-generated feature: Add editor-managed gluten-free flag to bread pages for readers and API clients

### Design
I wrote sdlc/design.md, sdlc/deliverables.json and sdlc/probes.json, and the tool results confirmed all three writes. The design adds a `gluten_free` BooleanField (default False) to BreadPage, with an edit-form checkbox, migration 0012, an APIField and a "Gluten free" label in bread_page.html. Four 

### Implementation
Build summary

### Code review
✅ approved

### Tests
A = 0

### QA
✅ approved

### Cost
Model spend for this run: $3.2860 of $7.00 budget (ModelGateway ledger).

---
See `sdlc/` for full agent reports.

### Criterion traceability

| Criterion | Probe(s) | Test file(s) | Status |
|---|---|---|---|
| **AC-1** Given an editor opens a bread page in the Wagtail admin, When they view the page | - | app/bakerydemo/breads/test_gluten_free.py | test-linked |
| **AC-2** Given an editor ticks gluten free and publishes a bread page, When a reader open | - | app/bakerydemo/breads/test_gluten_free.py | test-linked |
| **AC-3** Given a bread page is not marked gluten free, When a reader opens its detail pag | - | app/bakerydemo/breads/test_gluten_free.py | test-linked |
| **AC-4** Given a published bread page marked gluten free, When an API client requests tha | api-bread-list-gluten-free-field | app/bakerydemo/breads/test_gluten_free.py | verified |
| **AC-5** Given a published bread page not marked gluten free, When an API client requests | api-bread-unknown-field-error | app/bakerydemo/breads/test_gluten_free.py | verified |
| **AC-6** Given bread pages that existed before this change, When the migration runs, Then | - | app/bakerydemo/breads/test_gluten_free.py | test-linked |

Test-linked criteria pass or fail with the suite: PASS
