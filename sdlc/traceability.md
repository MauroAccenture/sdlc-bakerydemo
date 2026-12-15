### Criterion traceability

| Criterion | Probe(s) | Test file(s) | Status |
|---|---|---|---|
| **AC-1** Given a cart with items, When the visitor opens checkout, Then the form shows bi | - | app/bakerydemo/cart/tests/test_cart.py, app/bakerydemo/cart/tests/test_checkout.py | test-linked |
| **AC-2** Given a mandatory field is empty, When the visitor submits, Then the form is not | - | app/bakerydemo/cart/tests/test_cart.py, app/bakerydemo/cart/tests/test_checkout.py | test-linked |
| **AC-3** Given the reuse-billing option is ticked, When the visitor submits, Then the del | - | app/bakerydemo/cart/tests/test_cart.py, app/bakerydemo/cart/tests/test_checkout.py | test-linked |
| **AC-4** Given an empty cart, When the visitor opens the checkout URL, Then they are redi | checkout-empty-cart-redirects | app/bakerydemo/cart/tests/test_cart.py, app/bakerydemo/cart/tests/test_checkout.py | verified |
| **AC-5** Given the payment section, When it renders, Then PayPal is listed as an availabl | - | app/bakerydemo/cart/tests/test_cart.py, app/bakerydemo/cart/tests/test_checkout.py | test-linked |

Test-linked criteria pass or fail with the suite: PASS
