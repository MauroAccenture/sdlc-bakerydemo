# Technical design: Mark bread pages as gluten free

## 1. Overview
Add a yes/no `gluten_free` flag (default False) to `BreadPage`. Editors set it in the page editor. The Pages API returns it (read-only). The bread detail page shows a "Gluten free" label in the `.bread-detail__meta` block when it is true. Existing data is unchanged: the migration default fills existing rows with False.

## 2. Architecture changes
None at system level. One additive column on `breads_breadpage`, one editor panel, one API field and one template conditional. No new dependency, endpoint or CSS.

## 3. Files to create or modify
| File | Action | Purpose |
|---|---|---|
| bakerydemo/breads/models.py | MODIFY | `BreadPage` (read in full) has no `gluten_free`; add field, `FieldPanel`, `APIField`. |
| bakerydemo/breads/migrations/0012_breadpage_gluten_free.py | CREATE | Additive `AddField`; depends on `0011_alter_breadpage_body` (latest per directory listing). |
| bakerydemo/templates/breads/bread_page.html | MODIFY | Render the label inside `.bread-detail__meta` (search hit shows the block with Origin/Type/Ingredients). |
| bakerydemo/breads/tests/__init__.py | CREATE | Package marker. The tests directory does not exist (not in the breads file listing). |
| bakerydemo/breads/tests/test_gluten_free.py | CREATE | Tests for AC-1 to AC-7 (see section 8). |

### 3b. Candidates to confirm
None. The fixture and `load_initial_data`/`reset_demo` are deliberately untouched.

## 4. Implementation plan
1. `models.py`, in `BreadPage`, after `ingredients = ...`, add `gluten_free = models.BooleanField(default=False)`. Do not add `help_text` or `verbose_name`, so the migration stays minimal. The editor label is the Django default, "Gluten free".
2. In `BreadPage.content_panels`, insert `FieldPanel("gluten_free")` after `FieldPanel("bread_type")` and before the `MultiFieldPanel`.
3. In `BreadPage.api_fields`, add `APIField("gluten_free")` after `APIField("bread_type")`. Read-only, like `origin` and `bread_type`.
4. Create `bakerydemo/breads/migrations/0012_breadpage_gluten_free.py`:
```python
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("breads", "0011_alter_breadpage_body")]
    operations = [
        migrations.AddField(
            model_name="breadpage",
            name="gluten_free",
            field=models.BooleanField(default=False),
        ),
    ]
```
   It must match the model exactly so `makemigrations --check` reports no changes. No `AlterField` and nothing on `body`.
5. `bread_page.html`: after the `{% if page.bread_type %}...{% endif %}` block and before `{% with ingredients=page.ordered_ingredients %}`, add:
```
{% if page.gluten_free %}
    <p class="bread-detail__meta-title">Gluten free</p>
    <p class="bread-detail__meta-content">Yes</p>
{% endif %}
```
   Use only the existing classes and the file's 4-space indentation.
6. Write the tests (section 8). Code must pass `ruff check` and `ruff format --check`.

## 5. Data model changes
```sql
ALTER TABLE breads_breadpage ADD COLUMN gluten_free bool NOT NULL DEFAULT false;
```
Django applies this through `AddField` with `default=False`, which backfills existing rows with False.

## 6. API design
No new endpoint. The existing Pages API now includes the field.
- Routing: `path("api/v2/", api_router.urls)` in `bakerydemo/urls.py`; the `pages` endpoint is registered in `bakerydemo/api.py`. Clients call the default server and no routing change is needed.
- `GET /api/v2/pages/{id}/` (public, as existing). Response excerpt: `{"id": 12, "meta": {"type": "breads.BreadPage"}, "title": "Rye", "gluten_free": true, "origin": null, "bread_type": null}`
- The listing also exposes it on request: `GET /api/v2/pages/?type=breads.BreadPage&fields=gluten_free` returns `{"meta": {"total_count": 1}, "items": [{"id": 12, "title": "Rye", "gluten_free": true}]}`.
- No write support.

## 7. Error handling
No new error paths. The form field is a checkbox, so an unchecked box means False. Unchanged existing behaviour: 404 for an unknown page id on the API, 400 for an unknown `fields` name (`{"message": "unknown fields: ..."}`).

## 8. Testing strategy
`bakerydemo/breads/tests/test_gluten_free.py`, using `WagtailPageTestCase` (the pattern used in `base/tests`). In `setUpTestData`, create a `BreadsIndexPage` under the site root or home page, and a `BreadPage`.
- AC-1: a new `BreadPage` created without the value has `gluten_free is False`. POST to the add view (`wagtailadmin_pages:add`, app `breads`, model `breadpage`) without the field, reload the page and assert False.
- AC-2: GET the edit form and assert the `gluten_free` field is present. POST an edit with `gluten_free=on` and `action-publish`, then `refresh_from_db()` and assert True.
- AC-3: a live page with True: `GET page.url` returns 200 and contains "Gluten free".
- AC-4: a live page with False: 200 and no "Gluten free" in the content.
- AC-5: `GET reverse("wagtailapi:pages:detail", args=[page.pk])` returns 200 and JSON `gluten_free is True`; a default page returns False.
- AC-6: use `MigrationExecutor` to migrate `breads` back to `0011`, create a row, migrate to `0012`, and assert `gluten_free is False`. Also assert `load_initial_data` is unchanged (no edits to it).
- AC-7: `call_command("makemigrations", "--check", "--dry-run")` does not raise `SystemExit`.

## 9. Environment variables
None.

## 10. Risks and mitigations
- A mismatch between model and migration would break `makemigrations --check`. The field definition is identical in both (`BooleanField(default=False)`, no extras).
- The fixture has no value for the field. The model default and migration default cover it.
- The label wording is open. The intent requires "Gluten free" in the meta block, so the design uses it as the title with "Yes" as the content.

## 11. Guidelines consulted
None found. Queries run: "UX labels guidelines", "testing and migrations rules", "accessibility wording labels editor fields", "database migration policy". All returned no results. Project memory (recall "conventions") was also empty.

## 11. Out of scope
Listing filter, listing-card badge, API write support, fixture or `load_initial_data`/`reset_demo` changes, ingredient-level allergen logic, new CSS.
