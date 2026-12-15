# Runtime check

## Verdict
PASSED

## Steps
| Phase | Name | Result | Detail |
|---|---|---|---|
| setup | `uv run ./manage.py migrate --noinput` | PASS |  |
| setup | `uv run ./manage.py load_initial_data` | PASS |  |
| start | `web` | PASS | ready at http://127.0.0.1:8100/ (HTTP 200) |
| probe | `cart-page-empty` | PASS | GET http://127.0.0.1:8100/cart/ → HTTP 200 |
| probe | `home-has-header-cart` | PASS | GET http://127.0.0.1:8100/ → HTTP 200 |
| probe | `add-requires-post` | PASS | GET http://127.0.0.1:8100/cart/add/1/ → HTTP 405 |
| probe | `update-requires-post` | PASS | GET http://127.0.0.1:8100/cart/update/1/ → HTTP 405 |
| probe | `remove-requires-post` | PASS | GET http://127.0.0.1:8100/cart/remove/1/ → HTTP 405 |
| probe | `checkout-page` | PASS | GET http://127.0.0.1:8100/cart/checkout/ → HTTP 200 |
