# Runtime check

## Verdict
FAILED

## Steps
| Phase | Name | Result | Detail |
|---|---|---|---|
| setup | `uv run ./manage.py migrate --noinput` | FAIL | Traceback (most recent call last): |

## Failure details
### setup: uv run ./manage.py migrate --noinput
```
Traceback (most recent call last):
  File "/home/maurodidio/ai-native-sdlc/.runs/stack/6026cd67-c8e0-4fdc-86a2-b80a5a4e9bc6/work/app/./manage.py", line 12, in <module>
    from django.core.management import execute_from_command_line
ModuleNotFoundError: No module named 'django'

```

## Service log tails
