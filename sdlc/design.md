# Technical design: Always show the gluten-free attribute on bread detail pages

## 1. Overview
The bread detail template currently renders the "Gluten free" title and "Yes" value only when `page.gluten_free` is true. This change renders both always: "Yes" when true, the literal text "false" otherwise (explicit False or the stored default). Display-only change.

## 2. Architecture changes
None at system level. One template edit plus an update to the existing test module, whose current assertions (label absent when false) contradict the new behaviour.

## 3. Files to create or modify
| File | Action | Purpose |
|---|---|---|
| bakerydemo/templates/breads/bread_page.html | MODIFY | Gluten-free title/value wrapped in `{% if page.gluten_free %}` (read in this run, lines 35-38); render unconditionally. |
| bakerydemo/breads/tests/test_gluten_free.py | MODIFY | `GlutenFreeDisplayTest.test_ac4_label_absent_when_false` (read in this run) asserts the old behaviour and must be replaced; add tests for the new behaviour and for the unchanged index page. |

### 3b. Candidates to confirm
None. (The index template was not viewed and is not changed; the AC-4 test only asserts its output does not contain the gluten-free text.)

## 4. Implementation plan
1. In `bread_page.html`, replace the block
   ```django
   {% if page.gluten_free %}
       <p class="bread-detail__meta-title">Gluten free</p>
       <p class="bread-detail__meta-content">Yes</p>
   {% endif %}
   ```
   with
   ```django
   <p class="bread-detail__meta-title">Gluten free</p>
   <p class="bread-detail__meta-content">{% if page.gluten_free %}Yes{% else %}false{% endif %}</p>
   ```
   Keep the 4-space indentation (djhtml) and the position (after `bread_type`, before ingredients). Keep both CSS classes.
2. Tests in `test_gluten_free.py` (`GlutenFreeDisplayTest`):
   - Replace `test_ac4_label_absent_when_false` with a test asserting the plain page response contains the title and `<p class="bread-detail__meta-content">false</p>` (`assertContains(..., html=True)`).
   - Keep `test_ac3_label_shown_inside_meta_block_when_true`, and add an assertion of `<p class="bread-detail__meta-content">Yes</p>`.
   - Add a test for a page created with no `gluten_free` kwarg (default) showing "false".
   - Add a test that the breads index page (`self.index.url`) returns 200 and does not contain "Gluten free".
3. Do not touch models, migrations, admin panels, API fields or fixtures.

## 5. Data model changes
None. No migration; `makemigrations --check` must remain clean.

## 6. API design
No endpoints added or changed. The only client call is the browser GET of the bread detail page, served by the same Django server (default entrypoint) through Wagtail page serving, unchanged. Pages API v2 output is unchanged.

Example: GET `<bread url>` -> 200 HTML containing
`<p class="bread-detail__meta-title">Gluten free</p><p class="bread-detail__meta-content">false</p>`.

## 7. Error handling
No new error paths. Unchanged: missing page -> 404.

## 8. Testing strategy
- AC-1: published page with gluten_free=True -> 200, title "Gluten free" followed by content "Yes".
- AC-2: page with explicit gluten_free=False -> title followed by "false".
- AC-3: page created without the kwarg -> "false".
- AC-4: GET the breads index (`self.index.url`) -> 200 and no "Gluten free" text; index template unchanged.
- Regression: `test_origin_type_ingredients_still_render` and the API tests pass unchanged.
- Run: `env DJANGO_SETTINGS_MODULE=bakerydemo.settings.test uv run python manage.py test`.

## 9. Environment variables
None.

## 10. Risks and mitigations
- The old test would fail: replaced as in section 4.
- Lowercase "false" is intentional per requirements; do not change it to "No".
- A runtime probe on an empty app has no bread pages; detail rendering is covered by Django tests.

## 11. Guidelines consulted
None found. Queries run: "template wording boolean display labels", "testing guidelines accessibility", "UI copy wording yes no values", "security and naming guidelines for templates" (all returned no results).

## 11. Out of scope
Breads index listing, API/JSON output, model default, data backfill, migrations, "No" wording, label change, admin editor field/label/help text.
