from django.test import Client
from django.urls import reverse

from bakerydemo.cart.tests.test_cart import CartTestBase, page_text

EMPTY_CART_MESSAGE = "Your cart is empty. Add some items before checking out."

BILLING = {
    "billing_first_name": "Ada",
    "billing_last_name": "Lovelace",
    "billing_email": "ada@example.com",
    "billing_address_line1": "1 Bread St",
    "billing_city": "London",
    "billing_postal_code": "EC1A 1AA",
    "billing_country": "UK",
}
DELIVERY = {
    "delivery_first_name": "Grace",
    "delivery_last_name": "Hopper",
    "delivery_address_line1": "2 Flour Rd",
    "delivery_city": "Paris",
    "delivery_postal_code": "75001",
    "delivery_country": "FR",
}
ADDRESS_NAMES = (
    "first_name",
    "last_name",
    "address_line1",
    "city",
    "postal_code",
    "country",
)
REQUIRED = "This field is required."
CHECKOUT_URL = reverse("cart:checkout")


class CheckoutTestBase(CartTestBase):
    url = CHECKOUT_URL

    def with_item(self):
        self.add(self.priced)

    def post(self, **data):
        return self.client.post(self.url, data)

    def blank_post(self):
        # A browser submits every field, blank ones as empty strings.
        data = {f"billing_{n}": "" for n in ("first_name", "last_name", "email")}
        data.update({f"billing_{n}": "" for n in ADDRESS_NAMES[2:]})
        data.update({f"delivery_{n}": "" for n in ADDRESS_NAMES})
        data["payment_method"] = ""
        return self.post(**data)

    def errors(self, response):
        return response.context["form"].errors


class CheckoutGetTest(CheckoutTestBase):
    def test_ac1_get_with_item_renders_sections_and_summary(self):
        self.with_item()
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "cart/checkout.html")
        text = page_text(response)
        for expected in (
            "Billing",
            "Delivery",
            "Payment method",
            "Order summary",
            "Priced loaf",
            "€4.50",
        ):
            self.assertIn(expected, text)

    def test_ac5_payment_section_lists_paypal(self):
        self.with_item()
        response = self.client.get(self.url)
        self.assertContains(response, 'value="paypal"')
        self.assertContains(response, "PayPal")

    def test_ac1_order_summary_total_for_two_breads(self):
        self.add(self.priced)
        self.add(self.priced)
        self.add(self.second)
        text = page_text(self.client.get(self.url))
        self.assertIn("€9.00", text)
        self.assertIn("€12.00", text)

    def test_cart_page_still_links_to_checkout(self):
        self.with_item()
        response = self.client.get(reverse("cart:cart"))
        self.assertContains(response, "Proceed to checkout")
        self.assertContains(response, self.url)


class CheckoutEmptyCartTest(CheckoutTestBase):
    def test_ac4_get_empty_cart_redirects_to_cart(self):
        response = self.client.get(self.url)
        self.assertRedirects(
            response, reverse("cart:cart"), fetch_redirect_response=False
        )

    def test_ac4_get_empty_cart_shows_message(self):
        response = self.client.get(self.url, follow=True)
        self.assertRedirects(response, reverse("cart:cart"))
        self.assertIn(EMPTY_CART_MESSAGE, page_text(response))

    def test_ac4_post_empty_cart_redirects_without_saving(self):
        response = self.post(**BILLING, same_as_billing="on", payment_method="paypal")
        self.assertRedirects(
            response, reverse("cart:cart"), fetch_redirect_response=False
        )
        self.assertNotIn("checkout", self.client.session)

    def test_ac4_post_empty_cart_follow_shows_message(self):
        response = self.client.post(self.url, BILLING, follow=True)
        self.assertIn(EMPTY_CART_MESSAGE, page_text(response))


class CheckoutValidationTest(CheckoutTestBase):
    def valid(self, **overrides):
        return {
            **BILLING,
            "same_as_billing": "on",
            "payment_method": "paypal",
            **overrides,
        }

    def test_ac2_empty_post_rejects_and_flags_every_required_field(self):
        self.with_item()
        response = self.blank_post()
        self.assertEqual(response.status_code, 200)
        self.assertNotIn("checkout", self.client.session)
        errors = self.errors(response)
        expected = (
            [f"billing_{n}" for n in ("first_name", "last_name", "email")]
            + [f"billing_{n}" for n in ADDRESS_NAMES[2:]]
            + [f"delivery_{n}" for n in ADDRESS_NAMES]
            + ["payment_method"]
        )
        self.assertEqual(len(expected), 14)
        for name in expected:
            self.assertIn(name, errors, name)
            self.assertIn(REQUIRED, errors[name])
        self.assertNotIn("same_as_billing", errors)

    def test_ac2_error_messages_are_rendered_in_page(self):
        self.with_item()
        response = self.blank_post()
        self.assertContains(response, 'class="errorlist"')
        self.assertContains(response, REQUIRED)

    def test_ac2_empty_post_with_checkbox_has_no_delivery_errors(self):
        self.with_item()
        response = self.post(same_as_billing="on")
        self.assertEqual(response.status_code, 200)
        errors = self.errors(response)
        for name in ADDRESS_NAMES:
            self.assertNotIn(f"delivery_{name}", errors)
        self.assertIn("billing_first_name", errors)
        self.assertIn("payment_method", errors)

    def test_ac2_whitespace_only_value_is_required_error(self):
        self.with_item()
        response = self.post(**self.valid(billing_city="   "))
        self.assertEqual(response.status_code, 200)
        self.assertIn(REQUIRED, self.errors(response)["billing_city"])

    def test_ac2_invalid_email_shows_error(self):
        self.with_item()
        response = self.post(**self.valid(billing_email="not-an-email"))
        self.assertEqual(response.status_code, 200)
        self.assertIn(
            "Enter a valid email address.", self.errors(response)["billing_email"]
        )
        self.assertNotIn("checkout", self.client.session)

    def test_unticked_with_blank_delivery_requires_each_delivery_field(self):
        self.with_item()
        response = self.post(**BILLING, payment_method="paypal")
        self.assertEqual(response.status_code, 200)
        errors = self.errors(response)
        for name in ADDRESS_NAMES:
            self.assertIn(REQUIRED, errors[f"delivery_{name}"])
        self.assertNotIn("checkout", self.client.session)

    def test_payment_method_not_paypal_is_rejected(self):
        self.with_item()
        response = self.post(**self.valid(payment_method="card"))
        self.assertEqual(response.status_code, 200)
        self.assertIn(
            "Select a valid choice", self.errors(response)["payment_method"][0]
        )

    def test_payment_method_missing_is_rejected(self):
        self.with_item()
        data = self.valid()
        del data["payment_method"]
        response = self.post(**data)
        self.assertIn(REQUIRED, self.errors(response)["payment_method"])

    def test_field_over_max_length_is_rejected(self):
        self.with_item()
        response = self.post(**self.valid(billing_first_name="a" * 101))
        self.assertEqual(response.status_code, 200)
        self.assertIn("billing_first_name", self.errors(response))

    def test_field_at_max_length_is_accepted(self):
        self.with_item()
        response = self.post(**self.valid(billing_first_name="a" * 100))
        self.assertEqual(response.status_code, 302)


class CheckoutSubmitTest(CheckoutTestBase):
    def test_ac3_same_as_billing_copies_billing_to_delivery(self):
        self.with_item()
        response = self.post(**BILLING, same_as_billing="on", payment_method="paypal")
        self.assertRedirects(
            response, reverse("cart:order_confirmation"), fetch_redirect_response=False
        )
        saved = self.client.session["checkout"]
        for name in ADDRESS_NAMES:
            self.assertEqual(saved[f"delivery_{name}"], BILLING[f"billing_{name}"])
        self.assertEqual(saved["delivery_city"], "London")
        self.assertEqual(saved["payment_method"], "paypal")
        self.assertTrue(saved["same_as_billing"])

    def test_ac3_billing_wins_over_differing_delivery_values(self):
        self.with_item()
        response = self.post(
            **BILLING, **DELIVERY, same_as_billing="on", payment_method="paypal"
        )
        self.assertEqual(response.status_code, 302)
        saved = self.client.session["checkout"]
        for name in ADDRESS_NAMES:
            self.assertEqual(saved[f"delivery_{name}"], BILLING[f"billing_{name}"])

    def test_unticked_with_complete_delivery_keeps_delivery(self):
        self.with_item()
        response = self.post(**BILLING, **DELIVERY, payment_method="paypal")
        self.assertRedirects(
            response, reverse("cart:order_confirmation"), fetch_redirect_response=False
        )
        saved = self.client.session["checkout"]
        for name in ADDRESS_NAMES:
            self.assertEqual(saved[f"delivery_{name}"], DELIVERY[f"delivery_{name}"])
        self.assertFalse(saved["same_as_billing"])

    def test_valid_post_follow_shows_confirmation_and_prefills(self):
        self.with_item()
        response = self.client.post(
            self.url,
            {**BILLING, **DELIVERY, "payment_method": "paypal"},
            follow=True,
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn("Your order has been placed.", page_text(response))
        response = self.client.get(self.url)
        self.assertRedirects(response, reverse("cart:cart"))
        self.assertEqual(
            self.client.session["checkout"]["billing_last_name"], "Lovelace"
        )

    def test_valid_post_clears_cart(self):
        self.with_item()
        self.post(**BILLING, same_as_billing="on", payment_method="paypal")
        self.assertNotIn(str(self.priced.pk), self.cart_session())


class CheckoutHttpTest(CheckoutTestBase):
    def test_post_without_csrf_token_returns_403(self):
        self.with_item()
        client = Client(enforce_csrf_checks=True)
        response = client.post(self.url, {**BILLING, "payment_method": "paypal"})
        self.assertEqual(response.status_code, 403)

    def test_put_and_delete_return_405(self):
        self.with_item()
        self.assertEqual(self.client.put(self.url).status_code, 405)
        self.assertEqual(self.client.delete(self.url).status_code, 405)
