# Always show the gluten-free attribute on bread detail pages

### Goal

On the bread detail page, the "Gluten free" attribute is always visible. When gluten_free is true it shows "Yes"; when it is false (explicitly set or never ticked) it shows "false". Visitors see a value for every bread item.

### Scope

- Edit `bakerydemo/templates/breads/bread_page.html`: the block at lines 35-38 (indexed snapshot f0c92774a3) wraps the "Gluten free" title and the "Yes" value in `{% if page.gluten_free %}`. Render the title and value unconditionally.
- Value rendering: "Yes" when `page.gluten_free` is true, "false" otherwise.
- Applies to every BreadPage, including pages never edited in the admin and pages explicitly set to false.

### Constraints

- Display-only change: no model field change, no migration, no data change. `BreadPage.gluten_free` stays a BooleanField with default False.
- Keep the existing `bread-detail__meta-title` and `bread-detail__meta-content` markup classes.
- Do not change the admin editor field or its label/help text.

### Acceptance criteria

- AC-1: Given a bread page with gluten_free set to True, When its detail page is rendered, Then the page shows the "Gluten free" title followed by the value "Yes".
- AC-2: Given a bread page with gluten_free explicitly set to False, When its detail page is rendered, Then the page shows the "Gluten free" title followed by the value "false".
- AC-3: Given a bread page created without touching the gluten-free tick (stored default False), When its detail page is rendered, Then the page shows the "Gluten free" title followed by the value "false".
- AC-4: Given any bread page, When the breads index page is rendered, Then its output is unchanged by this story.

### Non-goals

- Changing the breads index listing, API or JSON output.
- Changing the model default, backfilling data, or adding a migration.
- Changing the false wording to "No" or changing the label from "Gluten free".
