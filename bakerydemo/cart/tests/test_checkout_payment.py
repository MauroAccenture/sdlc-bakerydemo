import socket
from decimal import Decimal
from unittest import mock

from django.contrib.auth import get_user_model
from django.urls import reverse

from bakerydemo.cart.tests.test_cart import page_text
from bakerydemo.cart.tests.test_checkout import BILLING, CheckoutTestBase
from bakerydemo.orders.models import Order
from bakerydemo.payments import PaymentProvider, PaymentResult, register_provider
from bakerydemo.payments import registry as registry_module
from bakerydemo.payments.mock_paypal import MockPayPalProvider


class RecordingProvider(PaymentProvider):
    key = "fake"
    label = "Fake"
    calls = []

    def charge(self, amount, currency, description):
        type(self).calls.append((amount, currency, description))
        return PaymentResult(True, "paid", "FAKE-REF-1", self.key)


class FailingProvider(PaymentProvider):
    key = "fake"
    label = "Fake"

    def charge(self, amount, currency, description):
        return PaymentResult(False, "failed", "", self.key, "declined")


class PaymentCheckoutBase(CheckoutTestBase):
    def setUp(self):
        super().setUp()
        saved = dict(registry_module._PROVIDERS)
        self.addCleanup(self._restore, saved)
        RecordingProvider.calls = []

    @staticmethod
    def _restore(saved):
        registry_module._PROVIDERS.clear()
        registry_module._PROVIDERS.update(saved)

    def valid_post(self, method="paypal"):
        return self.post(**BILLING, same_as_billing="on", payment_method=method)


class MockPayPalCheckoutTest(PaymentCheckoutBase):
    def test_ac1_valid_paypal_post_calls_mock_provider_once(self):
        self.with_item()
        with mock.patch.object(
            MockPayPalProvider,
            "charge",
            return_value=PaymentResult(True, "paid", "MOCK-PAYPAL-X", "paypal"),
        ) as charge:
            response = self.valid_post()
        self.assertEqual(response.status_code, 302)
        self.assertEqual(charge.call_count, 1)

    def test_ac1_no_network_connection_needed_for_checkout(self):
        self.with_item()
        with mock.patch.object(socket.socket, "connect", side_effect=OSError("no")):
            response = self.valid_post()
        order = Order.objects.get()
        self.assertRedirects(
            response,
            reverse("cart:order_confirmation", args=[order.order_number]),
            fetch_redirect_response=False,
        )

    def test_ac2_valid_post_creates_one_paid_order_with_reference(self):
        self.with_item()
        self.valid_post()
        self.assertEqual(Order.objects.count(), 1)
        order = Order.objects.get()
        self.assertEqual(order.payment_status, "paid")
        self.assertTrue(order.payment_reference.startswith("MOCK-PAYPAL-"))
        self.assertEqual(order.total, Decimal("4.50"))
        self.assertEqual(order.payment_provider, "paypal")
        self.assertEqual(order.payment_method_label, "PayPal (mock)")
        self.assertEqual(order.billing_email, "ada@example.com")
        self.assertEqual(order.items.get().bread_name, "Priced loaf")

    def test_success_redirects_to_confirmation_showing_order_number(self):
        self.with_item()
        response = self.valid_post()
        order = Order.objects.get()
        self.assertEqual(
            response["Location"],
            reverse("cart:order_confirmation", args=[order.order_number]),
        )
        text = page_text(self.client.get(response["Location"]))
        self.assertIn(order.order_number, text)

    def test_session_checkout_saved_on_success(self):
        self.with_item()
        self.valid_post()
        self.assertIn("checkout", self.client.session)


class NoOrderTest(PaymentCheckoutBase):
    def test_invalid_form_creates_no_order(self):
        self.with_item()
        response = self.valid_post(method="card")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Order.objects.count(), 0)

    def test_empty_cart_creates_no_order(self):
        response = self.valid_post()
        self.assertEqual(response.status_code, 302)
        self.assertEqual(Order.objects.count(), 0)

    def test_blank_form_creates_no_order(self):
        self.with_item()
        self.blank_post()
        self.assertEqual(Order.objects.count(), 0)


class SecondProviderCheckoutTest(PaymentCheckoutBase):
    def test_ac3_get_checkout_lists_registered_fake_provider(self):
        register_provider(RecordingProvider)
        self.with_item()
        self.assertContains(self.client.get(self.url), 'value="fake"')

    def test_ac3_fake_provider_used_by_checkout_without_view_changes(self):
        register_provider(RecordingProvider)
        self.with_item()
        response = self.valid_post(method="fake")
        self.assertEqual(response.status_code, 302)
        self.assertIn("/confirmation/BK-", response["Location"])
        self.assertEqual(len(RecordingProvider.calls), 1)
        self.assertEqual(RecordingProvider.calls[0][0], Decimal("4.50"))
        order = Order.objects.get()
        self.assertEqual(order.payment_provider, "fake")
        self.assertEqual(order.payment_reference, "FAKE-REF-1")
        self.assertEqual(order.payment_method_label, "Fake")

    def test_ac3_fake_provider_does_not_call_mock_paypal(self):
        register_provider(RecordingProvider)
        self.with_item()
        with mock.patch.object(MockPayPalProvider, "charge") as charge:
            self.valid_post(method="fake")
        charge.assert_not_called()

    def test_failed_payment_rerenders_with_error_and_no_order(self):
        register_provider(FailingProvider)
        self.with_item()
        response = self.valid_post(method="fake")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Order.objects.count(), 0)
        self.assertNotIn("checkout", self.client.session)
        self.assertIn(
            "Payment could not be processed. Please try again.",
            response.context["form"].errors["payment_method"],
        )
        self.assertIn("Payment could not be processed", page_text(response))


class OrderAdminTest(PaymentCheckoutBase):
    def setUp(self):
        super().setUp()
        self.admin = get_user_model().objects.create_superuser(
            "admin-pay", "admin-pay@example.com", "pw"
        )

    def make_order(self):
        self.with_item()
        self.valid_post()
        self.client.logout()
        return Order.objects.get()

    def test_ac4_admin_index_shows_paypal_mock_label(self):
        order = self.make_order()
        self.client.force_login(self.admin)
        response = self.client.get(reverse("orders:index"))
        self.assertEqual(response.status_code, 200)
        self.assertIn("PayPal (mock)", page_text(response))
        self.assertIn(order.payment_reference, page_text(response))

    def test_ac4_admin_inspect_shows_paypal_mock_label(self):
        order = self.make_order()
        self.client.force_login(self.admin)
        response = self.client.get(reverse("orders:inspect", args=[order.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertIn("PayPal (mock)", page_text(response))

    def test_admin_orders_require_login(self):
        self.make_order()
        response = self.client.get(reverse("orders:index"))
        self.assertEqual(response.status_code, 302)
        self.assertIn("login", response["Location"])
