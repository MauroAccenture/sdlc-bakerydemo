# Technical design: Mark bread pages as gluten free

## 1. Overview
Add a boolean `gluten_free` (default False) to `BreadPage`. Editors set it in the page editor, the Pages API returns it (read-only), and the bread detail page shows a "Gluten free" label in the `.bread-detail__meta` block when it is true. The change is additive: no fixture, command or CSS changes.

## 2. Architecture changes
None at system level. One new column on `breads_breadpage`, one editor panel, one API field, one template block.

## 3. Files to create or modify
| File | Action | Purpose |
|---|---|---|
| bakerydemo/breads/models.py | MODIFY | `BreadPage` (read in full) has no `gluten_free`; add the field, the `FieldPanel` and the `APIField`. |
| bakerydemo/breads/migrations/0012_breadpage_gluten_free.py | CREATE | Additive `AddField` migration, depends on `("breads", "0011_alter_breadpage_body")` (0011 is in the migrations listing). |
| bakerydemo/templates/breads/bread_page.html | MODIFY | Meta block (search hit lines 28-57) shows Origin/Type/Ingredients only; add the conditional label. |
| bakerydemo/breads/tests/__init__.py | CREATE | The breads app has no tests package (listing and search found none). |
| bakerydemo/breads/tests/test_gluten_free.py | CREATE | Tests for AC-1 to AC-7 (model, editor form, API, page display, migration check). |

### 3b. Candidates to confirm
None.

## 4. Implementation plan
1. In `BreadPage` add, after `ingredients`:
   `gluten_free = models.BooleanField(default=False, help_text="Tick if this bread is gluten free.")`
   An unticked checkbox saves False (AC-1).
2. In `BreadPage.content_panels` add `FieldPanel("gluten_free")` right after `FieldPanel("bread_type")`, before the "Additional Metadata" MultiFieldPanel.
3. In `BreadPage.api_fields` add `APIField("gluten_free")` after `APIField("bread_type")`. No writable serializer (read-only like `origin`/`bread_type`).
4. Migration `0012_breadpage_gluten_free.py`: one `migrations.AddField(model_name="breadpage", name="gluten_free", field=models.BooleanField(default=False, help_text="Tick if this bread is gluten free."))`. Do not touch `body` or other columns. Generate it with `makemigrations breads -n breadpage_gluten_free`, verify the name and dependency; help_text must match the model exactly so `makemigrations --check` is clean (AC-7).
5. Template: after the `{% if page.bread_type %}...{% endif %}` block and before `{% with ingredients=page.ordered_ingredients %}` add:
```
{% if page.gluten_free %}
    <p class="bread-detail__meta-title">Gluten free</p>
    <p class="bread-detail__meta-content">Yes</p>
{% endif %}
```
   Only existing classes; the text "Gluten free" appears only inside this conditional.
6. Tests: Django `TestCase`/`WagtailPageTestCase`, run with `manage.py test`. Build a `BreadsIndexPage` under the site root page, then `BreadPage` children via `add_child`.

## 5. Data model changes
```sql
ALTER TABLE breads_breadpage ADD COLUMN gluten_free bool NOT NULL DEFAULT false;
```
Django applies the default to existing rows; they become False (AC-6).

## 6. API design
No new endpoint. The existing Pages API detail `GET /api/v2/pages/{id}/` for a live BreadPage now includes the field. Clients call the single default server (Django); the `/api/v2/` routing is the standard Wagtail API router in the project urls (assumed; the Coder confirms the path by searching `api/v2` and the router namespace before writing tests).

Request: `GET /api/v2/pages/42/`
Response (excerpt): `{"id": 42, "title": "Rye", "gluten_free": true}`

List: `GET /api/v2/pages/?type=breads.BreadPage&fields=gluten_free` returns each item with `"gluten_free": true|false`.
Auth: public read. Writes: not supported.

## 7. Error handling
No new error paths. Unknown page id -> 404 `{"message": "not found"}` (Wagtail API default). The boolean field cannot fail form validation.

## 8. Testing strategy
In `bakerydemo/breads/tests/test_gluten_free.py`:
- AC-1: a new `BreadPage` defaults to False; post the admin add form without `gluten_free` and assert stored False.
- AC-2: log in as superuser, POST the edit form with `gluten_free=on` and `action-publish`; the reloaded page has True and is live.
- AC-3: live page with True, GET `page.url` -> 200 and response contains `<p class="bread-detail__meta-title">Gluten free</p>`.
- AC-4: live page with False, response does not contain that markup.
- AC-5: GET the Pages API detail for a live True page -> JSON `gluten_free` is true; False variant is false; POST/PATCH is not allowed (405).
- AC-6: use `MigrationExecutor` in a `TransactionTestCase`: migrate to 0011, insert a bread, migrate to 0012, assert False.
- AC-7: `call_command("makemigrations", "--check", "--dry-run")` does not raise `SystemExit`.
- Form: `BreadPage.get_edit_handler().get_form_class()` has a `gluten_free` BooleanField with `required=False`.

## 9. Environment variables
None.

## 10. Risks and mitigations
- help_text mismatch between model and migration breaks AC-7: generate with makemigrations and run `--check`.
- "Gluten free" text elsewhere on the page could make the AC-4 test flaky: assert on the meta-title markup.
- API path/namespace not verified: Coder confirms the route before writing tests; the probe uses `/api/v2/pages/`.

## 11. Guidelines consulted
None found. Queries run: "UX labels wording accessibility", "testing and migration guidelines", "database migration policy", "API fields and editor form conventions" (all empty). recall() returned no prior decisions.

## 11. Out of scope
Listing filter, listing-card badge, API write support, fixture / `load_initial_data` / `reset_demo` changes, ingredient-level allergen logic, new CSS.
