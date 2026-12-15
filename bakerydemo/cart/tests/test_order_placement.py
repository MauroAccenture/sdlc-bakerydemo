from decimal import Decimal
from unittest import mock

from django.urls import reverse

from bakerydemo.breads.models import BreadPage
from bakerydemo.cart.models import Order, OrderItem
from bakerydemo.cart.tests.test_cart import header_count, page_text
from bakerydemo.cart.tests.test_checkout import BILLING, CheckoutTestBase
from bakerydemo.payments import PaymentResult
from bakerydemo.payments.mock_paypal import MockPayPalProvider

CONFIRMATION_URL = reverse("cart:order_confirmation")


class OrderPlacementBase(CheckoutTestBase):
    def fill_cart(self):
        self.add(self.priced)
        self.add(self.priced)
        self.add(self.second)

    def place(self, **overrides):
        data = {
            **BILLING,
            "same_as_billing": "on",
            "payment_method": "paypal",
            **overrides,
        }
        return self.post(**data)


class OrderCreationTest(OrderPlacementBase):
    def test_ac1_valid_post_creates_order_and_items_with_snapshots(self):
        self.fill_cart()
        response = self.place()
        self.assertRedirects(response, CONFIRMATION_URL, fetch_redirect_response=False)
        self.assertEqual(Order.objects.count(), 1)
        self.assertEqual(OrderItem.objects.count(), 2)
        order = Order.objects.get()
        items = {item.bread_name: item for item in order.items.all()}
        priced = items["Priced loaf"]
        self.assertEqual(priced.unit_price, Decimal("4.50"))
        self.assertEqual(priced.quantity, 2)
        self.assertEqual(priced.line_total, Decimal("9.00"))
        second = items["Second loaf"]
        self.assertEqual(second.unit_price, Decimal("3.00"))
        self.assertEqual(second.quantity, 1)
        self.assertEqual(second.line_total, Decimal("3.00"))
        self.assertEqual(order.total, Decimal("12.00"))
        self.assertEqual(sum(i.line_total for i in items.values()), order.total)

    def test_ac1_single_item_order_creates_one_order_item(self):
        self.with_item()
        self.place()
        self.assertEqual(OrderItem.objects.count(), 1)
        self.assertEqual(Order.objects.get().total, Decimal("4.50"))

    def test_ac1_order_item_str_shows_quantity_and_name(self):
        self.with_item()
        self.place()
        self.assertEqual(str(OrderItem.objects.get()), "1 x Priced loaf")


class ConfirmationPageTest(OrderPlacementBase):
    def test_ac2_confirmation_shows_message_order_number_and_home_link(self):
        self.fill_cart()
        response = self.place()
        response = self.client.get(response["Location"])
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "cart/order_confirmation.html")
        order = Order.objects.get()
        text = page_text(response)
        self.assertIn("Thank you for your order", text)
        self.assertIn("Your order has been placed.", text)
        self.assertIn(order.order_number, text)
        self.assertContains(response, 'href="/"')

    def test_ac2_confirmation_without_session_order_redirects_to_cart(self):
        response = self.client.get(CONFIRMATION_URL)
        self.assertRedirects(
            response, reverse("cart:cart"), fetch_redirect_response=False
        )

    def test_confirmation_with_unknown_order_number_redirects_to_cart(self):
        session = self.client.session
        session["last_order_number"] = "BK-999999"
        session.save()
        response = self.client.get(CONFIRMATION_URL)
        self.assertRedirects(
            response, reverse("cart:cart"), fetch_redirect_response=False
        )

    def test_confirmation_post_returns_405(self):
        self.with_item()
        self.place()
        self.assertEqual(self.client.post(CONFIRMATION_URL).status_code, 405)


class CartClearingTest(OrderPlacementBase):
    def test_ac3_cart_empty_and_header_count_zero_after_order(self):
        self.fill_cart()
        self.place()
        self.assertEqual(self.cart_session(), {})
        response = self.client.get(reverse("cart:cart"))
        self.assertEqual(header_count(response), 0)

    def test_ac3_header_count_zero_on_other_page_after_order(self):
        self.with_item()
        self.place()
        response = self.client.get(self.index.url)
        self.assertEqual(header_count(response), 0)

    def test_ac3_checkout_after_order_redirects_to_cart(self):
        self.with_item()
        self.place()
        response = self.client.get(self.url)
        self.assertRedirects(
            response, reverse("cart:cart"), fetch_redirect_response=False
        )


class FailureKeepsCartTest(OrderPlacementBase):
    def test_ac4_invalid_form_creates_nothing_and_keeps_cart(self):
        self.fill_cart()
        response = self.place(billing_email="nope")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Order.objects.count(), 0)
        self.assertEqual(OrderItem.objects.count(), 0)
        self.assertEqual(len(self.cart_session()), 2)
        self.assertEqual(header_count(self.client.get(reverse("cart:cart"))), 3)

    def test_ac4_payment_failure_creates_nothing_and_keeps_cart(self):
        self.fill_cart()
        failed = PaymentResult(False, "failed", "", "paypal", "declined")
        with mock.patch.object(MockPayPalProvider, "charge", return_value=failed):
            response = self.place()
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Order.objects.count(), 0)
        self.assertEqual(OrderItem.objects.count(), 0)
        self.assertEqual(len(self.cart_session()), 2)
        self.assertNotIn("last_order_number", self.client.session)
        self.assertIn("Payment could not be processed", page_text(response))

    def test_ac4_item_creation_error_rolls_back_order_and_keeps_cart(self):
        self.fill_cart()
        with mock.patch.object(
            OrderItem.objects, "bulk_create", side_effect=RuntimeError("db down")
        ):
            with self.assertRaises(RuntimeError):
                self.place()
        self.assertEqual(Order.objects.count(), 0)
        self.assertEqual(OrderItem.objects.count(), 0)
        self.assertEqual(len(self.cart_session()), 2)
        self.assertNotIn("last_order_number", self.client.session)


class SnapshotTest(OrderPlacementBase):
    def test_ac5_price_change_does_not_alter_order_items_or_lines(self):
        self.with_item()
        self.place()
        order = Order.objects.get()
        lines_before = list(order.lines)
        page = BreadPage.objects.get(pk=self.priced.pk)
        page.price = Decimal("9.99")
        page.save()
        item = OrderItem.objects.get()
        self.assertEqual(item.unit_price, Decimal("4.50"))
        self.assertEqual(item.line_total, Decimal("4.50"))
        order.refresh_from_db()
        self.assertEqual(order.lines, lines_before)
        self.assertEqual(order.total, Decimal("4.50"))

    def test_ac5_deleting_order_cascades_to_items(self):
        self.with_item()
        self.place()
        Order.objects.get().delete()
        self.assertEqual(OrderItem.objects.count(), 0)
