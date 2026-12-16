### Criterion traceability

| Criterion | Probe(s) | Test file(s) | Status |
|---|---|---|---|
| **AC-1** Given an editor opens a bread page in the Wagtail admin, When they view the cont | - | app/bakerydemo/breads/test_gluten_free.py | test-linked |
| **AC-2** Given a bread page is saved with gluten free checked, When a reader opens its de | - | app/bakerydemo/breads/test_gluten_free.py | test-linked |
| **AC-3** Given a bread page is saved with gluten free unchecked, When a reader opens its  | - | app/bakerydemo/breads/test_gluten_free.py | test-linked |
| **AC-4** Given a bread page with gluten free set, When an API client requests the bread p | api-bread-gluten-free-field | app/bakerydemo/breads/test_gluten_free.py | verified |
| **AC-5** Given bread pages that existed before the migration, When the migration runs, Th | - | app/bakerydemo/breads/test_gluten_free.py | test-linked |

Test-linked criteria pass or fail with the suite: PASS
