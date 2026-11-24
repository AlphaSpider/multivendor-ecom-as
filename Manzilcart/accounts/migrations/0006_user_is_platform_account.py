from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("accounts", "0005_emailsender"),
    ]

    operations = [
        migrations.AddField(
            model_name="user",
            name="is_platform_account",
            field=models.BooleanField(
                db_index=True,
                default=False,
                help_text=(
                    "System account that represents ManzilCart itself. It cannot "
                    "sign in and owns the marketplace's auction posts."
                ),
            ),
        ),
    ]
