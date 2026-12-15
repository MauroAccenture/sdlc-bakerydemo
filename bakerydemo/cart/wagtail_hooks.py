from django_filters.filters import ChoiceFilter, DateFromToRangeFilter
from wagtail import hooks
from wagtail.admin.filters import DateRangePickerWidget, WagtailFilterSet
from wagtail.admin.panels import FieldPanel
from wagtail.admin.viewsets.model import ModelViewSet

from bakerydemo.cart.models import Order


class OrderFilterSet(WagtailFilterSet):
    status = ChoiceFilter(choices=Order.STATUS_CHOICES)
    created_at = DateFromToRangeFilter(
        label="Created date", widget=DateRangePickerWidget
    )

    class Meta:
        model = Order
        fields = []


class OrderViewSet(ModelViewSet):
    model = Order
    icon = "tick"
    menu_label = "Orders"
    ordering = "-created_at"
    inspect_view_enabled = True
    add_view_enabled = False
    delete_view_enabled = False
    search_fields = ("order_number", "billing_email")
    filterset_class = OrderFilterSet
    list_display = (
        "order_number",
        "created_at",
        "total",
        "status",
        "billing_email",
        "payment_method_label",
        "payment_reference",
    )
    inspect_view_fields = (
        "order_number",
        "created_at",
        "status",
        "status_changed_at",
        "billing_email",
        "billing_display",
        "delivery_display",
        "items_display",
        "total",
        "currency",
        "payment_provider",
        "payment_method_label",
        "payment_status",
        "payment_reference",
    )
    panels = [FieldPanel("status")]


@hooks.register("register_admin_viewset")
def register_order_viewset() -> OrderViewSet:
    return OrderViewSet("orders")
