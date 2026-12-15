import re
from decimal import Decimal
from unittest import mock

from django.contrib.auth import get_user_model
from django.db import DatabaseError
from django.test import Client
from django.urls import reverse

from bakerydemo.breads.models import BreadPage
from bakerydemo.cart.session_cart import Cart
from bakerydemo.cart.tests.test_cart import header_count, page_text
from bakerydemo.cart.tests.test_checkout import BILLING, DELIVERY, CheckoutTestBase
from bakerydemo.orders.models import Order, OrderItem
from bakerydemo.payments import PaymentProvider, PaymentResult, register_provider
from bakerydemo.payments import registry as registry_module

ORDER_NUMBER_RE = re.compile(r"^BK-[A-Z0-9]{8}$")


class FailingProvider(PaymentProvider):
    key = "failing"
    label = "Failing"

    def charge(self, amount, currency, description):
        return PaymentResult(False, "failed", "", self.key, "declined")


class OrdersTestBase(CheckoutTestBase):
    def setUp(self):
        super().setUp()
        saved = dict(registry_module._PROVIDERS)
        self.addCleanup(self._restore, saved)

    @staticmethod
    def _restore(saved):
        registry_module._PROVIDERS.clear()
        registry_module._PROVIDERS.update(saved)

    def valid_post(self, **extra):
        data = {**BILLING, "same_as_billing": "on", "payment_method": "paypal"}
        data.update(extra)
        return self.post(**data)

    def confirmation_url(self, order):
        return reverse("cart:order_confirmation", args=[order.order_number])


class OrderCreationTest(OrdersTestBase):
    def test_ac1_valid_post_creates_one_completed_paid_order(self):
        self.with_item()
        self.valid_post()
        self.assertEqual(Order.objects.count(), 1)
        order = Order.objects.get()
        self.assertEqual(order.status, "completed")
        self.assertEqual(order.payment_status, "paid")
        self.assertRegex(order.order_number, ORDER_NUMBER_RE)
        self.assertEqual(order.total, Decimal("4.50"))

    def test_ac1_order_items_snapshot_name_price_quantity_total(self):
        self.add(self.priced)
        self.add(self.second)
        self.valid_post()
        order = Order.objects.get()
        items = {i.bread_name: i for i in order.items.all()}
        self.assertEqual(len(items), 2)
        self.assertEqual(items["Priced loaf"].unit_price, Decimal("4.50"))
        self.assertEqual(items["Priced loaf"].quantity, 1)
        self.assertEqual(items["Priced loaf"].line_total, Decimal("4.50"))
        self.assertEqual(items["Second loaf"].unit_price, Decimal("3.00"))
        self.assertEqual(order.total, Decimal("7.50"))
        self.assertEqual(
            order.total, sum((i.line_total for i in items.values()), Decimal("0"))
        )

    def test_ac1_multi_quantity_line_total_is_unit_times_quantity(self):
        for _ in range(3):
            self.add(self.priced)
        self.valid_post()
        item = OrderItem.objects.get()
        self.assertEqual(item.quantity, 3)
        self.assertEqual(item.unit_price, Decimal("4.50"))
        self.assertEqual(item.line_total, Decimal("13.50"))
        self.assertEqual(Order.objects.get().total, Decimal("13.50"))

    def test_ac1_same_as_billing_copies_billing_into_delivery(self):
        self.with_item()
        self.valid_post()
        order = Order.objects.get()
        self.assertEqual(order.delivery_first_name, "Ada")
        self.assertEqual(order.delivery_city, "London")
        self.assertEqual(order.delivery_country, "UK")

    def test_ac1_separate_delivery_address_is_saved(self):
        self.with_item()
        self.post(**BILLING, **DELIVERY, payment_method="paypal")
        order = Order.objects.get()
        self.assertEqual(order.billing_city, "London")
        self.assertEqual(order.delivery_city, "Paris")
        self.assertEqual(order.delivery_first_name, "Grace")

    def test_ac1_order_numbers_are_unique_across_orders(self):
        for _ in range(2):
            self.with_item()
            self.valid_post()
        numbers = set(Order.objects.values_list("order_number", flat=True))
        self.assertEqual(len(numbers), 2)

    def test_ac1_order_str_and_item_str(self):
        self.with_item()
        self.valid_post()
        order = Order.objects.get()
        self.assertEqual(str(order), f"Order {order.order_number}")
        self.assertEqual(str(order.items.get()), "1 x Priced loaf")


class ConfirmationPageTest(OrdersTestBase):
    def place(self):
        self.with_item()
        response = self.valid_post()
        return Order.objects.get(), response

    def test_ac2_success_redirects_to_confirmation_url(self):
        order, response = self.place()
        self.assertRedirects(
            response, self.confirmation_url(order), fetch_redirect_response=False
        )

    def test_ac2_confirmation_shows_message_number_and_home_link(self):
        order, _ = self.place()
        response = self.client.get(self.confirmation_url(order))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "cart/order_confirmation.html")
        text = page_text(response)
        visible = " ".join(re.sub(r"<[^>]+>", " ", text).split())
        self.assertIn("Your order has been placed.", visible)
        self.assertIn(f"Order number: {order.order_number}", visible)
        self.assertContains(response, '<a href="/">Back to the home page</a>')

    def test_ac2_confirmation_lists_items_and_total(self):
        order, _ = self.place()
        text = page_text(self.client.get(self.confirmation_url(order)))
        self.assertIn("Priced loaf", text)
        self.assertIn("€4.50", text)

    def test_ac2_other_session_is_redirected_home(self):
        order, _ = self.place()
        response = Client().get(self.confirmation_url(order))
        self.assertRedirects(response, "/", fetch_redirect_response=False)

    def test_ac2_unknown_order_number_redirects_home(self):
        self.place()
        url = reverse("cart:order_confirmation", args=["BK-NOSUCH99"])
        response = self.client.get(url)
        self.assertRedirects(response, "/", fetch_redirect_response=False)

    def test_ac2_session_matching_number_but_missing_order_is_404(self):
        order, _ = self.place()
        number = order.order_number
        Order.objects.all().delete()
        response = self.client.get(reverse("cart:order_confirmation", args=[number]))
        self.assertEqual(response.status_code, 404)

    def test_ac2_confirmation_rejects_post_with_405(self):
        order, _ = self.place()
        response = self.client.post(self.confirmation_url(order))
        self.assertEqual(response.status_code, 405)

    def test_ac2_confirmation_for_previous_order_denied_after_new_order(self):
        first, _ = self.place()
        self.with_item()
        self.valid_post()
        response = self.client.get(self.confirmation_url(first))
        self.assertRedirects(response, "/", fetch_redirect_response=False)


class CartClearedTest(OrdersTestBase):
    def test_ac3_cart_is_empty_after_successful_order(self):
        self.add(self.priced)
        self.add(self.second)
        self.valid_post()
        self.assertEqual(self.cart_session(), {})
        request = mock.Mock(session=self.client.session)
        self.assertEqual(Cart(request).count(), 0)

    def test_ac3_cart_page_count_shows_zero_after_order(self):
        self.with_item()
        self.valid_post()
        response = self.client.get(reverse("cart:cart"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(header_count(response), 0)

    def test_ac3_checkout_after_order_redirects_to_cart(self):
        self.with_item()
        self.valid_post()
        response = self.client.get(self.url)
        self.assertRedirects(
            response, reverse("cart:cart"), fetch_redirect_response=False
        )


class FailureLeavesCartTest(OrdersTestBase):
    def assert_nothing_saved_and_cart_kept(self, quantity=1):
        self.assertEqual(Order.objects.count(), 0)
        self.assertEqual(OrderItem.objects.count(), 0)
        line = self.cart_session()[str(self.priced.pk)]
        self.assertEqual(line["quantity"], quantity)

    def test_ac4_invalid_form_creates_nothing_and_keeps_cart(self):
        self.with_item()
        response = self.post(**BILLING, payment_method="paypal")
        self.assertEqual(response.status_code, 200)
        self.assert_nothing_saved_and_cart_kept()
        self.assertNotIn("last_order_number", self.client.session)

    def test_ac4_blank_form_creates_nothing_and_keeps_cart(self):
        self.with_item()
        self.blank_post()
        self.assert_nothing_saved_and_cart_kept()

    def test_ac4_payment_failure_creates_nothing_and_keeps_cart(self):
        register_provider(FailingProvider)
        self.add(self.priced)
        self.add(self.priced)
        response = self.valid_post(payment_method="failing")
        self.assertEqual(response.status_code, 200)
        self.assertIn(
            "Payment could not be processed. Please try again.",
            response.context["form"].errors["payment_method"],
        )
        self.assert_nothing_saved_and_cart_kept(quantity=2)
        self.assertNotIn("last_order_number", self.client.session)

    def test_ac4_database_error_rolls_back_order_and_keeps_cart(self):
        self.with_item()
        with mock.patch.object(
            OrderItem.objects, "bulk_create", side_effect=DatabaseError("boom")
        ):
            response = self.valid_post()
        self.assertEqual(response.status_code, 200)
        self.assert_nothing_saved_and_cart_kept()
        self.assertIn(
            "We could not save your order. Please try again.", page_text(response)
        )
        self.assertNotIn("last_order_number", self.client.session)

    def test_ac4_retry_after_database_error_succeeds(self):
        self.with_item()
        with mock.patch.object(
            OrderItem.objects, "bulk_create", side_effect=DatabaseError("boom")
        ):
            self.valid_post()
        response = self.valid_post()
        self.assertEqual(response.status_code, 302)
        self.assertEqual(Order.objects.count(), 1)
        self.assertEqual(self.cart_session(), {})


class PriceSnapshotTest(OrdersTestBase):
    def test_ac5_item_price_unchanged_after_bread_price_change(self):
        self.with_item()
        self.valid_post()
        page = BreadPage.objects.get(pk=self.priced.pk)
        page.price = Decimal("9.99")
        page.save()
        item = OrderItem.objects.get()
        self.assertEqual(item.unit_price, Decimal("4.50"))
        self.assertEqual(item.line_total, Decimal("4.50"))
        self.assertEqual(Order.objects.get().total, Decimal("4.50"))

    def test_ac5_admin_inspect_and_confirmation_show_original_price(self):
        self.with_item()
        self.valid_post()
        order = Order.objects.get()
        confirmation = self.client.get(self.confirmation_url(order))
        BreadPage.objects.filter(pk=self.priced.pk).update(price=Decimal("9.99"))
        admin = get_user_model().objects.create_superuser(
            "admin-orders", "admin-orders@example.com", "pw"
        )
        self.client.force_login(admin)
        response = self.client.get(reverse("orders:inspect", args=[order.pk]))
        self.assertEqual(response.status_code, 200)
        text = page_text(response)
        self.assertIn(order.order_number, text)
        self.assertNotIn("9.99", text)
        self.assertNotIn("9.99", page_text(confirmation))

    def test_ac5_admin_index_lists_order_number_and_status(self):
        self.with_item()
        self.valid_post()
        order = Order.objects.get()
        admin = get_user_model().objects.create_superuser(
            "admin-orders2", "admin-orders2@example.com", "pw"
        )
        self.client.force_login(admin)
        response = self.client.get(reverse("orders:index"))
        self.assertEqual(response.status_code, 200)
        self.assertIn(order.order_number, page_text(response))
