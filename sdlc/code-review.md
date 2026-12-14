# Code review

## Verdict
REJECTED

## Summary
The code matches the design. models.py has the `gluten_free` BooleanField with `default=False` and `help_text`, a `FieldPanel` after `bread_type`, and a read-only `APIField` after `bread_type`. Migration 0012 is a single additive `AddField` that depends on `0011_alter_breadpage_body`, and its help_text matches the model. The template shows the conditional "Gluten free / Yes" entry with existing CSS classes only. No out-of-scope files were changed. However, sdlc/runtime-check.md reports FAILED. The setup step `uv run ./manage.py migrate --noinput` failed with `ModuleNotFoundError: No module named 'django'`. The instructions treat the runtime check as ground truth, so the application was never started and no probe ran. The cause looks environmental, because the Coder also reported that `uv run` could not find django or ruff. It is still a blocking finding until the runtime check passes. No new client-side calls were added, so there is nothing to trace for routing.

## Findings
| Severity | File | Line / area | Issue | Suggested fix |
|---|---|---|---|---|
| critical | sdlc/runtime-check.md | setup step `uv run ./manage.py migrate --noinput` | Runtime check FAILED: `ModuleNotFoundError: No module named 'django'`. The migration and the page rendering were never exercised against the running app. | Fix the environment so `uv run` resolves the project venv (run `uv pip install -r requirements/development.txt` in `app/`, or use the `.venv` interpreter). Re-run the runtime check and confirm that `migrate` applies 0012 cleanly. |
| minor | sdlc/build-summary.md | Assumptions | The Coder did not run `search_restricted`, so company guidelines were not checked beyond the design's "none found". | Run a guideline search on the next pass. |
| nit | bakerydemo/breads/migrations/0012_breadpage_gluten_free.py | whole file | The migration was written by hand instead of generated. The content is correct and `makemigrations --check` reported no changes. | None needed. |

## Checklist
- [x] Implementation matches the design exactly
- [x] All endpoints, parameters, and response shapes are correct (API field is read-only)
- [x] All error cases are handled as specified in design section 7 (none new)
- [x] No silent failures or swallowed exceptions
- [x] All inputs are validated before use (a boolean cannot fail form validation)
- [x] Passwords/secrets are never logged or returned
- [x] Authentication/authorization unchanged (public read API, no writes)
- [x] No string-interpolated database queries
- [x] No sensitive data in error messages
- [x] Code matches the existing style (the Coder reports ruff check and format passed)
- [x] Functions are small and single-purpose
- [x] No dead code or unnecessary complexity
- [x] Type annotations are not applicable (Django model field)
- [x] Maintainable; the label text is simple template markup
- [x] No magic numbers
- [x] Error messages are not applicable
- [x] Only files in the design's scope were modified (the test files are the Tester's job)
- [x] No undocumented out-of-scope changes
- [ ] Runtime check passed (FAILED, environmental)

## Regression risk areas
- bakerydemo/breads/models.py: BreadPage content_panels and api_fields. Check the editor form, the Pages API detail and list with `fields=gluten_free`, and that `gluten_free` is False by default.
- bakerydemo/breads/migrations/0012_breadpage_gluten_free.py: apply on existing data, run `makemigrations --check`, and check that fixtures and `load_initial_data` still load.
- bakerydemo/templates/breads/bread_page.html: the label appears only when True. It must not appear when False, and the Origin, Type and Ingredients blocks must be unchanged.
