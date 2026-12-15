# Technical design: Checkout form for billing, delivery and payment method

## 1. Overview
The existing `cart:checkout` URL (`/cart/checkout/`) renders a placeholder ("Checkout is not available yet."). This feature replaces it with a server-validated checkout form: billing details, delivery details (with a "same as billing" option), a payment method selector (PayPal listed), and an order summary beside the form. An empty cart is redirected to the cart page with a message. No order is persisted, no card data is handled, and there is no tax or address verification (non-goals).

Assumption (intent does not say what happens after a valid submit): a valid submit stores the cleaned data in the session under `checkout` and redirects (PRG) to the checkout page with a success message "Your checkout details have been saved." Order placement and payment are a later feature.

## 2. Architecture changes
- New Django form `CheckoutForm` in `bakerydemo/cart/forms.py`.
- `checkout_view` changes from GET-only to GET and POST. It reuses the totals computation already in `cart_view`, which is extracted into a helper `_cart_summary(request)`.
- Template `cart/checkout.html` is rewritten. `cart/cart_page.html` gains a messages block so the redirect message is visible. The Proceed to checkout button already exists in `cart_page.html` and is unchanged.
- No model, migration, settings or URL changes. `cart:checkout` is already routed through `path("cart/", include("bakerydemo.cart.urls"))`.

## 3. Files to create or modify
| File | Action | Purpose |
|---|---|---|
| bakerydemo/cart/forms.py | CREATE | `CheckoutForm` with billing, delivery and payment fields and cross-field logic |
| bakerydemo/cart/views.py | MODIFY | `checkout_view` is currently GET-only and renders a static template (file read); add empty-cart redirect, POST handling, summary context; extract `_cart_summary` from `cart_view` |
| bakerydemo/templates/cart/checkout.html | MODIFY | Placeholder text only (file read); becomes the form plus order summary |
| bakerydemo/templates/cart/cart_page.html | MODIFY | No messages rendering (seen in search hits); add `{% if messages %}` block so the empty-cart message shows |
| bakerydemo/cart/tests/test_checkout.py | CREATE | Tests for AC-1..AC-5 and error cases (Tester) |

### 3b. Candidates to confirm
- Any stylesheet for `.cart-table` (search for `cart-table` in `bakerydemo/static`). Add minimal `.checkout` layout styles only if the existing styles cannot be reused. Reuse the `form-page__field` classes from `form_page.html`.

## 4. Implementation plan
1. `forms.py`: `class CheckoutForm(forms.Form)` with fields:
   - Billing (all required, CharField, max_length 100 unless noted): `billing_first_name`, `billing_last_name`, `billing_email` (EmailField), `billing_address_line1` (max 200), `billing_city`, `billing_postal_code` (max 20), `billing_country`.
   - `delivery_same_as_billing` BooleanField(required=False, label "Delivery address is the same as billing").
   - Delivery (declared `required=False`, enforced in `clean()`): `delivery_first_name`, `delivery_last_name`, `delivery_address_line1`, `delivery_city`, `delivery_postal_code`, `delivery_country`.
   - `payment_method` ChoiceField(choices=`PAYMENT_METHODS = [("paypal", "PayPal")]`, widget RadioSelect, required, initial "paypal"). The list is a module constant so more methods can be added later.
   - Add `autocomplete` attributes (`given-name`, `family-name`, `email`, `billing address-line1` and so on).
   - `clean()`: if `delivery_same_as_billing` is true, set each `delivery_*` cleaned value (first_name, last_name, address_line1, city, postal_code, country) from the matching `billing_*` value (billing first/last name are copied as delivery names; AC-3). Otherwise, for each empty delivery field call `add_error(field, "This field is required.")`. Strip whitespace (the CharField default) so whitespace-only counts as empty.
2. `views.py`: add `_cart_summary(request)` returning `(lines, grand_total)` with the same logic as `cart_view` (including dropping unpublished pages via `clear_ids`). `cart_view` uses it. Add imports `messages` (`django.contrib`) and `CheckoutForm`.
3. `checkout_view` with `@require_http_methods(["GET", "POST"])`: compute the summary; if there are no lines, `messages.info(request, "Your cart is empty. Add some items before checking out.")` and `return HttpResponseRedirect(reverse("cart:cart"))` (for GET and POST). On GET build an unbound form. On POST bind `request.POST`; if valid, store `form.cleaned_data` in `request.session["checkout"]` (strings only), then `messages.success(request, "Your checkout details have been saved.")` and redirect to `cart:checkout`. If invalid, re-render with status 200 and the bound form. Context: `form`, `lines`, `grand_total`.
4. `checkout.html` (extends `base.html`): `<h1>Checkout</h1>`; messages block; two-column layout (`col-md-8` form, `col-md-4` summary). The `<form method="post" action="{% url 'cart:checkout' %}" novalidate>` has `{% csrf_token %}` and three `<fieldset>` sections with `<legend>`: Billing details, Delivery details, Payment method. Render each field manually following the `form_page__field` pattern: label, required marker, errors (`<ul class="errorlist" role="alert">`), `aria-describedby` on invalid inputs, then the widget. The checkbox sits above the delivery fields. The payment section lists a PayPal radio with the label "PayPal". The summary is an `<aside aria-labelledby>` titled "Order summary" with a table of title, quantity, line total, and a total row `&euro;{{ grand_total|floatformat:2 }}`. Submit button "Continue"; link "Back to your cart".
5. `cart_page.html`: after `<h1>`, add `{% if messages %}<ul class="messages">{% for m in messages %}<li class="{{ m.tags }}">{{ m }}</li>{% endfor %}</ul>{% endif %}`.
6. Tests as in section 8.

## 5. Data model changes
None. Checkout data lives only in the session (`checkout` key), is never written to the database, and carries no card data.

## 6. API design
Server-rendered pages; the browser calls only the default entrypoint (the Django app), and `bakerydemo/urls.py` routes `cart/` to `bakerydemo.cart.urls`.
- `GET /cart/checkout/`: auth none (guests). Cart with items: 200 HTML form and summary. Empty cart: 302 to `/cart/` with the message.
- `POST /cart/checkout/` (`application/x-www-form-urlencoded`, CSRF token required). Example body: `billing_first_name=Ada&billing_last_name=Lovelace&billing_email=ada%40example.com&billing_address_line1=1+High+St&billing_city=London&billing_postal_code=N1+1AA&billing_country=UK&delivery_same_as_billing=on&payment_method=paypal`. Valid: 302 to `/cart/checkout/` and the success message. Invalid: 200 HTML with per-field errors. Empty cart: 302 to `/cart/`.

## 7. Error handling
| Case | Result |
|---|---|
| Empty cart, GET or POST | 302 to `/cart/`, message "Your cart is empty. Add some items before checking out." |
| Required field empty | 200, field error "This field is required." on each missing field |
| Invalid email | 200, "Enter a valid email address." |
| Delivery fields empty while the reuse box is unticked | 200, "This field is required." on each delivery field |
| Payment method missing or not in choices | 200, "This field is required." or "Select a valid choice. ... is not one of the available choices." |
| Missing CSRF token | 403 (Django default) |
| Other HTTP method | 405 |

## 8. Testing strategy
File `bakerydemo/cart/tests/test_checkout.py`, reusing `CartTestBase`:
- AC-1: with an item in the cart, GET returns 200; contains the legends Billing, Delivery and Payment, "Order summary", the bread title and the total `4.50`.
- AC-2: POST empty returns 200 and `assertFormError` for every required billing field, the delivery fields and the payment method; an invalid email gives the email error; nothing is stored in the session `checkout`.
- AC-3: POST with the box ticked and no delivery fields redirects (302), and `session["checkout"]` delivery_* equals billing_*; with the box unticked and delivery empty, errors are shown.
- AC-4: empty cart GET and POST redirect to `reverse("cart:cart")`; following the redirect shows the message.
- AC-5: the GET response contains `value="paypal"` and the text "PayPal".
- The cart page contains the link to `cart:checkout` (existing). An unknown payment method value is rejected.

## 9. Environment variables
None.

## 10. Risks and mitigations
- Personal data in the session: stored only after validation, with no card data. It is not logged.
- The messages framework is not confirmed in settings: Wagtail requires `django.contrib.messages`; the Coder checks `MIDDLEWARE` and `INSTALLED_APPS` and runs the tests to confirm.
- Duplicated totals logic: mitigated by the `_cart_summary` extraction, keeping the existing cart tests green.
- The post-submit behaviour is an assumption (see section 1).

## 11. Guidelines consulted
None found. Queries run: "form validation error messages accessibility", "payment checkout security personal data", "UI look and feel wording", "testing requirements" (all returned no results). Conventions taken from the code: `form_page.html` field markup, cart session pattern, `u-sr-only` accessible labels, euro formatting, `CartTestBase` test layout.

## 12. Out of scope
Order persistence, real payment (PayPal integration), card data, tax, address verification, guest accounts or login, a country list or postal code format validation, emails.
