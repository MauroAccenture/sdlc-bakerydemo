## 🤖 AI-generated feature: Checkout form for billing, delivery and payment method

### Design
I wrote sdlc/design.md, sdlc/deliverables.json and sdlc/probes.json for the checkout form. The design replaces the placeholder cart:checkout view with a server-validated CheckoutForm covering billing, delivery with a "same as billing" option, and a PayPal payment method. It also adds an order summar

### Implementation
Build summary

### Code review
✅ approved

### Tests
I wrote bakerydemo/cart/tests/test_checkout.py with 25 tests covering AC-1 to AC-5 and the error cases in design section 7. The full suite passes: 145 tests ran, OK, with 1 expected failure that was already in the suite. Ruff check and format were clean. I ran everything with .venv/bin/python, not t

### QA
✅ approved

### Cost
Model spend for this run: $3.0274 of $7.00 budget (ModelGateway ledger).

---
See `sdlc/` for full agent reports.

### Criterion traceability

| Criterion | Probe(s) | Test file(s) | Status |
|---|---|---|---|
| **AC-1** Given a cart with items, When the visitor opens checkout, Then the form shows bi | - | app/bakerydemo/cart/tests/test_cart.py, app/bakerydemo/cart/tests/test_checkout.py | test-linked |
| **AC-2** Given a mandatory field is empty, When the visitor submits, Then the form is not | - | app/bakerydemo/cart/tests/test_cart.py, app/bakerydemo/cart/tests/test_checkout.py | test-linked |
| **AC-3** Given the reuse-billing option is ticked, When the visitor submits, Then the del | - | app/bakerydemo/cart/tests/test_cart.py, app/bakerydemo/cart/tests/test_checkout.py | test-linked |
| **AC-4** Given an empty cart, When the visitor opens the checkout URL, Then they are redi | checkout-empty-cart-redirects | app/bakerydemo/cart/tests/test_cart.py, app/bakerydemo/cart/tests/test_checkout.py | verified |
| **AC-5** Given the payment section, When it renders, Then PayPal is listed as an availabl | - | app/bakerydemo/cart/tests/test_cart.py, app/bakerydemo/cart/tests/test_checkout.py | test-linked |

Test-linked criteria pass or fail with the suite: PASS
