# Code review

## Verdict
REJECTED

## Summary
The three changed files match the design. `models.py` has the `gluten_free` BooleanField with a FieldPanel after `bread_type` and an APIField after `bread_type`. Migration 0012 is a plain `AddField` that depends on 0011. `bread_page.html` renders the label inside `.bread-detail__meta`. However, `sdlc/runtime-check.md` is FAILED: the setup step `uv run ./manage.py migrate --noinput` could not spawn `./manage.py`. Nothing was verified at runtime, so this is blocking. The Coder reports that `uv run` failed in its own checks too and that it fell back to the `.venv` binaries. The Coder ran no tests, which is expected because the Tester writes them next. No Pages API, editor or detail-page probe ran.

## Findings
| Severity | File | Line / area | Issue | Suggested fix |
|---|---|---|---|---|
| critical | sdlc/runtime-check.md | setup step `uv run ./manage.py migrate --noinput` | The runtime check FAILED with "error: Failed to spawn: ./manage.py (No such file or directory)". The app was never started, so the migration and the rendering were not verified at runtime. The Coder's summary says `uv run` could not find ruff and django. This points to an environment or working-directory problem (the command must run from `app/`, where `manage.py` lives, with the venv usable). The cause was not confirmed by this review. | Make `uv run ./manage.py migrate --noinput` work from `app/`. Check that `manage.py` exists and is executable, and that the `.venv` is usable by `uv run`. Then re-run the runtime check until it passes. |
| minor | bakerydemo/templates/breads/bread_page.html | gluten free block | The label text "Gluten free" and "Yes" is hard-coded. This is consistent with the existing "Origin", "Type" and "Ingredients" labels, so it is informational only. | None required. |

## Checklist
- [x] Implementation matches the design exactly
- [x] All endpoints, parameters, and response shapes are correct (field added to the existing Pages API, read-only)
- [x] All error cases are handled as specified in design section 7 (no new error paths)
- [x] No silent failures or swallowed exceptions
- [x] All inputs are validated before use (Django BooleanField / checkbox form)
- [x] Passwords/secrets are never logged or returned
- [x] Authentication/authorization unchanged (public API as before)
- [x] No string-interpolated database queries
- [x] No sensitive data in error messages
- [x] Code matches the existing style (not verified by me with ruff; the Coder reports ruff passed)
- [x] Functions are small and single-purpose
- [x] No dead code or unnecessary complexity
- [x] Type annotations are present and correct (not applicable)
- [x] New team member could understand this in 6 months
- [x] Magic numbers/strings are extracted (not applicable)
- [x] Error messages are clear and actionable (not applicable)
- [x] Coder only modified files listed in the design's scope
- [x] Any out-of-scope change is documented (none)
- [x] Regression risk areas identified
- [x] Undocumented out-of-scope changes flagged (none)
- [ ] Runtime check passed (FAILED, see the critical finding)

Guidelines: the design lists none, and the Coder's searches found none. I did not run restricted searches, so no rule ids were checked.

## Regression risk areas
- `bakerydemo/breads/models.py` and migration `0012_breadpage_gluten_free.py`: the migration must apply to the existing `breads_breadpage` rows and backfill False. `makemigrations --check` must stay clean. `load_initial_data` and the fixture must load without error.
- `bakerydemo/templates/breads/bread_page.html`: with `gluten_free` True the label shows. With it False no label shows. The Origin, Type and Ingredients blocks must be unaffected.
- Pages API `GET /api/v2/pages/{id}/` must include `gluten_free`. `?fields=gluten_free` on the listing must work.
- Editor form: an unchecked box saves False and a ticked box saves True on create and edit (AC-1, AC-2).
