### Criterion traceability

| Criterion | Probe(s) | Test file(s) | Status |
|---|---|---|---|
| **AC-1** Given an anonymous visitor on a bread page, When they click Add to cart, Then th | home-has-header-cart, add-requires-post | app/bakerydemo/cart/tests/test_cart.py | verified |
| **AC-2** Given a bread already in the cart, When the visitor clicks Add to cart on the li | - | app/bakerydemo/cart/tests/test_cart.py | test-linked |
| **AC-3** Given items in the cart, When the visitor changes a quantity to 0 or clicks remo | update-requires-post, remove-requires-post, checkout-page | app/bakerydemo/cart/tests/test_cart.py | verified |
| **AC-4** Given a visitor closes and reopens the browser within the session lifetime, When | - | app/bakerydemo/cart/tests/test_cart.py | test-linked |
| **AC-5** Given an empty cart, When the visitor opens the cart page, Then an empty-state m | cart-page-empty | app/bakerydemo/cart/tests/test_cart.py | verified |

Test-linked criteria pass or fail with the suite: PASS
