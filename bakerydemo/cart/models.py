from django.db import models
from django.utils import timezone
from django.utils.html import format_html, format_html_join
from django.utils.safestring import SafeString, mark_safe


def _display_label(key: str) -> str:
    key = str(key)
    for prefix in ("billing_", "delivery_"):
        if key.startswith(prefix):
            key = key[len(prefix) :]
            break
    return key.replace("_", " ").capitalize()


def _lines_display(rows: list[tuple[object, ...]], template: str) -> SafeString:
    return format_html_join(mark_safe("<br>"), template, rows)


class Order(models.Model):
    STATUS_CHOICES = [
        ("new", "New"),
        ("paid", "Paid"),
        ("preparing", "Preparing"),
        ("delivered", "Delivered"),
        ("cancelled", "Cancelled"),
    ]

    PAYMENT_STATUS_CHOICES = [
        ("pending", "Pending"),
        ("paid", "Paid"),
        ("failed", "Failed"),
    ]

    created_at = models.DateTimeField(auto_now_add=True)
    billing_email = models.EmailField()
    billing = models.JSONField()
    delivery = models.JSONField()
    lines = models.JSONField()
    total = models.DecimalField(max_digits=10, decimal_places=2)
    currency = models.CharField(max_length=3, default="EUR")
    payment_provider = models.CharField(max_length=50)
    payment_method_label = models.CharField(max_length=100)
    payment_status = models.CharField(
        max_length=20, choices=PAYMENT_STATUS_CHOICES, default="pending"
    )
    payment_reference = models.CharField(max_length=100, blank=True)
    order_number = models.CharField(
        max_length=20, unique=True, null=True, blank=True, editable=False
    )
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="new")
    status_changed_at = models.DateTimeField(null=True, blank=True, editable=False)

    class Meta:
        ordering = ["-created_at"]

    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        self._original_status = self.status

    def save(self, *args, **kwargs) -> None:
        adding = self._state.adding
        if adding or self.status != self._original_status:
            self.status_changed_at = timezone.now()
            update_fields = kwargs.get("update_fields")
            if update_fields is not None:
                kwargs["update_fields"] = {*update_fields, "status_changed_at"}
        super().save(*args, **kwargs)
        if not self.order_number:
            self.order_number = f"BK-{self.pk:06d}"
            type(self).objects.filter(pk=self.pk).update(order_number=self.order_number)
        self._original_status = self.status

    def __str__(self) -> str:
        return self.order_number or f"Order #{self.pk}"

    @staticmethod
    def _mapping_display(data: object) -> SafeString:
        if not isinstance(data, dict):
            return format_html("{}", str(data))
        return _lines_display(
            [(_display_label(key), str(value)) for key, value in data.items()],
            "{}: {}",
        )

    @property
    def billing_display(self) -> SafeString:
        return self._mapping_display(self.billing)

    @property
    def delivery_display(self) -> SafeString:
        return self._mapping_display(self.delivery)

    @property
    def items_display(self) -> SafeString:
        if not isinstance(self.lines, list):
            return format_html("{}", str(self.lines))
        rows: list[tuple[object, ...]] = []
        for line in self.lines:
            if isinstance(line, dict):
                rows.append(
                    (
                        line.get("quantity", ""),
                        line.get("title", ""),
                        line.get("unit_price", ""),
                        line.get("line_total", ""),
                    )
                )
            else:
                rows.append((str(line), "", "", ""))
        return _lines_display(rows, "{} x {} @ {} = {}")


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    bread_name = models.CharField(max_length=255)
    unit_price = models.DecimalField(max_digits=8, decimal_places=2)
    quantity = models.PositiveIntegerField()
    line_total = models.DecimalField(max_digits=10, decimal_places=2)

    class Meta:
        ordering = ["pk"]

    def __str__(self) -> str:
        return f"{self.quantity} x {self.bread_name}"
