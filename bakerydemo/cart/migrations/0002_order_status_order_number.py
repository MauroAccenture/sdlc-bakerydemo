from django.db import migrations, models


def backfill(apps, schema_editor):
    Order = apps.get_model("cart", "Order")
    for order in Order.objects.all():
        order.order_number = f"BK-{order.pk:06d}"
        order.status = "paid" if order.payment_status == "paid" else "new"
        order.status_changed_at = order.created_at
        order.save(update_fields=["order_number", "status", "status_changed_at"])


class Migration(migrations.Migration):
    dependencies = [
        ("cart", "0001_initial"),
    ]

    operations = [
        migrations.AddField(
            model_name="order",
            name="order_number",
            field=models.CharField(
                blank=True, editable=False, max_length=20, null=True, unique=True
            ),
        ),
        migrations.AddField(
            model_name="order",
            name="status",
            field=models.CharField(
                choices=[
                    ("new", "New"),
                    ("paid", "Paid"),
                    ("preparing", "Preparing"),
                    ("delivered", "Delivered"),
                    ("cancelled", "Cancelled"),
                ],
                default="new",
                max_length=20,
            ),
        ),
        migrations.AddField(
            model_name="order",
            name="status_changed_at",
            field=models.DateTimeField(blank=True, editable=False, null=True),
        ),
        migrations.RunPython(backfill, migrations.RunPython.noop),
    ]
