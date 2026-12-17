# Code review

## Verdict
REJECTED

## Summary
The model field, the `APIField`, migration 0012 and the template block match the design. The `FieldPanel("gluten_free")` is missing from `BreadPage.content_panels`, although the build summary says it was added. Wagtail builds the edit form from the panels, so editors have no checkbox and cannot set the flag. That breaks AC-1 and, in practice, AC-2 and AC-4. The runtime check passed, but its probes only cover the API field and the unknown-field error. They do not exercise the edit form.

## Findings
| Severity | File | Line / area | Issue | Suggested fix |
|---|---|---|---|---|
| major | app/bakerydemo/breads/models.py | `BreadPage.content_panels` | There is no `FieldPanel("gluten_free")`. The list is introduction, image, body, origin, bread_type, then the "Additional Metadata" MultiFieldPanel. This violates AC-1 and design step 2. The build summary claims the panel was added, but the file does not contain it. | Add `FieldPanel("gluten_free")` after `FieldPanel("bread_type")` and before the `MultiFieldPanel`. |
| nit | app/bakerydemo/breads/migrations/0012_breadpage_gluten_free.py | quote style | The file uses single quotes, which is Django's generated output. The build summary says `ruff format --check` passed, so the project probably excludes migrations. | None. |

## Checklist
- [ ] Implementation matches the design exactly (panel missing)
- [x] Endpoints, parameters and response shapes are correct (`APIField` added)
- [x] Error cases are handled as in design section 7 (no new error paths)
- [x] No silent failures or swallowed exceptions
- [x] Inputs are validated (a boolean checkbox, with no free-form input)
- [x] No secrets are logged or returned
- [x] Authorization is unchanged (Wagtail admin and public API)
- [x] No string-interpolated queries
- [x] Style matches the codebase
- [x] No dead code
- [x] Magic strings: none beyond the label text
- [x] Scope: only the files in the design were changed, with no unplanned changes
- [x] Guidelines: `search_restricted` returned nothing

## Regression risk areas
- bakerydemo/breads/models.py: the panel must be added. The Tester should check that the edit form renders an unchecked `gluten_free` checkbox and that ticking it and saving persists the value.
- bakerydemo/templates/breads/bread_page.html: the label shows when the flag is True and is absent when it is False. Ingredients and the other meta blocks must still render.
- API `/api/v2/pages/{id}/` and the list with `fields=gluten_free`: the value must be true or false as appropriate.
- Migration 0012: pre-existing pages must load with `gluten_free` False. The migration must be reversible.
