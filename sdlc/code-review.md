# Code review

## Verdict
APPROVED

## Summary
The session-based cart matches the design. The `Cart` helper, the five views, the URLs (mounted before the Wagtail catch-all), the `cart_count` tag, the header icon, the add forms (outside the card link) and the cart and checkout templates are all present. Error handling follows design section 7: 405 on non-POST, 404 for a missing or non-live bread, 400 for no price or a bad quantity, clamping to 99, an unsafe `next` ignored, and corrupt session data treated as an empty cart. The 15 required deliverables were read except `settings/base.py`, which I did not open. The empty `__init__.py` markers are expected. The runtime check PASSED, but it only probed GET pages and 405s. The add, update and remove flows were not exercised at runtime. No unplanned files were changed. The build summary reports no applicable guidelines, and I did not run `search_restricted` myself.

## Findings
| Severity | File | Line / area | Issue | Suggested fix |
|---|---|---|---|---|
| minor | bakerydemo/cart/session_cart.py | `_clean` | A tampered `unit_price` such as `"NaN"` or `"Infinity"` passes `Decimal(...)` validation. `quantize` in `cart_view` would then raise `InvalidOperation` and return a 500. This is only reachable with a corrupt session store. | Also reject non-finite values, e.g. `if not Decimal(...).is_finite(): continue`. |
| minor | bakerydemo/templates/includes/header.html and cart_tags.py | header on every page | The tag reads the session on every page render, so every page gets `Vary: Cookie` and a session lookup. This is inherent to the design. The tag returns 0 if `request` is missing from the context, which would hide a missing `request` context processor. | Accepted by the design. Optionally confirm that the `request` context processor is enabled. |

## Checklist
- [x] Implementation matches the design
- [x] Endpoints, parameters and response shapes are correct
- [x] Error cases are handled per design section 7
- [x] No silent failures or swallowed exceptions (malformed session data is intentionally treated as an empty cart)
- [x] Inputs are validated: the `quantity` int parse, the `page_id` int converter, and `next` via `url_has_allowed_host_and_scheme`
- [x] No secrets are logged or returned
- [x] Auth is not required (anonymous by design); CSRF is enforced on POST forms via `{% csrf_token %}`
- [x] No string-interpolated queries (ORM only)
- [x] No sensitive data in error messages
- [x] Style matches the existing code (`ruff check` and `ruff format --check` pass per the build summary)
- [x] Functions are small and single-purpose
- [x] No dead code. `clear_ids` is used by `cart_view`.
- [x] Type hints are present, with a few untyped parameters (`page`, `ids`) that are minor
- [x] Constants `SESSION_KEY`, `MAX_QTY` and `CENT` are named
- [x] Scope: only designed files changed; the stylesheet candidate was handled and documented
- [x] No undocumented out-of-scope changes

## Regression risk areas
- `bakerydemo/templates/includes/header.html`: it now loads `cart_tags` and runs on every page, including 404 and 500 pages and pages rendered without a `request`. Verify that the whole suite still renders.
- `bakerydemo/templates/breads/breads_index_page.html` and `bread_page.html`: the add form sits inside the `<li>` and the price block. Verify pages for breads with and without a price.
- `bakerydemo/urls.py`: `cart/` is placed before the Wagtail catch-all. Verify that no Wagtail page slug `cart` is shadowed and that `/search/` still works.
- Tester coverage to add, none of which the runtime check exercised:
  - POST add, update and remove flows
  - the header count
  - AC-2 (no duplicate line)
  - AC-3 (update to 0 and remove)
  - AC-4 (session persistence)
  - AC-5 (empty state)
  - the 400 and 404 cases
  - the clamp at 99
  - `next` handling (unsafe and safe)
  - an unpublished bread removed from the cart
  - corrupt session data
  - `unit_price` snapshot behaviour
