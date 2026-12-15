# Runtime check

## Verdict
PASSED

## Steps
| Phase | Name | Result | Detail |
|---|---|---|---|
| setup | `uv run ./manage.py migrate --noinput` | PASS |  |
| setup | `uv run ./manage.py load_initial_data` | PASS |  |
| start | `web` | PASS | ready at http://127.0.0.1:8100/ (HTTP 200) |
| probe | `breads-listing-renders` | PASS | GET http://127.0.0.1:8100/breads/ → HTTP 200 |
