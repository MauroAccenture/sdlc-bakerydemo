from decimal import Decimal
from unittest import mock

from django.contrib.auth import get_user_model
from django.db import DatabaseError
from django.test import Client
from django.urls import reverse

from bakerydemo.breads.models import BreadPage
from bakerydemo.cart.tests.test_cart import header_count, page_text
from bakerydemo.cart.tests.test_checkout import ADDRESS_NAMES, BILLING, DELIVERY
from bakerydemo.cart.tests.test_checkout_payment import (
    FailingProvider,
    PaymentCheckoutBase,
)
from bakerydemo.orders.models import Order, OrderItem
from bakerydemo.payments import register_provider


class OrdersBase(PaymentCheckoutBase):
    def place(self):
        self.with_item()
        return self.valid_post()

    def confirmation_url(self, order):
        return reverse("cart:order_confirmation", args=[order.order_number])


class OrderCreationTest(OrdersBase):
    def test_ac1_valid_post_creates_completed_paid_order_with_item(self):
        self.place()
        self.assertEqual(Order.objects.count(), 1)
        order = Order.objects.get()
        self.assertEqual(order.status, "completed")
        self.assertEqual(order.payment_status, "paid")
        self.assertTrue(order.order_number.startswith("BK-"))
        self.assertEqual(order.total, Decimal("4.50"))
        item = order.items.get()
        self.assertEqual(item.bread_name, "Priced loaf")
        self.assertEqual(item.unit_price, Decimal("4.50"))
        self.assertEqual(item.quantity, 1)
        self.assertEqual(item.line_total, Decimal("4.50"))

    def test_ac1_multi_quantity_line_and_total_is_sum_of_lines(self):
        for _ in range(3):
            self.add(self.priced)
        self.add(self.second)
        self.valid_post()
        order = Order.objects.get()
        items = {i.bread_name: i for i in order.items.all()}
        self.assertEqual(len(items), 2)
        self.assertEqual(items["Priced loaf"].quantity, 3)
        self.assertEqual(items["Priced loaf"].unit_price, Decimal("4.50"))
        self.assertEqual(items["Priced loaf"].line_total, Decimal("13.50"))
        self.assertEqual(items["Second loaf"].line_total, Decimal("3.00"))
        self.assertEqual(order.total, Decimal("16.50"))
        self.assertEqual(order.total, sum(i.line_total for i in items.values()))

    def test_ac1_same_as_billing_copies_billing_into_delivery(self):
        self.place()
        order = Order.objects.get()
        for name in ADDRESS_NAMES:
            self.assertEqual(
                getattr(order, f"delivery_{name}"), BILLING[f"billing_{name}"]
            )

    def test_ac1_distinct_delivery_address_is_kept(self):
        self.with_item()
        self.post(**BILLING, **DELIVERY, payment_method="paypal")
        order = Order.objects.get()
        self.assertEqual(order.billing_city, "London")
        self.assertEqual(order.delivery_city, "Paris")
        self.assertEqual(order.delivery_last_name, "Hopper")

    def test_ac1_two_orders_get_distinct_order_numbers(self):
        self.place()
        self.place()
        numbers = set(Order.objects.values_list("order_number", flat=True))
        self.assertEqual(len(numbers), 2)
        self.assertTrue(all(n.startswith("BK-") for n in numbers))


class OrderConfirmationTest(OrdersBase):
    def test_ac2_redirects_to_confirmation_url(self):
        response = self.place()
        order = Order.objects.get()
        self.assertRedirects(
            response, self.confirmation_url(order), fetch_redirect_response=False
        )

    def test_ac2_confirmation_shows_message_number_and_home_link(self):
        response = self.place()
        order = Order.objects.get()
        page = self.client.get(response["Location"])
        self.assertEqual(page.status_code, 200)
        text = page_text(page)
        self.assertIn("Your order has been placed.", text)
        self.assertContains(
            page,
            f"<p>Order number: <strong>{order.order_number}</strong></p>",
            html=True,
        )
        self.assertContains(page, '<a href="/">Back to the home page</a>', html=True)

    def test_ac2_other_session_is_redirected_home(self):
        self.place()
        order = Order.objects.get()
        response = Client().get(self.confirmation_url(order))
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response["Location"], "/")

    def test_ac2_unknown_order_number_redirects_home(self):
        self.place()
        response = self.client.get(
            reverse("cart:order_confirmation", args=["BK-UNKNOWN1"])
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response["Location"], "/")

    def test_ac2_confirmation_without_any_order_redirects_home(self):
        response = self.client.get(
            reverse("cart:order_confirmation", args=["BK-ABCDEFGH"])
        )
        self.assertEqual(response["Location"], "/")

    def test_confirmation_post_returns_405(self):
        response = self.place()
        self.assertEqual(self.client.post(response["Location"]).status_code, 405)

    def test_ac2_confirmation_lists_item_prices(self):
        response = self.place()
        text = page_text(self.client.get(response["Location"]))
        self.assertIn("Priced loaf", text)
        self.assertIn("€4.50", text)


class CartClearedTest(OrdersBase):
    def test_ac3_cart_session_is_empty_after_order(self):
        self.place()
        self.assertNotIn(str(self.priced.pk), self.cart_session())
        self.assertEqual(self.cart_session(), {})

    def test_ac3_header_count_is_zero_after_order(self):
        self.place()
        response = self.client.get(reverse("cart:cart"))
        self.assertEqual(header_count(response), 0)

    def test_ac3_header_count_before_order_was_nonzero(self):
        self.with_item()
        self.assertEqual(header_count(self.client.get(reverse("cart:cart"))), 1)


class NoOrderOnFailureTest(OrdersBase):
    def assert_nothing_saved_and_cart_kept(self):
        self.assertEqual(Order.objects.count(), 0)
        self.assertEqual(OrderItem.objects.count(), 0)
        self.assertIn(str(self.priced.pk), self.cart_session())

    def test_ac4_invalid_form_creates_nothing_and_keeps_cart(self):
        self.with_item()
        response = self.blank_post()
        self.assertEqual(response.status_code, 200)
        self.assert_nothing_saved_and_cart_kept()

    def test_ac4_payment_failure_creates_nothing_and_keeps_cart(self):
        register_provider(FailingProvider)
        self.with_item()
        response = self.valid_post(method="fake")
        self.assertEqual(response.status_code, 200)
        self.assertIn("Payment could not be processed", page_text(response))
        self.assert_nothing_saved_and_cart_kept()

    def test_ac4_database_error_rolls_back_and_keeps_cart(self):
        self.with_item()
        with mock.patch.object(
            OrderItem.objects, "bulk_create", side_effect=DatabaseError("boom")
        ):
            response = self.valid_post()
        self.assertEqual(response.status_code, 200)
        self.assertIn("We could not save your order.", page_text(response))
        self.assert_nothing_saved_and_cart_kept()
        self.assertNotIn("last_order_number", self.client.session)

    def test_ac4_failed_attempt_then_retry_succeeds(self):
        self.with_item()
        with mock.patch.object(
            OrderItem.objects, "bulk_create", side_effect=DatabaseError("boom")
        ):
            self.valid_post()
        response = self.valid_post()
        self.assertEqual(response.status_code, 302)
        self.assertEqual(Order.objects.count(), 1)
        self.assertEqual(OrderItem.objects.count(), 1)


class PriceSnapshotTest(OrdersBase):
    def change_price(self, price):
        page = BreadPage.objects.get(pk=self.priced.pk)
        page.price = price
        page.save()

    def test_ac5_item_keeps_price_after_bread_price_change(self):
        response = self.place()
        self.change_price(Decimal("9.99"))
        item = OrderItem.objects.get()
        self.assertEqual(item.unit_price, Decimal("4.50"))
        self.assertEqual(item.line_total, Decimal("4.50"))
        self.assertEqual(Order.objects.get().total, Decimal("4.50"))
        text = page_text(self.client.get(response["Location"]))
        self.assertIn("€4.50", text)
        self.assertNotIn("9.99", text)

    def test_ac5_item_keeps_name_after_bread_title_change(self):
        self.place()
        page = BreadPage.objects.get(pk=self.priced.pk)
        page.title = "Renamed loaf"
        page.save()
        self.assertEqual(OrderItem.objects.get().bread_name, "Priced loaf")

    def test_ac5_admin_inspect_still_renders_after_price_change(self):
        self.place()
        order = Order.objects.get()
        self.change_price(Decimal("9.99"))
        admin = get_user_model().objects.create_superuser(
            "admin-ord", "admin-ord@example.com", "pw"
        )
        self.client.force_login(admin)
        response = self.client.get(reverse("orders:inspect", args=[order.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertIn(order.order_number, page_text(response))
