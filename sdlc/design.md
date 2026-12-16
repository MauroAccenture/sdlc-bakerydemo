# Technical design: Gluten-free flag on bread pages

## 1. Overview
Add a boolean `gluten_free` (default False) to `BreadPage`. Editors set it with a checkbox in the Wagtail admin, readers see an indication on the bread detail page when it is True, and API clients receive `gluten_free` in the pages API response.

## 2. Architecture changes
No system-level change. One model field, one panel, one API field, one template block and one schema migration, all following the existing BreadPage patterns.

## 3. Files to create or modify
| File | Action | Purpose |
|---|---|---|
| bakerydemo/breads/models.py | MODIFY | Add `gluten_free = models.BooleanField(default=False)` to `BreadPage`; add `FieldPanel("gluten_free")` to `BreadPage.content_panels`; add `APIField("gluten_free")` to `BreadPage.api_fields` (file read in this run; none of these exist yet). |
| bakerydemo/breads/migrations/0012_breadpage_gluten_free.py | CREATE | AddField migration, depends on `("breads", "0011_alter_breadpage_body")` (latest migration per directory listing). |
| bakerydemo/templates/breads/bread_page.html | MODIFY | Show the gluten-free indication in the `bread-detail__meta` block (file read; it currently shows Origin, Type, Ingredients only). |
| bakerydemo/breads/test_gluten_free.py | CREATE | Tests for AC-1 to AC-5 (no existing breads tests were found by search). |

### 3b. Candidates to confirm
None.

## 4. Implementation plan
1. In `BreadPage` add, after `ingredients`: `gluten_free = models.BooleanField(default=False, help_text="Tick if this bread is gluten free")`.
2. In `content_panels`, add `FieldPanel("gluten_free")` directly after `FieldPanel("bread_type")` (before the Additional Metadata MultiFieldPanel).
3. In `api_fields`, add `APIField("gluten_free")` after `APIField("ingredients")`.
4. Generate the migration with `uv run python manage.py makemigrations breads -n breadpage_gluten_free`. Expected content: one `migrations.AddField(model_name="breadpage", name="gluten_free", field=models.BooleanField(default=False, help_text=...))`. Existing rows get False from the default; no data migration is needed. `makemigrations --check` must pass afterwards.
5. In `bread_page.html`, inside `<div class="bread-detail__meta">`, after the Type block and before the ingredients `{% with %}`, add:
   ```
   {% if page.gluten_free %}
       <p class="bread-detail__meta-title">Dietary</p>
       <p class="bread-detail__meta-content">Gluten free</p>
   {% endif %}
   ```
   Nothing is rendered when False (AC-3). Reuse the existing CSS classes; no CSS change.

## 5. Data model changes
`breads_breadpage.gluten_free boolean NOT NULL DEFAULT false` (Django applies the default to existing rows; no other column is altered).

## 6. API design
No new endpoint. The existing pages API detail/list response for `breads.BreadPage` gains one field.
- Request: `GET /api/v2/pages/?type=breads.BreadPage&fields=gluten_free` (path assumed from the standard Wagtail API router; the Coder confirms the mount point in the project URLconf). Auth: same as existing (public read).
- Response example: `{"meta": {"total_count": 1}, "items": [{"id": 12, "meta": {...}, "title": "Baguette", "gluten_free": false}]}`
- Detail: `GET /api/v2/pages/12/` includes `"gluten_free": true` (boolean).
Client call routing: the API client calls the same Django server (default entrypoint); routing is the existing Wagtail API URL configuration, unchanged.

## 7. Error handling
No new error cases. Checkbox input is a BooleanField, so no validation error is possible. Requesting an unknown field via `fields=` returns the existing Wagtail 400, unchanged.

## 8. Testing strategy
Tests in `bakerydemo/breads/test_gluten_free.py` (Django TestCase, creating a BreadsIndexPage and BreadPage under the Wagtail root):
- AC-1: `BreadPage.get_edit_handler().get_form_class()` has `gluten_free` in base_fields; admin edit view GET as superuser contains `name="gluten_free"`; POSTing the form with it checked saves True.
- AC-2: a live BreadPage with `gluten_free=True`, GET its URL, response contains "Gluten free".
- AC-3: with `gluten_free=False`, response does not contain "Gluten free".
- AC-4: GET the pages API detail for a True page, JSON `gluten_free is True`; for a default page, `False`.
- AC-5: a newly created BreadPage without specifying the field has `gluten_free is False`; the build gate `makemigrations --check` confirms the migration matches the model; the migration is a single AddField with default False.

## 9. Environment variables
None.

## 10. Risks and mitigations
- Migration on a large table: AddField with a constant default is cheap on supported DBs.
- API path assumption: the probe verifies the URL against the running app.
- Old revisions lack the field: Wagtail loads missing keys with the model default (False).

## 11. Guidelines consulted
None found. Queries run: "UX guidelines labels and badges on pages", "testing, accessibility, API and migration rules", "wording, accessibility and naming conventions". recall() returned no prior decisions.

## 11. Out of scope
Filtering or search by gluten-free, ingredient or bread_type changes, badges on listing pages or the homepage, CSS changes.
