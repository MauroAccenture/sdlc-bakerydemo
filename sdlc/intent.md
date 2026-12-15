# Checkout form for billing, delivery and payment method

### Goal

From the cart, the visitor fills in the mandatory billing and delivery information and chooses a payment method before placing the order.

### Scope

- Checkout page reachable from the cart page with a Proceed to checkout button.
- Mandatory fields: billing first name, last name, email, billing address (line 1, city, postal code, country); delivery first name, last name, address (line 1, city, postal code, country); with an option to reuse billing as delivery.
- Payment method selector; PayPal is shown as an available option.
- Order summary (items, totals) shown next to the form.

### Constraints

- Form validation is server-side; required fields and email format are enforced.
- Empty cart cannot reach checkout; it redirects to the cart page.
- Code references: bakerydemo/base/blocks.py and the existing form patterns in bakerydemo/templates/base/form_page.html may be reused for styling.

### Acceptance criteria

- AC-1: Given a cart with items, When the visitor opens checkout, Then the form shows billing, delivery and payment sections and the order summary.
- AC-2: Given a mandatory field is empty, When the visitor submits, Then the form is not accepted and each missing field shows an error message.
- AC-3: Given the reuse-billing option is ticked, When the visitor submits, Then the delivery address is copied from the billing address.
- AC-4: Given an empty cart, When the visitor opens the checkout URL, Then they are redirected to the cart page with a message.
- AC-5: Given the payment section, When it renders, Then PayPal is listed as an available payment method.

### Non-goals

- Real address verification or tax computation.
- Storing card data.
- Guest accounts or login.
