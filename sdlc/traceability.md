### Criterion traceability

| Criterion | Probe(s) | Test file(s) | Status |
|---|---|---|---|
| **AC-1** Given a new bread page is created in the editor and the gluten free option is le | - | - | UNCOVERED |
| **AC-2** Given an editor is on the bread page edit form, When they tick "Gluten free" and | - | - | UNCOVERED |
| **AC-3** Given a live bread page with `gluten_free` True, When its detail page is request | - | - | UNCOVERED |
| **AC-4** Given a live bread page with `gluten_free` False, When its detail page is reques | - | - | UNCOVERED |
| **AC-5** Given a live bread page with `gluten_free` True, When the Pages API detail endpo | pages-api-bread-gluten-free-field, pages-api-unknown-field-rejected | - | UNCOVERED |
| **AC-6** Given bread pages that existed before the migration, When the migration is appli | - | - | UNCOVERED |
| **AC-7** Given the migration is applied, When `makemigrations --check` runs, Then no furt | - | - | UNCOVERED |

⚠️ Not covered by any probe or test: AC-1, AC-2, AC-3, AC-4, AC-5, AC-6, AC-7.

Test-linked criteria pass or fail with the suite: PASS
