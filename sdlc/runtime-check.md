# Runtime check

## Verdict
PASSED

## Steps
| Phase | Name | Result | Detail |
|---|---|---|---|
| setup | `uv run ./manage.py migrate --noinput` | PASS |  |
| setup | `uv run ./manage.py load_initial_data` | PASS |  |
| start | `web` | PASS | ready at http://127.0.0.1:8100/ (HTTP 200) |
| probe | `confirmation-without-order-redirects` | PASS | GET http://127.0.0.1:8100/cart/checkout/complete/ → HTTP 200 |
| probe | `checkout-post-empty-cart-no-order` | PASS | POST http://127.0.0.1:8100/cart/checkout/ → HTTP 403 |
