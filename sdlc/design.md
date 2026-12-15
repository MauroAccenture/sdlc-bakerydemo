# Technical design: Session-based shopping cart with add-to-cart buttons and header cart icon

## 1. Overview
Anonymous visitors can add breads to a cart held in the Django session (`request.session["cart"]`). No database model is added. Features: "Add to cart" buttons (bread page, each card on the breads listing), a header cart icon with the total item count linking to the cart page, and a cart page with quantity change, remove, totals and a checkout button.
All mutations are plain HTML form POSTs (CSRF-protected, no JavaScript needed) followed by a redirect (POST/redirect/GET).

## 2. Architecture changes
- New Django app `bakerydemo.cart` (no models, so no migrations): session helper, views, URLs, template tag.
- Registered in `INSTALLED_APPS` (`settings/base.py`, seen). `SessionMiddleware`, `CsrfViewMiddleware` and `django.contrib.sessions` are already enabled (seen); no session setting is changed. Django's default cookie age (2 weeks, not expire-at-browser-close) gives AC-4.
- URLs are mounted in `bakerydemo/urls.py` before the Wagtail catch-all `path("", include(wagtail_urls))` (seen), under `cart/`.
- The add form is NOT put in the shared `includes/card/listing-card.html`: the whole card is one `<a>`, and a form inside a link is invalid HTML; the card is also shared with other pages. The form is rendered in `breads_index_page.html` right after the card include, inside each `<li>`.

## 3. Files to create or modify
| File | Action | Purpose |
|---|---|---|
| bakerydemo/cart/__init__.py | CREATE | package |
| bakerydemo/cart/apps.py | CREATE | `CartConfig`, name `bakerydemo.cart`, label `cart` |
| bakerydemo/cart/session_cart.py | CREATE | `Cart` helper wrapping the session |
| bakerydemo/cart/views.py | CREATE | cart, add, update, remove, checkout views |
| bakerydemo/cart/urls.py | CREATE | URL patterns, `app_name = "cart"` |
| bakerydemo/cart/templatetags/__init__.py | CREATE | package |
| bakerydemo/cart/templatetags/cart_tags.py | CREATE | `cart_count` simple tag (takes context) |
| bakerydemo/cart/tests/__init__.py | CREATE | package |
| bakerydemo/cart/tests/test_cart.py | CREATE | tests for AC-1..AC-5 and error cases |
| bakerydemo/settings/base.py | MODIFY | add `"bakerydemo.cart"` to INSTALLED_APPS (list seen) |
| bakerydemo/urls.py | MODIFY | add `path("cart/", include("bakerydemo.cart.urls"))` to the first `urlpatterns` list (seen) |
| bakerydemo/templates/includes/header.html | MODIFY | cart icon link top right, with count (file read) |
| bakerydemo/templates/includes/add_to_cart_form.html | CREATE | reusable POST form with button |
| bakerydemo/templates/breads/bread_page.html | MODIFY | include add form in the meta column under the price (file read) |
| bakerydemo/templates/breads/breads_index_page.html | MODIFY | include add form after each card (file read) |
| bakerydemo/templates/cart/cart_page.html | CREATE | cart page, empty state |
| bakerydemo/templates/cart/checkout.html | CREATE | placeholder checkout page |

### 3b. Candidates to confirm
- Stylesheet source for header/cart styling: the SCSS dir is not at `bakerydemo/static/sass` (not found). Search for `navigation__theme-toggle` in `bakerydemo/static_src` or `bakerydemo/static`; if found in a source stylesheet, add small styles for `.navigation__cart`, `.cart-table`, `.add-to-cart`. If not found, ship without custom CSS.

## 4. Implementation plan
1. `session_cart.py`: `SESSION_KEY = "cart"`, `MAX_QTY = 99`. Stored shape (JSON-serializable): `{"<page_id>": {"quantity": int, "unit_price": "4.50"}}` (price as string, Decimal-safe). `class Cart(request)`: `add(page)` (qty+1, capped at 99; price snapshot is taken only when the line is first created, unchanged on later adds), `set_quantity(page_id, qty)` (qty <= 0 removes), `remove(page_id)`, `count()` = sum of quantities (session only, no DB), `clear_ids(ids)`. Every mutation sets `session.modified = True`. Malformed session data is treated as an empty cart.
2. `views.py`:
   - `cart_view` GET: read the lines, load `BreadPage.objects.live().filter(pk__in=ids)` (one query); lines whose page is gone/unpublished are removed from the session. Build line list `{page, quantity, unit_price, line_total}` and `grand_total` (Decimal, quantized to 0.01). Render `cart/cart_page.html`. Lines keep insertion order.
   - `add_view` (`@require_POST`) `<int:page_id>`: get live BreadPage or 404; if `price is None` return 400; `cart.add(page)`; redirect to the safe `next`.
   - `update_view` (`@require_POST`): `quantity` form field parsed as int; invalid -> 400; if the line is absent -> 404; `<=0` removes; `>99` becomes 99; redirect to `cart:cart`.
   - `remove_view` (`@require_POST`): remove the line (missing line is ignored); redirect to `cart:cart`.
   - `checkout_view` GET: render placeholder `cart/checkout.html` ("Checkout is not available yet"). Real checkout is out of scope.
   - Redirect target: POST `next` if `url_has_allowed_host_and_scheme(next, allowed_hosts={request.get_host()}, require_https=request.is_secure())`, else `reverse("cart:cart")`.
3. `urls.py` (`app_name="cart"`): `""` name `cart`; `add/<int:page_id>/` name `add`; `update/<int:page_id>/` name `update`; `remove/<int:page_id>/` name `remove`; `checkout/` name `checkout`.
4. `cart_tags.py`: `@register.simple_tag(takes_context=True) def cart_count(context)` returns `Cart(context["request"]).count()`; returns 0 if there is no request.
5. `add_to_cart_form.html` (params `page`, `request` from context): `<form method="post" action="{% url 'cart:add' page.pk %}" class="add-to-cart">{% csrf_token %}<input type="hidden" name="next" value="{{ request.get_full_path }}"><button type="submit" class="button add-to-cart__button" aria-label="Add {{ page.title }} to cart">Add to cart</button></form>`. Only included when `page.price is not None` (callers guard).
6. `header.html`: `{% load cart_tags %}` and `{% cart_count as cart_item_count %}`. After the theme-toggle button, add `<a href="{% url 'cart:cart' %}" class="navigation__cart" aria-label="Shopping cart, {{ cart_item_count }} item{{ cart_item_count|pluralize }}"><svg aria-hidden="true" ...cart icon...></svg><span class="navigation__cart-count" data-cart-count>{{ cart_item_count }}</span></a>`. Always shown, including count 0.
7. `bread_page.html`: inside the `{% if page.price is not None %}` block, after the price paragraph, `{% include "includes/add_to_cart_form.html" with page=page %}`. `breads_index_page.html`: after the card include in each `<li>`: `{% if bread.price is not None %}{% include "includes/add_to_cart_form.html" with page=bread %}{% endif %}`.
8. `cart_page.html` (extends base.html, `<h1>Your cart</h1>`): empty -> `<p class="cart-empty">Your cart is empty.</p>` plus link "Browse our breads" to the breads index page URL (context var `breads_index_url`: first live `BreadsIndexPage` url, else `/`; computed in the view). Non-empty -> table with columns Bread (link), Unit price, Quantity (form POST to `cart:update` with number input `name="quantity" min="0" max="99"` with a visible/`u-sr-only` label and an "Update" button), Line total, and a Remove form (POST to `cart:remove`, button "Remove" with aria-label naming the bread); footer row "Total" with grand total; a link styled as a button "Proceed to checkout" to `cart:checkout`. Prices render as `&euro;{{ value|floatformat:2 }}` (same as the existing price display).
9. Add the app to settings and the URL include (before `wagtail_urls`).

## 5. Data model changes
None. No database table, no migration. `makemigrations --check` must stay clean.

## 6. API design
Server-rendered HTML endpoints, all on the single default server (Django; routing configured in `bakerydemo/urls.py`). The browser calls these exact URLs; no external service. Auth: none (anonymous). CSRF token required on POST.

| Method | Path | Body | Success |
|---|---|---|---|
| GET | `/cart/` | – | 200 HTML cart page |
| POST | `/cart/add/<page_id>/` | `next` (optional) | 302 to `next` or `/cart/` |
| POST | `/cart/update/<page_id>/` | `quantity` (int) | 302 `/cart/` |
| POST | `/cart/remove/<page_id>/` | – | 302 `/cart/` |
| GET | `/cart/checkout/` | – | 200 placeholder |

Example: `POST /cart/add/7/` body `csrfmiddlewaretoken=...&next=/breads/` -> `302 Location: /breads/`, session `cart` = `{"7": {"quantity": 1, "unit_price": "4.50"}}`. A second POST gives quantity 2 (no second line). Then `POST /cart/update/7/` `quantity=0` -> `302 /cart/` and `cart` = `{}`.
Cart page with this item (qty 2): row "Priced loaf, €4.50, 2, €9.00", Total €9.00; header icon shows `2`.

## 7. Error handling
| Case | Response |
|---|---|
| Non-POST on add/update/remove | 405 (`require_POST`) |
| Missing/invalid CSRF token | 403 (Django default) |
| Bread id not found, not live, or not a BreadPage | 404 |
| Bread has no price | 400, body "This bread cannot be added to the cart." |
| `quantity` missing or not an integer | 400, body "Quantity must be a whole number." |
| Update for a line not in the cart | 404 |
| Unsafe `next` | ignored, redirect to `/cart/` |
| Corrupt session cart data | treated as empty cart |
| Quantity above 99 | clamped to 99 |

## 8. Testing strategy
`bakerydemo/cart/tests/test_cart.py` (Django `TestCase`, setup modeled on `breads/tests/test_price.py`: Site, BreadsIndexPage, a priced and an unpriced published BreadPage).
- AC-1: POST add on priced bread -> 302; session `cart[pk].quantity == 1`, unit_price "4.50"; GET `/cart/` contains the title; the header shows count 1 and the bread page contains the add form.
- AC-2: add twice (second with `next` = index URL) -> quantity 2, one line only; header count 2.
- AC-3: update quantity=0 removes; remove removes; totals recalculated with two breads (e.g. 2 x 4.50 + 1 x 3.00 = 12.00, then after removing, 3.00); update quantity=3 changes line total.
- AC-4: the same test client (cookie jar kept) requests the cart page again and the items are still listed; assert `SESSION_EXPIRE_AT_BROWSER_CLOSE` is False and the session cookie has a max-age/expires (persistent cookie).
- AC-5: empty cart page contains "Your cart is empty." and a link to the breads index URL.
- Errors: add unpriced -> 400; add unknown id -> 404; GET on add -> 405; update non-integer -> 400; update absent line -> 404; external `next` (`https://evil.example/`) -> redirect `/cart/`; quantity 500 -> 99.
- Header icon appears on the home page with count 0; listing page shows one add form per priced bread and none for the unpriced one; the shared listing card on the home page has no add form.
- Price snapshot: change the bread price after adding; the cart keeps the old unit price.

## 9. Environment variables
None added. Existing Django `SESSION_COOKIE_AGE` default (1209600 s) defines the session lifetime.

## 10. Risks and mitigations
- Form inside the card link is invalid HTML: avoided by rendering the form outside the card.
- Session size: only id, quantity, price string per line; max 99 per line.
- Unpublished/deleted breads left in a cart: pruned on the cart page.
- Decimal in JSON session: stored as string, converted with `Decimal` on read.
- Caching: pages carrying the header count must not be cached publicly; no page cache was seen in the settings and the production front-end cache is purge-on-publish only. Confirm if a CDN caches HTML.
- Checkout has no destination in the intent: a placeholder page is provided as an assumption.

## 11. Guidelines consulted
None found. Queries run: "UI buttons accessibility guidelines", "security session cart CSRF testing wording", "look and feel header icon wording", "testing requirements" (the last hit the search limit). Conventions taken from the code: test layout of `test_price.py`, euro price formatting, accessible labels in `header.html`.

## 11. Out of scope
Database persistence, cross-device sync, wishlists, stock checks, real checkout/payment, AJAX/JS cart updates, discounts, tax, currency conversion.
