from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("breads", "0011_alter_breadpage_body"),
    ]

    operations = [
        migrations.AddField(
            model_name="breadpage",
            name="gluten_free",
            field=models.BooleanField(
                default=False,
                help_text="Tick if this bread is gluten free.",
                verbose_name="Gluten free",
            ),
        ),
    ]
