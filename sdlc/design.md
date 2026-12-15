# Technical design: Checkout form for billing, delivery and payment method

## 1. Overview
Replace the placeholder checkout page (`cart:checkout`, currently GET-only, renders "Checkout is not available yet.") with a real server-validated Django form: billing details, delivery details (with a "same as billing" option), a payment method selector (PayPal) and an order summary beside the form. Empty carts are redirected to the cart page with a message. No order is persisted and no payment is taken (non-goals).

## 2. Architecture changes
- New Django form `CheckoutForm` in the existing `bakerydemo.cart` app.
- `checkout_view` now accepts GET and POST. The cart-line/total computation currently inlined in `cart_view` is extracted into a helper `_build_lines(cart)` in `views.py`, reused by cart and checkout (no behaviour change for the cart page).
- Valid submissions are stored in the session under key `checkout` (non-card data only) and the visitor is redirected back to `cart:checkout` with a success message. Order placement / payment capture is a later feature.
- Messages framework (already used by Wagtail) is used for the empty-cart message; `cart_page.html` must render messages.

## 3. Files to create or modify
| File | Action | Purpose |
|---|---|---|
| bakerydemo/cart/forms.py | CREATE | `CheckoutForm` with billing, delivery, same_as_billing, payment_method and cross-field `clean()` |
| bakerydemo/cart/views.py | MODIFY | `checkout_view` currently GET-only placeholder (file read); extract `_build_lines`, add POST handling, empty-cart redirect |
| bakerydemo/templates/cart/checkout.html | MODIFY | placeholder text only (file read); becomes form + order summary |
| bakerydemo/templates/cart/cart_page.html | MODIFY | does not render Django messages (file read); needed so the empty-cart redirect message is visible. Before adding, text-search `base.html` for `messages`; if it already renders them, skip this change |
| bakerydemo/cart/tests/test_checkout.py | CREATE | Tester: covers AC-1..AC-5 (existing tests live in bakerydemo/cart/tests/test_cart.py) |

The URL `checkout/` already exists in `bakerydemo/cart/urls.py` (name `cart:checkout`); no change. The cart page already links to it with "Proceed to checkout" (cart_page.html, read).

### 3b. Candidates to confirm
- A stylesheet for `.checkout` layout: search the repo for `cart-table` to find where cart styles live; add checkout styles there only if a cart stylesheet exists. Otherwise use existing Bootstrap-like classes (`row`, `col-md-8`, `col-md-4`) and `form-page__field` from form_page.html.
- `django.contrib.messages` in settings: search `MessageMiddleware` in `bakerydemo/settings/base.py`; expected present (Wagtail requires it).

## 4. Implementation plan
1. `forms.py`: `PAYMENT_METHODS = [("paypal", "PayPal")]`. `CheckoutForm(forms.Form)` fields (all `required=True`, `strip=True`):
   - billing: `billing_first_name` (CharField max 100), `billing_last_name` (max 100), `billing_email` (EmailField), `billing_address_line1` (max 200), `billing_city` (max 100), `billing_postal_code` (max 20), `billing_country` (max 100).
   - `same_as_billing`: BooleanField(required=False, label "Delivery address is the same as billing").
   - delivery (declared `required=False` at field level, enforced in `clean()`): `delivery_first_name`, `delivery_last_name`, `delivery_address_line1`, `delivery_city`, `delivery_postal_code`, `delivery_country` (same max lengths).
   - `payment_method`: ChoiceField(choices=PAYMENT_METHODS, widget=RadioSelect, initial="paypal", required=True).
   - `clean()`: if `same_as_billing` is true, set each `delivery_x` in `cleaned_data` to the matching `billing_x` (first_name, last_name, address_line1, city, postal_code, country) and clear any delivery errors. Otherwise, for each delivery field that is empty add error "This field is required." via `add_error`.
   - Label delivery fields "First name" etc. inside a "Delivery" fieldset; mark required ones in the template.
2. `views.py`: add `_build_lines(cart)` returning `(lines, grand_total)` (move code from `cart_view`, including the `clear_ids` pruning of unavailable pages); `cart_view` calls it.
3. `checkout_view`: decorate with `@require_http_methods(["GET", "POST"])`. Build lines; if `lines` is empty: `messages.info(request, "Your cart is empty. Add some items before checking out.")` and `return HttpResponseRedirect(reverse("cart:cart"))` (for both GET and POST). Else `form = CheckoutForm(request.POST or None, initial=request.session.get("checkout"))`. On POST and `form.is_valid()`: save `form.cleaned_data` (all string/bool values, JSON-serialisable; no card data exists) into `request.session["checkout"]`, `messages.success(request, "Your checkout details have been saved.")`, redirect to `cart:checkout`. Invalid POST: re-render with status 200 and bound form (errors shown). Context: `form`, `lines`, `grand_total`.
4. `checkout.html`: extend `base.html`; `<h1>Checkout</h1>`; two-column row: `col-md-8` with `<form method="post" action="{% url 'cart:checkout' %}" novalidate>` + `{% csrf_token %}`, sections as `<fieldset><legend>`: "Billing", "Delivery", "Payment method"; `col-md-4` with `<section aria-labelledby="order-summary-title">` order summary table (item, qty, line total) and total, euro formatting as in cart_page.html (`&euro;{{ x|floatformat:2 }}`). Per field: `<div class="form-page__field">`, `{{ field.label_tag }}`, a `<span class="required" aria-hidden="true">*</span>` when required, the widget, and errors in `<ul class="errorlist" role="alert" id="id_<name>_error">`; non-field errors at the top of the form. Add `aria-describedby` to invalid inputs (can be done by the form `__init__` setting widget attrs when bound with errors). PayPal radio is rendered with label "PayPal" and checked by default. Include link "Back to your cart". Include a small inline script-free approach (no JS required; delivery fields remain visible and are ignored when the checkbox is ticked).
5. `cart_page.html`: inside `.container`, before `<h1>`, add `{% if messages %}<ul class="messages">{% for message in messages %}<li{% if message.tags %} class="{{ message.tags }}"{% endif %}>{{ message }}</li>{% endfor %}</ul>{% endif %}` (unless base.html already renders messages).
6. Tests (section 8). Run ruff check/format and `manage.py check`; no migrations needed.

## 5. Data model changes
None. No DB model. Session key `checkout` holds the validated dict (strings and a bool). Existing `cart` session key unchanged.

## 6. API design
Server-rendered page; the browser calls the same Django server (single entrypoint, routing in `bakerydemo/cart/urls.py` under the `cart/` include in `bakerydemo/urls.py`).

**GET /cart/checkout/** — auth: none (session cookie).
- Cart with items: 200, HTML with billing, delivery, payment sections and order summary.
- Empty cart: 302 `Location: /cart/` plus a flash message.

**POST /cart/checkout/** — `application/x-www-form-urlencoded`, CSRF token required.
Request example:
```
billing_first_name=Ada&billing_last_name=Lovelace&billing_email=ada@example.com&billing_address_line1=1 Bread St&billing_city=London&billing_postal_code=EC1A 1AA&billing_country=UK&same_as_billing=on&payment_method=paypal
```
Response examples:
- Valid: 302 `Location: /cart/checkout/`, session `checkout` contains the data with delivery_* copied from billing_* when `same_as_billing` is on.
- Invalid: 200 HTML, same page with `<ul class="errorlist">` entries "This field is required." next to each missing field; invalid email shows "Enter a valid email address.".
- Empty cart: 302 to `/cart/` with message.

Client calls: the cart page link (`{% url 'cart:checkout' %}`) and the checkout form post; both go to the Django app at the default entrypoint.

## 7. Error handling
| Case | Result |
|---|---|
| Required field missing/blank (whitespace stripped) | 200, field error "This field is required." per field |
| Invalid email | 200, "Enter a valid email address." |
| Delivery fields blank and same_as_billing unticked | 200, required errors on each delivery field |
| payment_method missing or not `paypal` | 200, "This field is required." / "Select a valid choice. ... is not one of the available choices." |
| Field longer than max length | 200, Django max-length error |
| Empty cart (GET or POST) | 302 to `/cart/` with message |
| Missing/invalid CSRF | 403 (Django default) |
| Method other than GET/POST | 405 |

## 8. Testing strategy
File `bakerydemo/cart/tests/test_checkout.py` (Django TestCase; reuse the cart fixtures/setup style of test_cart.py, adding an item via `cart:add`):
- AC-1: GET with item → 200, template `cart/checkout.html`, contains "Billing", "Delivery", "Payment method", order summary heading, the bread title and total.
- AC-2: POST empty → 200, form not saved (`session` lacks `checkout`), each of the 13 required fields (7 billing, 6 delivery) + payment shows an error; delivery errors only absent when checkbox ticked.
- AC-2: invalid email → error on `billing_email`.
- AC-3: valid POST with `same_as_billing=on` and blank delivery → 302, session `checkout["delivery_city"] == billing city` and all six delivery fields copied; even if delivery fields supplied differing values, billing wins.
- Valid POST without checkbox and complete delivery → 302, delivery kept as entered.
- AC-4: GET and POST with empty cart → 302 to `reverse("cart:cart")`; follow=True shows the message text.
- AC-5: GET contains `value="paypal"` and text "PayPal".
- Cart page still renders after the helper refactor (existing test_cart.py must pass).
- Cart page shows "Proceed to checkout" link (exists).

## 9. Environment variables
None.

## 10. Risks and mitigations
- Refactoring `cart_view` could regress the cart page → helper is a pure move; existing tests must pass.
- Duplicate messages if base.html renders them → check first (section 3).
- PII (name, address, email) in session → server-side session only, no card data stored; session expires by Django settings.
- Conditional required delivery logic → covered by tests.

## 11. Guidelines consulted
None found. Queries run: "checkout form payment guidelines", "form accessibility error messages UX", "security payment data handling", "naming conventions and testing standards" (all returned no results). Accessibility applied by good practice: labels, fieldset/legend, role=alert errors, aria-describedby.

## 11. Out of scope
Order persistence, real payment/PayPal integration, card data, address verification, tax and shipping costs, guest accounts/login, JavaScript toggling of delivery fields, additional payment methods.
