from wagtail import hooks
from wagtail.admin.panels import FieldPanel
from wagtail.admin.viewsets.model import ModelViewSet

from bakerydemo.orders.models import Order


class OrderViewSet(ModelViewSet):
    model = Order
    icon = "tick"
    menu_label = "Orders"
    ordering = "-created_at"
    inspect_view_enabled = True
    list_display = (
        "id",
        "order_number",
        "status",
        "billing_email",
        "total",
        "payment_method_label",
        "payment_status",
        "payment_reference",
        "created_at",
    )
    inspect_view_fields = (
        "order_number",
        "status",
        "created_at",
        "billing_email",
        "total",
        "currency",
        "payment_provider",
        "payment_method_label",
        "payment_status",
        "payment_reference",
    )
    panels = [FieldPanel("payment_status")]


@hooks.register("register_admin_viewset")
def register_order_viewset() -> OrderViewSet:
    return OrderViewSet("orders")
