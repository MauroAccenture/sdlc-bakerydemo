# Runtime check

## Verdict
FAILED

## Steps
| Phase | Name | Result | Detail |
|---|---|---|---|
| setup | `uv run ./manage.py migrate --noinput` | PASS |  |
| setup | `uv run ./manage.py load_initial_data` | PASS |  |
| start | `web` | PASS | ready at http://127.0.0.1:8100/ (HTTP 200) |
| probe | `orders-admin-anonymous-denied` | FAIL | GET http://127.0.0.1:8100/admin/orders/ → HTTP 200, expected [302]. Body: <!doctype html> |

## Failure details
### probe: orders-admin-anonymous-denied
```
GET http://127.0.0.1:8100/admin/orders/ → HTTP 200, expected [302]. Body: <!doctype html>



<html lang="en-us" dir="ltr" class="w-theme-system w-density-default w-contrast-system">
    <head>
        <meta charset="utf-8" />
        <title>Sign in - Wagtail</title>
        <meta name="description" content="" />
        <meta name="viewport" content="width=device-width, initial-scale=1.0" />
        <meta name="robots" content="noindex" />
        <meta name="color-sche
```

## Service log head: web
```
[15/Dec/2026 15:09:28] "GET / HTTP/1.1" 200 36668
[15/Dec/2026 15:09:28] "GET /admin/orders/ HTTP/1.1" 302 0
[15/Dec/2026 15:09:28] "GET /admin/login/?next=/admin/orders/ HTTP/1.1" 200 12224
```

## Service log tails
### web
```
[15/Dec/2026 15:09:28] "GET / HTTP/1.1" 200 36668
[15/Dec/2026 15:09:28] "GET /admin/orders/ HTTP/1.1" 302 0
[15/Dec/2026 15:09:28] "GET /admin/login/?next=/admin/orders/ HTTP/1.1" 200 12224
```
