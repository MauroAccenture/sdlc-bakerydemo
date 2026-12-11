# Code review

## Verdict
REJECTED

## Summary
The three planned files (models.py, migration 0012, bread_page.html) match the design. The field, the FieldPanel, the APIField, the migration and the template conditional are correct, and the migration depends on 0011 as specified. However, sdlc/runtime-check.md is FAILED: `uv run ./manage.py migrate --noinput` failed with "Failed to spawn: ./manage.py". The Coder reports a file-mode change on app/manage.py and says it has not verified that this fixes the failure. It also reports that `uv run` resolves to the parent project's venv, so the build/lint gate commands cannot run. Nothing was verified at runtime, so the critical runtime finding is still open. The API route (`/api/v2/` in bakerydemo/urls.py) is only asserted in the build summary and was not exercised by a probe. This change adds no new client-side calls.

## Findings
| Severity | File | Line / area | Issue | Suggested fix |
|---|---|---|---|---|
| critical | sdlc/runtime-check.md | setup step `uv run ./manage.py migrate --noinput` | Runtime check FAILED: "error: Failed to spawn: ./manage.py (No such file or directory)". The app could not start, so the migration, the detail page and the API field were never exercised at runtime. | Make the runtime setup work, then re-run it. The shebang is `#!/usr/bin/env python`, so a `python` must be on PATH, or the check should use `python manage.py`. Point uv at `app/.venv` (for example `UV_PROJECT_ENVIRONMENT` or `VIRTUAL_ENV`). Confirm the check passes. |
| major | app/manage.py | file mode (chmod +x) | Unplanned change outside the design scope. It is documented in the build summary, but the Coder says it is unverified and it is a workaround for an environment problem. If the mode change does not reach the diff or the runtime environment, it does nothing. | Either confirm it fixes the runtime check, or revert it and fix the invocation (`python manage.py ...`) in the pipeline environment. |
| major | environment (app/ has no pyproject.toml or uv.lock) | gate commands | `uv run ruff ...` and `uv run python manage.py ...` resolve to a parent venv with no django or ruff. The lint, check and makemigrations gate never ran. AC-7 (`makemigrations --check`) is only backed by a manual dry-run with the app venv. | Fix the environment so the gate runs via `uv run` and passes, or have the pipeline use `app/.venv`. Report the gate results. |
| minor | bakerydemo/breads/models.py | `gluten_free` field | No explicit `verbose_name` or `help_text`. This matches the design (the default verbose name renders as "Gluten free"), so it is informational only. | None needed. |

## Checklist
- [ ] Implementation matches the design exactly (code matches; runtime verification is missing)
- [x] All endpoints, parameters, and response shapes are correct (APIField added, read-only)
- [x] All error cases are handled as specified in design section 7 (no new error paths)
- [x] No silent failures or swallowed exceptions
- [x] All inputs are validated before use (Django BooleanField)
- [x] Passwords/secrets are never logged or returned in responses
- [x] Authentication/authorization is enforced where the design requires it
- [x] No string-interpolated database queries
- [x] No sensitive data in error messages
- [ ] Code matches the existing style and passes ruff (the gate did not run via uv; the Coder reports clean results using the app venv)
- [x] Functions are small and single-purpose
- [x] No dead code or unnecessary complexity
- [x] Type annotations are present and correct (not applicable)
- [x] New team member could understand this in 6 months
- [x] Magic numbers/strings are extracted to named constants
- [x] Error messages are clear and actionable
- [ ] Coder only modified files listed in the design's scope (app/manage.py mode change is out of scope)
- [x] Any out-of-scope change is documented in build-summary.md
- [x] Regression risk areas identified
- [ ] Runtime check PASSED (it FAILED)

## Regression risk areas
- bakerydemo/breads/migrations/0012_breadpage_gluten_free.py: apply on a database with existing bread pages and check that gluten_free is False. `makemigrations --check` must report no changes.
- Demo data: `load_initial_data` and the fixture must still load without error.
- bakerydemo/templates/breads/bread_page.html: the detail page renders the "Gluten free" label when True and no label when False. Origin, Type and Ingredients must still render.
- Wagtail Pages API (`/api/v2/pages/{id}/` and the list with `?type=breads.BreadPage&fields=gluten_free`): `gluten_free` is included and the field is not writable.
- Editor form: the checkbox is unticked by default and saves False (AC-1). Ticking it and publishing stores True (AC-2).
- app/manage.py: the executable-bit change and the startup path used by the runtime check.

Note: the design found no guidelines; none were re-searched in this review.
