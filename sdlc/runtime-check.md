# Runtime check

## Verdict
FAILED

## Steps
| Phase | Name | Result | Detail |
|---|---|---|---|
| setup | `uv run ./manage.py migrate --noinput` | PASS |  |
| setup | `uv run ./manage.py load_initial_data` | PASS |  |
| start | `web` | PASS | ready at http://127.0.0.1:8100/ (HTTP 200) |
| probe | `confirmation-unknown-order-redirects-home` | FAIL | GET http://127.0.0.1:8100/cart/confirmation/BK-NOSUCH99/ → HTTP 200, expected [302]. Body:  |

## Failure details
### probe: confirmation-unknown-order-redirects-home
```
GET http://127.0.0.1:8100/cart/confirmation/BK-NOSUCH99/ → HTTP 200, expected [302]. Body: 

<!DOCTYPE html>
<html lang="en">
    <head>
        <meta charset="utf-8">
        <title>
            
                
                    Home
                
            
            
                | The Wagtail Bakery
            
        </title>
        <meta name="description" content="">
        <meta name="viewport" content="width=device-width, initial-scale=1">

        
          
```

## Service log head: web
```
[15/Dec/2026 15:04:29] "GET / HTTP/1.1" 200 36668
[15/Dec/2026 15:04:29] "GET /cart/confirmation/BK-NOSUCH99/ HTTP/1.1" 302 0
[15/Dec/2026 15:04:29] "GET / HTTP/1.1" 200 36668
```

## Service log tails
### web
```
[15/Dec/2026 15:04:29] "GET / HTTP/1.1" 200 36668
[15/Dec/2026 15:04:29] "GET /cart/confirmation/BK-NOSUCH99/ HTTP/1.1" 302 0
[15/Dec/2026 15:04:29] "GET / HTTP/1.1" 200 36668
```
