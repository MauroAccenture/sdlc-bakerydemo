# Build summary

## Summary
Added an optional, non-negative EUR `price` DecimalField (max_digits=6, decimal_places=2, NULL = unset) to `BreadPage`, with an admin panel and an API field. A schema migration (0013) adds the column. A separate data migration (0014) sets a random price from 2.00 to 15.00 only where the price is NULL. It is idempotent, and its reverse is a no-op, so admin-set prices are never overwritten. The price shows in the bread detail meta block. It shows on listing cards only when `show_price=True` is passed, and only the breads index passes it. The demo fixture now carries a price for each bread page.

## Files changed
| File | Action | Description |
|---|---|---|
| bakerydemo/breads/models.py | modify | `price` field with `MinValueValidator(Decimal("0.00"))`, `FieldPanel("price")`, `APIField("price")` |
| bakerydemo/breads/migrations/0013_breadpage_price.py | create | AddField schema migration |
| bakerydemo/breads/migrations/0014_set_demo_bread_prices.py | create | RunPython `set_prices` (NULL rows only, Decimal from integer cents, `.update()`), reverse is `noop` |
| bakerydemo/templates/breads/bread_page.html | modify | Price entry in `bread-detail__meta` |
| bakerydemo/templates/includes/card/listing-card.html | modify | Price line guarded by `show_price` |
| bakerydemo/templates/breads/breads_index_page.html | modify | Include passes `show_price=True` |
| bakerydemo/base/fixtures/bakerydemo.json | modify | Confirmed 3b candidate: 11 `breads.breadpage` entries each got a `"price"` between 2.00 and 15.00 |

## Files not changed
None. `bakerydemo/breads/tests/test_price.py` is listed in the design but belongs to the Tester, so I did not create it.

## Unplanned file changes
None. The fixture was a 3b candidate and the search confirmed it.

## New dependencies added
None.

## New environment variables required
None.

## Assumptions made
- The migration was hand-written to match the model, with no spurious `body` AlterField. `makemigrations --check --dry-run` reports "No changes detected".
- Verification: `ruff check`, `ruff format --check` and `manage.py check` are clean.
- Targeted run `manage.py test bakerydemo.breads`: 20 tests ran and 1 failed.
  - The failure is the existing `test_gluten_free.py::test_ac6_migration_0012_is_latest_breads_leaf`.
  - It asserts that 0012 is the latest breads leaf migration. That assertion is now outdated because 0013 and 0014 are the new leaves.
  - I did not edit the test, because tests belong to the Tester. It needs updating, for example to assert that 0012 is an ancestor of the leaf.
- The earlier runtime failure (`ModuleNotFoundError: No module named 'django'`) comes from the environment. Django imports fine under `uv run`, where the check, lint and test commands ran.
- No company guidelines were found, so none applied.
