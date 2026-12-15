# Test results

## Summary
Passed: 115 | Failed: 0 | Skipped: 0 | Duration: 18.742s

(Full suite: `env DJANGO_SETTINGS_MODULE=bakerydemo.settings.test uv run python manage.py test`, run from `app/`. 39 of the 115 tests are the new cart tests, which ran on their own in 4.030s. `ruff check` and `ruff format --check` also passed.)

## Test cases
All tests are in `bakerydemo/cart/tests/test_cart.py`. All are New and all passed.

| Test | Status | New/Updated/Existing | Description |
|---|---|---|---|
| AddToCartTest.test_ac1_add_priced_bread_redirects_and_stores_line | PASS | New | AC-1: POST add returns 302 to /cart/. Session line is quantity 1, price 4.50. |
| AddToCartTest.test_ac1_cart_page_lists_item_and_header_count_is_one | PASS | New | AC-1: cart page lists the item and the header count is 1. |
| AddToCartTest.test_ac1_bread_page_has_add_form_for_priced_bread | PASS | New | AC-1: bread page has the add form. |
| AddToCartTest.test_ac1_bread_page_has_no_add_form_for_unpriced_bread | PASS | New | No add form for an unpriced bread. |
| AddToCartTest.test_ac1_bread_page_still_renders_title_and_price | PASS | New | Bread page still renders its title and price. |
| AddToCartTest.test_ac2_add_twice_increments_quantity_without_duplicate | PASS | New | AC-2: a second add gives quantity 2 on one line and honours `next`. Header count is 2. |
| AddToCartTest.test_ac2_listing_shows_one_form_per_priced_bread_none_for_unpriced | PASS | New | AC-2: listing page has one form per priced bread and none for the unpriced one. |
| AddToCartTest.test_header_icon_shows_zero_on_empty_cart | PASS | New | Header cart icon shows 0 on an empty cart. |
| AddToCartTest.test_add_clamps_quantity_at_99 | PASS | New | Adding at quantity 99 stays at 99. |
| AddToCartTest.test_price_snapshot_survives_price_change | PASS | New | A later price change does not alter the cart's unit price. |
| CartTotalsTest.test_ac3_totals_with_two_breads | PASS | New | AC-3: 2 x 4.50 + 1 x 3.00 gives a total of 12.00. |
| CartTotalsTest.test_ac3_update_to_zero_removes_line | PASS | New | AC-3: quantity 0 removes the line. |
| CartTotalsTest.test_ac3_negative_quantity_removes_line | PASS | New | AC-3: a negative quantity removes the line. |
| CartTotalsTest.test_ac3_remove_removes_line_and_recalculates_total | PASS | New | AC-3: remove deletes the line. Total becomes 3.00 and header count 1. |
| CartTotalsTest.test_ac3_update_quantity_changes_line_total | PASS | New | AC-3: quantity 3 gives a line total of 13.50. |
| CartTotalsTest.test_update_quantity_above_99_is_clamped | PASS | New | Quantity 500 is clamped to 99. |
| CartTotalsTest.test_remove_absent_line_is_harmless | PASS | New | Removing a line that is not in the cart still redirects. |
| CartPersistenceTest.test_ac4_items_survive_new_request_with_same_cookies | PASS | New | AC-4: items are still listed on a later request. |
| CartPersistenceTest.test_ac4_session_cookie_is_persistent | PASS | New | AC-4: `SESSION_EXPIRE_AT_BROWSER_CLOSE` is False and the cookie has max-age or expires. |
| CartPersistenceTest.test_ac4_new_client_with_copied_cookie_sees_items | PASS | New | AC-4: a new client with the copied cookie sees the items. |
| CartPersistenceTest.test_carts_are_isolated_between_clients | PASS | New | Clients do not share carts. |
| EmptyCartTest.test_ac5_empty_cart_shows_message_and_link_to_breads | PASS | New | AC-5: shows "Your cart is empty." and a link to the breads index. |
| EmptyCartTest.test_ac5_emptied_cart_shows_empty_state | PASS | New | AC-5: a cart emptied through an update shows the empty state. |
| CartErrorTest.test_add_unpriced_bread_returns_400 | PASS | New | Unpriced bread returns 400 with the design message. |
| CartErrorTest.test_add_unknown_id_returns_404 | PASS | New | Unknown id returns 404. |
| CartErrorTest.test_add_non_bread_page_returns_404 | PASS | New | A page that is not a BreadPage returns 404. |
| CartErrorTest.test_add_unpublished_bread_returns_404 | PASS | New | Unpublished bread returns 404. |
| CartErrorTest.test_get_on_mutating_endpoints_returns_405 | PASS | New | GET on add, update and remove returns 405. |
| CartErrorTest.test_post_on_cart_and_checkout_returns_405 | PASS | New | POST on the cart and checkout pages returns 405. |
| CartErrorTest.test_update_non_integer_quantity_returns_400 | PASS | New | Non-integer quantity returns 400 with the design message. |
| CartErrorTest.test_update_missing_quantity_returns_400 | PASS | New | Missing quantity returns 400. |
| CartErrorTest.test_update_line_not_in_cart_returns_404 | PASS | New | Update for a line not in the cart returns 404. |
| CartErrorTest.test_external_next_is_ignored | PASS | New | An external `next` redirects to /cart/. |
| CartErrorTest.test_protocol_relative_next_is_ignored | PASS | New | A `//evil.example/` `next` redirects to /cart/. |
| CartErrorTest.test_missing_csrf_token_returns_403 | PASS | New | Missing CSRF token returns 403. |
| CartErrorTest.test_corrupt_session_cart_is_treated_as_empty | PASS | New | Five kinds of corrupt cart data are treated as an empty cart. |
| CartErrorTest.test_unpublished_bread_is_dropped_from_cart_page | PASS | New | An unpublished bread is dropped from the cart page. |
| CheckoutTest.test_checkout_placeholder_returns_200 | PASS | New | Checkout placeholder returns 200. |
| CheckoutTest.test_cart_page_links_to_checkout_when_not_empty | PASS | New | A non-empty cart page links to checkout. |

## Regression report
| Existing test | Result | Classification | Notes |
|---|---|---|---|
| Existing suite (76 tests, including breads/test_price.py) | PASS | PASSING | The full suite of 115 tests is green: the 76 existing tests plus the 39 new ones. |

## Coverage areas
Covered:
- AC-1 to AC-5.
- Every error case in design section 7: 400, 403, 404, 405, unsafe `next`, corrupt session data and the 99 clamp.
- Header count at 0, 1 and 2.
- Price snapshot.
- Add forms on the bread page and the listing page.
- Isolation between clients.
- Checkout placeholder.

Not covered:
- No test calls the demo fixture load (`load_initial_data`).
- No test checks that the home page's shared listing card has no add form.
- No test checks that Origin, Type and Ingredients still render on the bread page.
- The runtime check was not run by this agent. All results come from the Django test suite.

## Implementation bugs found
None

## Non-blocking observations
- [note] Add a test for the `load_initial_data` demo fixture load.
- [note] Add a test that the home page's shared listing card has no add form.
- [note] Add an assertion that Origin, Type and Ingredients still render on the bread page.
- [note] Cart tests use the `max-age`/`expires` check on the session cookie. They do not simulate a real browser restart.
