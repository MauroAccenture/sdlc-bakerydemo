### Criterion traceability

| Criterion | Probe(s) | Test file(s) | Status |
|---|---|---|---|
| **AC-1** Given a new bread page is created in the editor and the gluten free option is le | - | app/bakerydemo/breads/tests/test_gluten_free.py | test-linked |
| **AC-2** Given an editor is on the bread page edit form, When they tick "Gluten free" and | - | app/bakerydemo/breads/tests/test_gluten_free.py | test-linked |
| **AC-3** Given a live bread page with `gluten_free` True, When its detail page is request | - | app/bakerydemo/breads/tests/test_gluten_free.py | test-linked |
| **AC-4** Given a live bread page with `gluten_free` False, When its detail page is reques | - | app/bakerydemo/breads/tests/test_gluten_free.py | test-linked |
| **AC-5** Given a live bread page with `gluten_free` True, When the Pages API detail endpo | api-pages-gluten-free-field | app/bakerydemo/breads/tests/test_gluten_free.py | test-linked |
| **AC-6** Given bread pages that existed before the migration, When the migration is appli | - | app/bakerydemo/breads/tests/test_gluten_free.py | test-linked |
| **AC-7** Given the migration is applied, When `makemigrations --check` runs, Then no furt | - | app/bakerydemo/breads/tests/test_gluten_free.py | test-linked |

Test-linked criteria pass or fail with the suite: PASS
