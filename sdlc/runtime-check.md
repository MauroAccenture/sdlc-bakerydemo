# Runtime check

## Verdict
PASSED

## Steps
| Phase | Name | Result | Detail |
|---|---|---|---|
| setup | `uv run ./manage.py migrate --noinput` | PASS |  |
| setup | `uv run ./manage.py load_initial_data` | PASS |  |
| start | `web` | PASS | ready at http://127.0.0.1:8100/ (HTTP 200) |
| probe | `api-bread-list-gluten-free-field` | PASS | GET http://127.0.0.1:8100/api/v2/pages/?type=breads.BreadPage&fields=gluten_free → HTTP 200 |
| probe | `api-bread-unknown-field-error` | PASS | GET http://127.0.0.1:8100/api/v2/pages/?type=breads.BreadPage&fields=not_a_field → HTTP 400 |
