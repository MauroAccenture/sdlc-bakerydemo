# Build summary

## Summary
Implemented a session-based cart as the model-less `bakerydemo.cart` app: a `Cart` session helper, cart/add/update/remove/checkout views (POST/redirect/GET, CSRF-protected, safe `next` handling), URLs under `cart/` mounted before the Wagtail catch-all, a `cart_count` template tag, a header cart icon with count, add-to-cart forms on the bread page and breads listing (outside the card link), a cart page with empty state, and a placeholder checkout page. No migrations are needed.

## Files changed
| File | Action | Description |
|---|---|---|
| bakerydemo/cart/__init__.py | create | package |
| bakerydemo/cart/apps.py | create | CartConfig (label `cart`) |
| bakerydemo/cart/session_cart.py | create | Cart helper over session; sanitises malformed data, max qty 99, price snapshot |
| bakerydemo/cart/views.py | create | cart, add, update, remove, checkout views with error handling per design |
| bakerydemo/cart/urls.py | create | URL patterns, app_name `cart` |
| bakerydemo/cart/templatetags/__init__.py | create | package |
| bakerydemo/cart/templatetags/cart_tags.py | create | `cart_count` simple tag |
| bakerydemo/settings/base.py | modify | added `bakerydemo.cart` to INSTALLED_APPS |
| bakerydemo/urls.py | modify | `path("cart/", include("bakerydemo.cart.urls"))` before wagtail catch-all |
| bakerydemo/templates/includes/header.html | modify | load cart_tags, cart icon link with count |
| bakerydemo/templates/includes/add_to_cart_form.html | create | reusable add form |
| bakerydemo/templates/breads/bread_page.html | modify | add form under price |
| bakerydemo/templates/breads/breads_index_page.html | modify | add form after each priced card |
| bakerydemo/templates/cart/cart_page.html | create | cart page and empty state |
| bakerydemo/templates/cart/checkout.html | create | placeholder checkout |

## Files not changed
- Stylesheet (design 3b): `navigation__theme-toggle` only appears in the compiled `bakerydemo/static/css/main.css`; no source stylesheet found, so no custom CSS was shipped.
- Test files (`bakerydemo/cart/tests/*`): belong to the Tester agent.

## Unplanned file changes
None.

## New dependencies added
None.

## New environment variables required
None.

## Assumptions made
- Without a source SCSS, no custom CSS was added.
- Guidelines: search_restricted returned no results; none applied.
- Verification: `ruff check`, `ruff format --check`, `manage.py check` and `makemigrations --check` all passed. No targeted tests were run because the cart tests are written by the Tester.
