# Technical design: Mark bread pages as gluten free

## 1. Overview
Editors can flag a `BreadPage` as gluten free via a yes/no checkbox (default No). The value is editable in the Wagtail page editor, exposed read-only in the Pages API v2 (`/api/v2/pages/`), and shown as a "Gluten free" label in the `.bread-detail__meta` block of the bread detail page when true.

## 2. Architecture changes
Additive only: one new boolean column on `breads_breadpage`, one panel, one API field, one template conditional. No new modules, endpoints, routes, settings or CSS. API v2 is already routed by `path("api/v2/", api_router.urls)` in `bakerydemo/urls.py`, and `PagesAPIViewSet` is registered in `bakerydemo/api.py`; both stay unchanged.

## 3. Files to create or modify
| File | Action | Purpose |
|---|---|---|
| bakerydemo/breads/models.py | MODIFY | Seen in full: `BreadPage` has `content_panels` and `api_fields` lists and no `gluten_free` field. |
| bakerydemo/breads/migrations/0012_breadpage_gluten_free.py | CREATE | AddField migration; latest existing migration is `0011_alter_breadpage_body.py` (read). |
| bakerydemo/templates/breads/bread_page.html | MODIFY | Search hit shows the `.bread-detail__meta` block with Origin/Type/Ingredients; add the label there. |
| bakerydemo/breads/tests/__init__.py | CREATE | No tests package exists in `bakerydemo/breads/` (directory listing); make it a package. |
| bakerydemo/breads/tests/test_gluten_free.py | CREATE | Tests for AC-1..AC-7 (model, editor form, API, page display, migration check). |

### 3b. Candidates to confirm
None. `bakerydemo/breads/wagtail_hooks.py` (listing/filterset) is deliberately untouched: filtering and listing badges are non-goals.

## 4. Implementation plan
1. `models.py`, in `BreadPage`, after `ingredients = ...`, add:
   ```python
   gluten_free = models.BooleanField(
       default=False,
       verbose_name="Gluten free",
       help_text="Tick if this bread is gluten free.",
   )
   ```
2. Add `FieldPanel("gluten_free")` to `BreadPage.content_panels`, directly after `FieldPanel("bread_type")` and before the "Additional Metadata" `MultiFieldPanel`.
3. Add `APIField("gluten_free")` to `BreadPage.api_fields` after `APIField("bread_type")`. Read-only; no serializer needed (a BooleanField serializes to a JSON boolean).
4. Create the migration `0012_breadpage_gluten_free.py` (generate with `uv run python manage.py makemigrations breads -n breadpage_gluten_free`, then verify): dependency `('breads', '0011_alter_breadpage_body')`, single operation `migrations.AddField(model_name='breadpage', name='gluten_free', field=models.BooleanField(default=False, help_text='Tick if this bread is gluten free.', verbose_name='Gluten free'))`. Operations must match the model exactly so `makemigrations --check` is clean (AC-7). No other operations; the `body` StreamField must NOT be altered (if the generator emits an AlterField for `body`, remove it and confirm `makemigrations --check` is still clean).
5. `bread_page.html`: inside `.bread-detail__meta`, after the `bread_type` `{% endif %}` and before `{% with ingredients=... %}`, add:
   ```django
   {% if page.gluten_free %}
       <p class="bread-detail__meta-title">Gluten free</p>
   {% endif %}
   ```
   Decision: the label is the title element alone (`bread-detail__meta-title`), since the value is implicit; add a `<p class="bread-detail__meta-content">Yes</p>` below it so both existing classes are reused as required: `<p class="bread-detail__meta-title">Gluten free</p><p class="bread-detail__meta-content">Yes</p>`. The text "Gluten free" must appear only when true. Keep the template's existing 4-space indentation (djhtml).
6. Do not touch the fixture, `load_initial_data` or `reset_demo`; the DB default fills existing rows and fixture loading omits the field so it takes the default.
7. Tests (see section 8).

## 5. Data model changes
```sql
ALTER TABLE breads_breadpage ADD COLUMN gluten_free bool NOT NULL DEFAULT 0;  -- Django applies the default then drops the DB default
```
Not nullable; default False; additive only.

## 6. API design
No new endpoint. Existing `GET /api/v2/pages/{id}/` (and the list `GET /api/v2/pages/?type=breads.BreadPage&fields=gluten_free`) gains the `gluten_free` field for `BreadPage`. Received by the single default server (http://127.0.0.1:8100); routing is configured in `bakerydemo/urls.py` (`path("api/v2/", api_router.urls)`) and `bakerydemo/api.py`. No browser client call is added.

Request: `GET /api/v2/pages/42/`
Response 200 (excerpt):
```json
{"id": 42, "meta": {"type": "breads.BreadPage"}, "title": "Rye", "gluten_free": true, "origin": null, "bread_type": null}
```
List example: `GET /api/v2/pages/?type=breads.BreadPage&fields=gluten_free` -> `{"meta": {"total_count": 0}, "items": []}` on an empty DB; each item has `"gluten_free": <bool>`.
Auth: public, as the existing endpoint. Write support: none (v2 API is read-only).

## 7. Error handling
No new error paths. A checkbox cannot be invalid (blank = False since BooleanField has `blank=True` implicitly in forms). Existing API errors unchanged (404 `{"message": "not found"}` for unknown page id; 400 for unknown field names, handled by Wagtail).

## 8. Testing strategy
File `bakerydemo/breads/tests/test_gluten_free.py` (Tester), using `wagtail.test.utils.WagtailPageTestCase`/`WagtailTestUtils`, building a `BreadsIndexPage` under the root page and a `Site` pointing at it if none serves the page.
- Model (AC-1, AC-6): `BreadPage(title=..., slug=...)` saved without the field has `gluten_free is False`; `BreadPage._meta.get_field("gluten_free").default is False`.
- Editor form (AC-1, AC-2): build the form class via `BreadPage.get_edit_handler().get_form_class()`; `gluten_free` in `form.fields`; unsubmitted data -> `cleaned_data["gluten_free"] is False`; submitting `gluten_free=on` through the admin add/edit view (login as superuser, POST with action-publish) stores True after `refresh_from_db()`. Also assert `FieldPanel("gluten_free")` is in `content_panels`.
- Page display (AC-3, AC-4): GET `page.url` for a live page with True -> 200 and `assertContains(response, "Gluten free")` plus the text sits inside the `bread-detail__meta` block; with False -> `assertNotContains(response, "Gluten free")`.
- API (AC-5): GET `/api/v2/pages/{id}/` for a live True page -> JSON `gluten_free == true`; False page -> `false`; POST/PUT to it -> 405 (read-only).
- Migration (AC-6, AC-7): `call_command("makemigrations", "--check", "--dry-run")` raises no SystemExit; assert migration `0012_breadpage_gluten_free` depends on `0011_alter_breadpage_body` via `MigrationLoader`.
AC-6 "demo data loads" is additionally covered by the pipeline probe/run of the existing fixture load; no fixture edits.
Runtime probes (sdlc/probes.json): AC-5 list endpoint with `fields=gluten_free`; AC-7/AC-6 are covered by tests and the build gate.

## 9. Environment variables
None added.

## 10. Risks and mitigations
- Migration generator may emit spurious `body` AlterField (as 0008-0011 did): remove it, keep migration additive, verify with `makemigrations --check`.
- Existing fixture lacks the field: model default handles it; verified by not editing fixtures.
- Wording "Gluten free" could appear elsewhere on a page (e.g., body text) in tests: use a fresh page with no such text.

## 11. Guidelines consulted
None found. Queries run via search_restricted: "UX label wording accessibility", "testing migrations database security guidelines", "editor form field help text wording" (all returned no results). recall() returned no archived decisions either.

## 11. Out of scope
Listing filter, listing-card badge, API write support, fixture/`load_initial_data`/`reset_demo` changes, ingredient/allergen logic, new CSS, search indexing of the field.
