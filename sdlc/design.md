# Technical design: Mark bread pages as gluten free

## 1. Overview
Add a boolean `gluten_free` field (default False) to `BreadPage`. Editors set it in the page editor. The Pages API returns it (read-only). The bread detail page shows a "Gluten free" label in the `.bread-detail__meta` block when it is true. Existing rows get False from the migration default, so the demo fixture and the load/reset commands stay unchanged.

## 2. Architecture changes
No system-level change. One additive column on `breads_breadpage`, one editor panel, one API field, one template conditional.

## 3. Files to create or modify
| File | Action | Purpose |
|---|---|---|
| bakerydemo/breads/models.py | MODIFY | Read in full: `BreadPage` has `content_panels` and `api_fields` lists, and no `gluten_free` field. |
| bakerydemo/breads/migrations/0012_breadpage_gluten_free.py | CREATE | Additive `AddField` migration; depends on `0011_alter_breadpage_body` (present in the file listing). |
| bakerydemo/templates/breads/bread_page.html | MODIFY | Search hit shows the `.bread-detail__meta` block with the Origin/Type/Ingredients conditionals. The label goes in there. |
| bakerydemo/breads/tests/__init__.py | CREATE | The tests package does not exist (search found no tests, and the listing has no tests dir). |
| bakerydemo/breads/tests/test_gluten_free.py | CREATE | Tests for model, editor form, API and page display (AC-1 to AC-7). |

### 3b. Candidates to confirm
None.

## 4. Implementation plan
1. In `BreadPage` (models.py), after `ingredients`, add `gluten_free = models.BooleanField(default=False)`. The default verbose name "gluten free" renders as the label "Gluten free" in the form.
2. Add `FieldPanel("gluten_free")` to `BreadPage.content_panels`, after `FieldPanel("bread_type")` and before the "Additional Metadata" `MultiFieldPanel`.
3. Add `APIField("gluten_free")` to `BreadPage.api_fields`, after `APIField("bread_type")`. It is read-only, like the other fields.
4. Create `0012_breadpage_gluten_free.py`: `dependencies = [("breads", "0011_alter_breadpage_body")]`, with one `migrations.AddField(model_name="breadpage", name="gluten_free", field=models.BooleanField(default=False))`. Do not touch other columns or `body`. The file must match what `makemigrations` would generate, so `makemigrations --check` stays clean (AC-7).
5. In `bread_page.html`, inside `.bread-detail__meta`, after the `{% if page.bread_type %}` block and before `{% with ingredients=... %}`, add:
   ```
   {% if page.gluten_free %}
       <p class="bread-detail__meta-title">Gluten free</p>
       <p class="bread-detail__meta-content">Yes</p>
   {% endif %}
   ```
   It reuses the existing classes, with no new CSS.
6. Write the tests (section 8). Do not edit the fixture, `load_initial_data` or `reset_demo`.

## 5. Data model changes
```sql
ALTER TABLE breads_breadpage ADD COLUMN gluten_free bool NOT NULL DEFAULT false;
```
Django applies this through `AddField` with `default=False`, and existing rows are filled with False. No other change.

## 6. API design
No new endpoint. The existing Wagtail Pages API detail endpoint gains a field. Clients: the Wagtail API is served by the same Django app (default entrypoint, http://127.0.0.1:8100). The route is assumed to be `/api/v2/pages/`, configured in the project URLs. The Coder must confirm this path in the urls module and in the probe.

`GET /api/v2/pages/{id}/` (auth: public, read-only)

Response (excerpt):
```json
{ "id": 7, "title": "Rye bread", "origin": {}, "bread_type": {}, "gluten_free": true }
```
List: `GET /api/v2/pages/?type=breads.BreadPage&fields=gluten_free` returns `gluten_free` per item. The field is not writable through the API.

## 7. Error handling
No new error paths. A form submitted without the checkbox saves False (standard Django checkbox behaviour). An unknown field in `fields=` returns 400 from Wagtail's API; `gluten_free` is now registered, so it no longer does.

## 8. Testing strategy
Tests go in `bakerydemo/breads/tests/test_gluten_free.py`, using `wagtail.test.utils.WagtailPageTestCase` or Django `TestCase`. They build a `BreadsIndexPage` under the site root.
- Model (AC-1): a new `BreadPage` created without the field has `gluten_free is False`.
- Editor form (AC-1, AC-2): the admin add/edit form for `BreadPage` contains a `gluten_free` field labelled "Gluten free". POST without it, then publish, and check False. POST with `gluten_free=on` and `action-publish`, then check True.
- Display (AC-3, AC-4): a live page with True contains "Gluten free" in the response. With False it does not.
- API (AC-5): `GET /api/v2/pages/<id>/` returns `"gluten_free": true`. Also check False for a default page.
- Migration (AC-6, AC-7): `call_command("makemigrations", "--check", "--dry-run")` raises no `SystemExit`. Check that the field default is False. The existing demo-data load is covered by the full test suite and is not edited.

## 9. Environment variables
None.

## 10. Risks and mitigations
- Migration drift: the hand-written file must match the model exactly, so generate it with `makemigrations breads -n breadpage_gluten_free` and check the name and dependency.
- Existing tests or fixtures: the default False keeps them valid.
- The API path is an assumption, so the probe checks it.

## 11. Guidelines consulted
None found. The queries run were: "UX labels accessibility guidelines", "testing and migration guidelines", "wording, naming and error message standards", "security and data migration policy". recall("conventions") also returned nothing.

## 11. Out of scope
Listing filters, listing-card badges, API write support, fixture or `load_initial_data` / `reset_demo` changes, and ingredient-level allergen logic.
