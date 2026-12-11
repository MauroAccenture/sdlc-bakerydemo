# Code review

## Verdict
REJECTED

## Summary
The code matches the design. The model field, the FieldPanel and the APIField are all in place and in the designed positions. Migration 0012 is a plain AddField after 0011. The template block is correct and uses only existing classes. However, sdlc/runtime-check.md reports FAILED: the setup step `uv run ./manage.py migrate --noinput` failed with "Failed to spawn: ./manage.py (No such file or directory)". That is the ground truth, so nothing has been verified at runtime. The Coder says it fixed this with chmod +x on manage.py, but the runtime-check report still shows the failure and no re-run confirms the fix. The error message is "No such file or directory", which is not the usual symptom of a missing executable bit (that is normally "Permission denied"). A bad shebang or a wrong working directory is also possible, so the Coder's diagnosis is unproven. The chmod is documented as an unplanned change.

## Findings
| Severity | File | Line / area | Issue | Suggested fix |
|---|---|---|---|---|
| critical | sdlc/runtime-check.md | setup step `uv run ./manage.py migrate --noinput` | Runtime check FAILED: "Failed to spawn: ./manage.py, No such file or directory". The migration and the app were never exercised at runtime. The Coder's chmod +x explanation is a guess and is not confirmed by a passing re-run. The error text points at a missing file or interpreter (shebang, line endings, cwd), not at file permissions. | Find the real cause, for example by checking the shebang line, CRLF line endings, and that app/manage.py exists in the run directory. Then re-run the runtime check until it passes. |
| minor | app/manage.py | file mode | Unplanned change: mode changed to executable, documented in build-summary. It may be unnecessary if the cause is something else. | Keep it only if the re-run proves it is needed. |

## Checklist
- [x] Implementation matches the design exactly
- [x] All endpoints, parameters, and response shapes are correct
- [x] All error cases are handled as specified in design section 7
- [x] No silent failures or swallowed exceptions
- [x] All inputs are validated before use (checkbox BooleanField)
- [x] Passwords/secrets are never logged or returned
- [x] Authentication/authorization unchanged (the API is public and read-only, as designed)
- [x] No string-interpolated queries
- [x] No sensitive data in error messages
- [x] Code matches the existing style
- [x] Functions are small and single-purpose
- [x] No dead code or unnecessary complexity
- [x] Type annotations are not applicable
- [x] No magic values
- [x] Error messages are clear
- [ ] Runtime check passed (FAILED)
- [x] Coder only modified files in the design scope, plus the documented manage.py mode change
- [x] Out-of-scope change documented under "Unplanned file changes"

## Regression risk areas
- bakerydemo/breads/migrations/0012_breadpage_gluten_free.py: apply it on a DB with existing bread pages and check that the rows get False and that load_initial_data still works.
- bakerydemo/breads/models.py: check the editor form, the default False on a new page, and tick-and-publish.
- GET /api/v2/pages/{id}/ must include `gluten_free`.
- bread_page.html: the label is shown only when True, and the Ingredients block is unaffected.
- `makemigrations --check` must report no changes.
- manage.py must run through `uv run ./manage.py`.
