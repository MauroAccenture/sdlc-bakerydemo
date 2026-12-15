# Technical design: Add prices to bread products

## 1. Overview
Add an optional, non-negative EUR price (decimal) to `BreadPage`. Editors set it in the Wagtail admin. A data migration gives every existing bread page without a price a random price between 2.00 and 15.00. The price is shown on the bread detail page and on the cards of the breads listing.

## 2. Architecture changes
- New nullable `DecimalField` `price` on `BreadPage`. NULL means "no price set". This lets the data migration tell unset pages apart from pages an admin has priced, which makes it idempotent and non-destructive.
- Two migrations: a schema migration (AddField) and a separate data migration (RunPython).
- The shared card template `listing-card.html` is also used by other index pages (for example people). The price is rendered only when the caller passes `show_price=True`, and only the breads index does so.
- The price is exposed in the Pages API through `APIField("price")`. DRF serialises decimals as strings, for example `"4.50"`.

## 3. Files to create or modify
| File | Action | Purpose |
|---|---|---|
| bakerydemo/breads/models.py | MODIFY | Add `price` field, `FieldPanel("price")` in `content_panels` and `APIField("price")` (seen: `BreadPage` has no price). |
| bakerydemo/breads/migrations/0013_breadpage_price.py | CREATE | Schema migration, depends on `0012_breadpage_gluten_free`. |
| bakerydemo/breads/migrations/0014_set_demo_bread_prices.py | CREATE | Data migration: random prices for pages where price is NULL. |
| bakerydemo/templates/breads/bread_page.html | MODIFY | Add a Price entry in the `bread-detail__meta` block (seen). |
| bakerydemo/templates/includes/card/listing-card.html | MODIFY | Add an optional price line, guarded by `show_price` (seen; shared with other index pages). |
| bakerydemo/templates/breads/breads_index_page.html | MODIFY | Pass `show_price=True` in the include (seen). |
| bakerydemo/breads/tests/test_price.py | CREATE | Tests for AC-1 to AC-5. |

### 3b. Candidates to confirm
- `bakerydemo/base/fixtures/bakerydemo.json` (or the fixture used by `load_initial_data`). Search for the pattern `"model": "breads.breadpage"`. The runtime check runs `migrate` and then `load_initial_data`, so fixture pages are loaded after the data migration and will have NULL price. If the fixture contains breadpage entries, the Coder adds `"price": "<value between 2.00 and 15.00>"` to each one. Otherwise nothing changes. This file is not in deliverables.json.

## 4. Implementation plan
1. In `models.py`, add `from decimal import Decimal` and `from django.core.validators import MinValueValidator`. Add this field to `BreadPage`, after `gluten_free`:
   ```python
   price = models.DecimalField(
       max_digits=6, decimal_places=2, null=True, blank=True,
       validators=[MinValueValidator(Decimal("0.00"))],
       verbose_name="Price (EUR)",
       help_text="Price in euros, for example 4.50. Must not be negative.",
   )
   ```
   Add `FieldPanel("price")` after `FieldPanel("gluten_free")` in `content_panels`. Add `APIField("price")` after `APIField("gluten_free")`.
2. Create `0013_breadpage_price.py` with an `AddField` operation that matches the model exactly. Generate it with `makemigrations breads -n breadpage_price`. Remove any spurious `body` AlterField, as earlier runs did. Then run `makemigrations --check`.
3. Create `0014_set_demo_bread_prices.py`, depending on `("breads", "0013_breadpage_price")`:
   ```python
   def set_prices(apps, schema_editor):
       BreadPage = apps.get_model("breads", "BreadPage")
       for pk in BreadPage.objects.filter(price__isnull=True).values_list("pk", flat=True):
           cents = random.randint(200, 1500)
           price = (Decimal(cents) / Decimal(100)).quantize(Decimal("0.01"))
           BreadPage.objects.filter(pk=pk, price__isnull=True).update(price=price)
   ```
   - `RunPython(set_prices, migrations.RunPython.noop)`.
   - Idempotent: only rows with NULL are touched, and the `update` filter repeats the NULL check.
   - Reversible: the reverse is a no-op, so an admin-set price is never overwritten or cleared. The AddField in 0013 removes the column when 0013 is reversed.
   - No floats: use `Decimal` built from integer cents.
   - Use `.update()` so no new revisions or signals are created.
4. `bread_page.html`: after the gluten-free block add:
   ```
   {% if page.price is not None %}
       <p class="bread-detail__meta-title">Price</p>
       <p class="bread-detail__meta-content">&euro;{{ page.price|floatformat:2 }}</p>
   {% endif %}
   ```
5. `listing-card.html`: after the `{% if page.origin or page.bread_type %}...{% endif %}` block, inside `listing-card__contents`, add:
   ```
   {% if show_price and page.price is not None %}
       <p class="listing-card__price">&euro;{{ page.price|floatformat:2 }}</p>
   {% endif %}
   ```
6. `breads_index_page.html`: change the include to `with page=bread h2=True show_price=True`.
7. Do not edit existing migrations. Run `ruff format` and `ruff check`.

## 5. Data model changes
```
ALTER TABLE breads_breadpage ADD COLUMN price numeric(6,2) NULL;
```
Wagtail generates the migration. Range: 0.00 to 9999.99. The non-negative rule is enforced by `MinValueValidator` in forms and `full_clean`. It is not a DB check constraint.

## 6. API design
No new endpoints and no client-side calls. The breads listing is served by the existing Django page route (default entrypoint, server-side rendered).
- Pages API detail (`/api/v2/pages/<id>/`) gains `"price": "4.50"`, or `null` when unset.
- Admin edit form (existing view) gains the Price (EUR) field.
- Listing page example: the card contains `<p class="listing-card__price">€4.50</p>`.

## 7. Error handling
- Negative price in the admin: the form re-renders with the message "Ensure this value is greater than or equal to 0.00." and the page is not saved. Wagtail shows its usual "could not be saved" banner (HTTP 200 on the form re-render).
- Non-numeric input: the Django message "Enter a number."
- More than 4 integer digits or more than 2 decimals: the standard DecimalField messages.
- Empty price: allowed (NULL). Templates hide the price.
- Migration: no error path. If no pages exist, nothing happens.

## 8. Testing strategy
File `bakerydemo/breads/tests/test_price.py`, modelled on `test_gluten_free.py`:
- AC-1: the form class contains `price`. Saving a page with `Decimal("4.50")` stores it. The detail page contains "€4.50" and "Price".
- AC-1: the field is a `DecimalField` with `decimal_places=2`, not a `FloatField`.
- AC-2: load the data migration module with `importlib.import_module("bakerydemo.breads.migrations.0014_set_demo_bread_prices")` and call `set_prices(django.apps.apps, None)` on pages with a NULL price. Assert each price is between 2.00 and 15.00 and has 2 decimal places.
- AC-3: set a page price to 9.99 and run `set_prices` twice. The price is still 9.99. The reverse function is `migrations.RunPython.noop`, so it leaves 9.99 unchanged.
- AC-4: `page.full_clean()` with `price=Decimal("-1")` raises `ValidationError` on `price`. A POST to the admin edit view with price `-1` re-renders the form with an error and stores nothing.
- AC-5: GET the breads index. Each card shows its price. A bread with a NULL price shows no price element.
- Regression: another index page that uses `listing-card.html` does not show a price. `makemigrations --check` reports no changes.
- Probe (AC-5): GET `/breads/` returns 200. This depends on the demo fixture having a breads index at `/breads/`, which I have not verified. If it is missing, the Coder adjusts the path.

## 9. Environment variables
None.

## 10. Risks and mitigations
- Wagtail drafts and revisions: an existing page whose latest revision was created before this change has no `price` in its revision JSON. The admin edit form therefore shows an empty price, and publishing it without entering one would reset the live price to NULL. Mitigation: documented here. Editors enter the price, or the page is re-saved. A revision backfill is out of scope.
- Demo data loaded after migrations (see 3b) has no prices unless the fixture is updated.
- The migration generator may emit a spurious `body` AlterField. Remove it and run `makemigrations --check`.
- The shared card template: guarded by `show_price` so other pages are unchanged.
- Random prices are not reproducible. Tests assert only the range and the format.

## 11. Guidelines consulted
None found. Queries run: "price display currency formatting", "database migration guidelines testing", "UI wording accessibility templates", "security validation admin input". All returned no results. Conventions were taken from previous runs and the code instead (additive migration, test layout of `test_gluten_free.py`).

## 11. Out of scope
Currency conversion, tax, discounts, promotions, variants or sizes with different prices, the cart itself, revision backfill, and DB-level check constraints.
