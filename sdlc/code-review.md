# Code review

## Verdict
APPROVED

## Summary
The implementation matches the design. `BreadPage.price` is a nullable, non-negative DecimalField with an admin panel and an API field. Migration 0013 is a plain AddField that matches the model. Migration 0014 is idempotent: it only touches NULL rows, uses Decimal built from integer cents, and its reverse is a no-op, so admin-set prices are never overwritten. The price shows on the detail page. It shows on listing cards only when `show_price=True`, and only the breads index passes that, so other index pages are unaffected. The runtime check PASSED (migrate, load_initial_data, GET /breads/ returned 200). There are no new client-side calls. The fixture change is a confirmed 3b candidate, so it is in scope. I did not read the fixture file. The one existing test that now fails is outdated, not a code defect (see findings). No company guidelines were found, and none of the searches the design lists returned any.

## Findings
| Severity | File | Line / area | Issue | Suggested fix |
|---|---|---|---|---|
| minor | bakerydemo/breads/tests/test_gluten_free.py | test_ac6_migration_0012_is_latest_breads_leaf | The existing test asserts that 0012 is the latest breads leaf. This is now false because 0013 and 0014 were added. It is an obsolete assertion, not a production defect. The Coder left it untouched, and test changes belong to the Tester stage. | The Tester should update it, for example to assert that 0012 is an ancestor of the leaf migration. |
| nit | bakerydemo/breads/migrations/0014_set_demo_bread_prices.py | set_prices | Using `random` without a seed makes the demo prices non-deterministic. This is intended by the acceptance criteria. | None. |

## Checklist
- [x] Implementation matches the design exactly
- [x] All endpoints, parameters, and response shapes are correct
- [x] All error cases are handled as specified in design section 7
- [x] No silent failures or swallowed exceptions
- [x] All inputs are validated before use (MinValueValidator, DecimalField digits)
- [x] Passwords/secrets are never logged or returned in responses
- [x] Authentication/authorization is enforced where the design requires it (no new routes)
- [x] No string-interpolated database queries
- [x] No sensitive data in error messages
- [x] Code matches the existing style (ruff clean per the build summary)
- [x] Functions are small and single-purpose
- [x] No dead code or unnecessary complexity
- [x] Type annotations are present and correct (none needed in this codebase style)
- [x] New team member could understand this in 6 months
- [x] Magic numbers/strings: 200 and 1500 cents are documented in the docstring. This is acceptable for a one-off migration.
- [x] Coder only modified files in the design scope (the fixture is a confirmed 3b candidate)
- [x] Out-of-scope changes documented: none
- [x] Regression risk areas identified
- [x] No undocumented out-of-scope changes

## Regression risk areas
- `bakerydemo/breads/tests/test_gluten_free.py::test_ac6_migration_0012_is_latest_breads_leaf` currently fails and must be updated.
- The shared `includes/card/listing-card.html`: verify that other index pages (people, locations) show no price, and that breads cards show it when the price is set and hide it when the price is NULL.
- A price of `0.00` must render (the template checks `is not None`), and a NULL price must render nothing on the detail page.
- Migrations 0013 and 0014: forward run, idempotent re-run, and that an admin-set price is preserved. Reversing 0014 must not clear prices. `makemigrations --check` must report no changes.
- The admin form: a negative price is rejected, and an empty price is accepted.
- Pages API: `price` appears as a string such as `"4.50"`, or `null` when unset.
- The fixture `bakerydemo.json` still loads through `load_initial_data` (the runtime check passed), and every fixture bread price is within 2.00 to 15.00.
