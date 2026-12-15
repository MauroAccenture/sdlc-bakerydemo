from decimal import Decimal

import django.core.validators
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("breads", "0012_breadpage_gluten_free"),
    ]

    operations = [
        migrations.AddField(
            model_name="breadpage",
            name="price",
            field=models.DecimalField(
                blank=True,
                decimal_places=2,
                help_text="Price in euros, for example 4.50. Must not be negative.",
                max_digits=6,
                null=True,
                validators=[django.core.validators.MinValueValidator(Decimal("0.00"))],
                verbose_name="Price (EUR)",
            ),
        ),
    ]
