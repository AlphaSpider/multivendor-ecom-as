"""
The canonical ManzilCart account.

Auctions belong to the marketplace, not to the member who asked us to sell the
item. Every auction post is assigned to this single platform account; the
applicant stays on :class:`auctions.models.AuctionApplication` so we still know
who handed the furniture over.
"""

from __future__ import annotations

from django.conf import settings
from django.contrib.auth.hashers import make_password
from django.utils import timezone

DEFAULT_TEAM_PHONE = "+971500000000"
DEFAULT_TEAM_NAME = "ManzilCart Team"


def get_team_account():
    """Return the flagged ManzilCart account, creating it when missing.

    The account is normally created by a data migration. The lazy fallback keeps
    fresh databases, tests and local resets working without an extra setup step.
    """
    from accounts.models import User

    team = User.objects.filter(is_platform_account=True).order_by("pk").first()
    if team is not None:
        return team

    phone = getattr(settings, "MANZILCART_TEAM_PHONE", DEFAULT_TEAM_PHONE)
    name = getattr(settings, "MANZILCART_TEAM_NAME", DEFAULT_TEAM_NAME)
    team, created = User.objects.get_or_create(
        phone=phone,
        defaults={
            "display_name": name,
            "email": getattr(settings, "OPS_TEAM_EMAIL", "") or "",
            "phone_verified_at": timezone.now(),
            "seller_status": User.SellerStatus.VERIFIED,
            "is_active": True,
            "is_platform_account": True,
            "password": make_password(None),
        },
    )
    if not created and not team.is_platform_account:
        # A deploy that already used this phone for the shared ops inbox can be
        # adopted as the platform account without creating a duplicate.
        team.is_platform_account = True
        team.save(update_fields=["is_platform_account", "updated_at"])
    return team
