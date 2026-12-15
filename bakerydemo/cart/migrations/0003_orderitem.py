from decimal import Decimal, InvalidOperation

import django.db.models.deletion
from django.db import migrations, models


def backfill_items(apps, schema_editor):
    Order = apps.get_model("cart", "Order")
    OrderItem = apps.get_model("cart", "OrderItem")
    for order in Order.objects.all():
        if not isinstance(order.lines, list):
            continue
        if OrderItem.objects.filter(order=order).exists():
            continue
        items = []
        for line in order.lines:
            if not isinstance(line, dict):
                continue
            try:
                items.append(
                    OrderItem(
                        order=order,
                        bread_name=str(line["title"])[:255],
                        unit_price=Decimal(str(line["unit_price"])),
                        quantity=int(line["quantity"]),
                        line_total=Decimal(str(line["line_total"])),
                    )
                )
            except (KeyError, ValueError, TypeError, InvalidOperation):
                continue
        OrderItem.objects.bulk_create(items)


class Migration(migrations.Migration):
    dependencies = [
        ("cart", "0002_order_status_order_number"),
    ]

    operations = [
        migrations.CreateModel(
            name="OrderItem",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                ("bread_name", models.CharField(max_length=255)),
                ("unit_price", models.DecimalField(decimal_places=2, max_digits=8)),
                ("quantity", models.PositiveIntegerField()),
                ("line_total", models.DecimalField(decimal_places=2, max_digits=10)),
                (
                    "order",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="items",
                        to="cart.order",
                    ),
                ),
            ],
            options={
                "ordering": ["pk"],
            },
        ),
        migrations.RunPython(backfill_items, migrations.RunPython.noop),
    ]
