import random
from decimal import Decimal

from django.db import migrations


def set_prices(apps, schema_editor):
    """Give every bread page without a price a random price (2.00 to 15.00).

    Only rows where price is NULL are touched, so re-running the migration
    never overwrites a price set by an editor.
    """
    BreadPage = apps.get_model("breads", "BreadPage")
    pks = BreadPage.objects.filter(price__isnull=True).values_list("pk", flat=True)
    for pk in list(pks):
        cents = random.randint(200, 1500)
        price = (Decimal(cents) / Decimal(100)).quantize(Decimal("0.01"))
        BreadPage.objects.filter(pk=pk, price__isnull=True).update(price=price)


class Migration(migrations.Migration):
    dependencies = [
        ("breads", "0013_breadpage_price"),
    ]

    operations = [
        # The reverse is a no-op so an admin-set price is never cleared.
        migrations.RunPython(set_prices, migrations.RunPython.noop),
    ]
