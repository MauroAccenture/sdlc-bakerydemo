# Runtime check

## Verdict
FAILED

## Steps
| Phase | Name | Result | Detail |
|---|---|---|---|
| setup | `uv run ./manage.py migrate --noinput` | FAIL | error: Failed to spawn: ./manage.py |

## Failure details
### setup: uv run ./manage.py migrate --noinput
```
error: Failed to spawn: ./manage.py
  cause: No such file or directory (os error 2)

```

## Service log tails
