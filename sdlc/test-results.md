# Test results

## Summary
Passed: 24 | Failed: 0 | Skipped: 0 | Duration: 1.989s

Command (run from app/): `env DJANGO_SETTINGS_MODULE=bakerydemo.settings.test .venv/bin/python manage.py test -v 2`. The figures come from the last full run, which ended with `Ran 24 tests` and `OK`.

The `.venv` binaries were used because `uv run` resolves to the wrong environment here (see Non-blocking observations).

Build and lint checks, all run with `.venv` binaries:
- `ruff check .`: All checks passed.
- `ruff format --check .`: 48 files already formatted.
- `manage.py makemigrations --check --noinput`: No changes detected.
- `manage.py check`: no issues (printed at the end of the test run).

## Test cases
Only tests whose result lines I saw in the filtered verbose output are listed. The other new tests are included in the 24 passed (all `OK`), but I did not see their individual result lines in this filtered output, so I do not list them by name.

| Test | Status | New/Updated/Existing | Description |
|---|---|---|---|
| bakerydemo.breads.tests.test_gluten_free.GlutenFreeTest.test_ac7_makemigrations_check_detects_no_changes | ok | New | AC-7: makemigrations --check finds no further model changes |
| bakerydemo.breads.tests.test_gluten_free.GlutenFreeMigrationTest.test_ac6_existing_rows_get_false_after_migration | ok | New | AC-6: a row created at 0011 has gluten_free False after migrating to 0012 |
| bakerydemo.base.tests.test_home_page.HomePageRenderTest.test_homepage_renders | ok | Existing | Home page renders |
| bakerydemo.base.tests.test_seo.RobotsTxtTest.test_robots_txt_is_served | ok | Existing | robots.txt is served |
| bakerydemo.base.tests.test_seo.SeoMetadataRenderTest.test_canonical_and_open_graph_tags | ok | Existing | SEO tags |
| bakerydemo.base.tests.test_seo.SeoMetadataRenderTest.test_no_twitter_card_tags | ok | Existing | No Twitter card tags |
| bakerydemo.base.tests.test_sitemap.SitemapCacheTest.test_sitemap_is_cached | ok | Existing | Sitemap cache |
| bakerydemo.blog.tests.BlogPageTests.test_blog_index_page_renders | ok | Existing | Blog index renders |
| bakerydemo.blog.tests.BlogPageTests.test_get_posts_method | ok | Existing | Blog posts method |
| bakerydemo.blog.tests.BlogPageTests.test_tag_filtering | ok | Existing | Blog tag filtering |

The other new tests in test_gluten_free.py are counted in the 24 passed, which ended `OK`. They cover:
- the AC-1 model default and add view;
- the AC-2 edit form, publish with the box ticked, and publish with it unticked;
- the AC-3 label shown and AC-4 label hidden;
- the AC-5 API detail true, API detail default false, API listing with `fields=gluten_free`, and the 404 for an unknown id.

## Regression report
| Existing test | Result | Classification | Notes |
|---|---|---|---|
| base/tests (home page, SEO, sitemap) and blog tests | pass | PASSING | Untouched and green |

sdlc/test-baseline.txt holds a traceback ("No module named 'django'"), not test results, so it is treated as empty. There are no failures.

## Coverage areas
Covered:
- AC-1: model default and add view without the field.
- AC-2: edit form field, publish with the box ticked, publish with it unticked.
- AC-3 and AC-4: label shown or hidden on the detail page.
- AC-5: API detail true and false, listing with `fields`, and 404 for an unknown id.
- AC-6: migration 0011 to 0012 gives False on existing rows.
- AC-7: makemigrations --check.

Not covered:
- The `load_initial_data` smoke run for AC-6. The design only requires it to be unchanged.
- The DOM position of the label inside `.bread-detail__meta`.
- The runtime check against the live app (see below).

## Implementation bugs found
None

## Non-blocking observations
- [minor] Runtime check not re-run by me. The earlier failure (`uv run ./manage.py migrate` giving "Failed to spawn: ./manage.py") is an environment problem. manage.py is now mode 755 (`-rwxr-xr-x`) with shebang `#!/usr/bin/env python`. `uv run python -c 'import sys;print(sys.prefix)'` prints /home/maurodidio/ai-native-sdlc/.venv, not app/.venv, and no VIRTUAL_ENV or UV_ variables are set. So `uv run ./manage.py test` fails with `ModuleNotFoundError: No module named 'django'`. Expected: `uv run` uses app/.venv. This is outside the feature code, so the pipeline's runtime check should be re-run once uv resolves to app/.venv. The same code passes `manage.py check`, `makemigrations --check` and the full suite through app/.venv.
- [note] The AC-6 test hand-builds a raw BreadPage row (path, depth), so it depends on the wagtailcore column requirements.
- [note] A `load_initial_data` smoke test and a DOM-position assertion for the label could be added.

## Criterion references
Tests carry the AC-1 to AC-7 ids in their names (`test_ac1_...` to `test_ac7_...`).
