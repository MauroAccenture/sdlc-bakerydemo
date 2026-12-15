# QA review

## Verdict
REJECTED

## Regression verdict
CLEAN — no regressions. The baseline (76 tests, all OK) has no failures. The full suite ran 115 tests with 0 failures, so the 76 existing tests still pass.

## Coverage audit
| Endpoint / scenario | Tested? | Test name |
|---|---|---|
| AC-1 add priced bread: 302, session line quantity 1, price 4.50 | Yes | AddToCartTest.test_ac1_add_priced_bread_redirects_and_stores_line |
| AC-1 cart page lists item, header count 1 | Yes | test_ac1_cart_page_lists_item_and_header_count_is_one |
| AC-1 bread page has add form (priced), none for unpriced | Yes | test_ac1_bread_page_has_add_form_for_priced_bread, test_ac1_bread_page_has_no_add_form_for_unpriced_bread |
| AC-2 add twice: quantity 2, one line, `next` honoured, header count 2 | Yes | test_ac2_add_twice_increments_quantity_without_duplicate |
| Listing page: one form per priced bread, none for unpriced | Yes | test_ac2_listing_shows_one_form_per_priced_bread_none_for_unpriced |
| AC-3 totals (2 x 4.50 + 1 x 3.00 = 12.00) | Yes | CartTotalsTest.test_ac3_totals_with_two_breads |
| AC-3 update to 0 removes the line; negative quantity removes the line | Yes | test_ac3_update_to_zero_removes_line, test_ac3_negative_quantity_removes_line |
| AC-3 remove recalculates total to 3.00 | Yes | test_ac3_remove_removes_line_and_recalculates_total |
| AC-3 update to 3 gives line total 13.50 | Yes | test_ac3_update_quantity_changes_line_total |
| AC-4 items persist with the same cookie; cookie is persistent | Yes | CartPersistenceTest.* (3 tests; source not fully visible, taken from the results table) |
| AC-5 empty-state message and link to the breads index | Yes | EmptyCartTest.* |
| Error: unpriced bread returns 400 | Yes | test_add_unpriced_bread_returns_400 |
| Error: unknown id returns 404 | Yes | test_add_unknown_id_returns_404 |
| Error: GET on add, update or remove returns 405 | Yes | test_get_on_mutating_endpoints_returns_405 |
| Error: update with non-integer quantity returns 400 | Yes | test_update_non_integer_quantity_returns_400 |
| Error: update for an absent line returns 404 | Yes | test_update_line_not_in_cart_returns_404 |
| Error: external `next` redirects to /cart/ | Yes | test_external_next_is_ignored, test_protocol_relative_next_is_ignored |
| Error: quantity 500 clamped to 99 | Yes | test_update_quantity_above_99_is_clamped, test_add_clamps_quantity_at_99 |
| Extra: CSRF 403, corrupt session, unpublished bread, non-bread page, checkout | Yes | corresponding tests in CartErrorTest and CheckoutTest |
| Price snapshot | Yes | test_price_snapshot_survives_price_change |
| Header icon on the home page with count 0 | Partial | The test uses the breads index page, not the home page. The runtime probe `home-has-header-cart` only checks for HTTP 200. |
| The shared listing card on the home page has no add form | **No** | None. The Tester lists it as "Not covered". |

Runtime check: PASSED. It probed GET /cart/, GET /, the 405s on add, update and remove, and GET /cart/checkout/. It did not exercise POST flows or the header content.

## Test quality assessment
The tests are well structured. They use a shared `WagtailPageTestCase` base with `setUpTestData` fixtures and a fresh client per test, so they do not depend on order. The assertions check session contents, redirect targets, rendered totals and the header count, not just status codes. Mocking is minimal and the tests use real views and sessions. The one weak spot is AC-4, which checks cookie attributes and does not simulate a real browser restart. The Tester noted this. The code-review item about a tampered `NaN` or `Infinity` `unit_price` is untested. It is minor and only reachable with a corrupt session store.

## Gaps identified
Required by the design's testing strategy (counts toward F, so it blocks approval):
- The shared listing card on the home page has no add form. Add a test that GETs the home page, which includes cards from the shared listing include. It should assert that no `reverse("cart:add", ...)` action appears and that "Add to cart" is absent.

Informational:
- Header cart icon with count 0 on the home page. The current test uses the breads index page. Add the same assertion for the home page `/`.
- The `load_initial_data` fixture load is not tested.
- Origin, Type and Ingredients rendering on the bread page is not asserted.
- A tampered `unit_price` of `NaN` or `Infinity` is not tested. Code review rated it minor.
- I could not read the end of test_cart.py because the read was truncated. The persistence, empty-cart, error and checkout tests are verified only through the Tester's results table.

## Implementation bugs
None found. The Tester reports none, and the runtime check PASSED. The two code-review findings are minor and not counted in B.

## Recommendation
Do not merge yet. R is CLEAN, E is 100% (all listed error cases are covered) and B is 0. F is 1, because the design's testing strategy requires a test that the home page's shared listing card has no add form, and none exists. Add that test and a home-page header count 0 assertion, then resubmit. The change should then be approvable.
