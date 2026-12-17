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
