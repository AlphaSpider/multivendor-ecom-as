"""
Create the canonical ManzilCart account used as the owner of auction posts.

The account is not a member: it cannot sign in, has no marketplace location and
is hidden from vendor governance. It exists so merchandise auctions are legally
and operationally ManzilCart's once operations publish them.
"""

from __future__ import annotations

from django.conf import settings
from django.contrib.auth.hashers import make_password
from django.db import migrations
from django.utils import timezone

DEFAULT_PHONE = "+971500000000"
DEFAULT_NAME = "ManzilCart Team"


def forwards(apps, schema_editor):
    User = apps.get_model("accounts", "User")
    phone = getattr(settings, "MANZILCART_TEAM_PHONE", DEFAULT_PHONE)
    name = getattr(settings, "MANZILCART_TEAM_NAME", DEFAULT_NAME)

    team, created = User.objects.get_or_create(
        phone=phone,
        defaults={
            "display_name": name,
            "email": getattr(settings, "OPS_TEAM_EMAIL", "") or "",
            "phone_verified_at": timezone.now(),
            "seller_status": "verified",
            "is_active": True,
            "is_platform_account": True,
            "password": make_password(None),
        },
    )
    if not created and not team.is_platform_account:
        # Adopt a pre-existing shared ops number rather than creating a duplicate.
        User.objects.filter(pk=team.pk).update(is_platform_account=True)


class Migration(migrations.Migration):
    dependencies = [
        ("accounts", "0006_user_is_platform_account"),
    ]

    operations = [
        migrations.RunPython(forwards, migrations.RunPython.noop),
    ]
