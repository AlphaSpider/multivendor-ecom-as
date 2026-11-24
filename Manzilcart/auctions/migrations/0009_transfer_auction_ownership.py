"""
Transfer every auction post, and the deals created from auctions, to the
canonical ManzilCart account.

Applicants remain recorded on ``AuctionApplication``; only ownership of the
listing (and the resulting sale) moves to the marketplace team. Each transferred
auction gets an ``ownership_transferred`` event so the change is visible in the
auction history.
"""

from __future__ import annotations

from django.db import migrations, models

OWNERSHIP_TRANSFERRED = "ownership_transferred"


def forwards(apps, schema_editor):
    User = apps.get_model("accounts", "User")
    Auction = apps.get_model("auctions", "Auction")
    AuctionEvent = apps.get_model("auctions", "AuctionEvent")
    Deal = apps.get_model("deals", "Deal")

    team = User.objects.filter(is_platform_account=True).order_by("pk").first()
    if team is None:
        # The accounts data migration always runs first; stay defensive so a
        # partially restored database cannot break the whole migration run.
        return

    owner_name = team.display_name or "ManzilCart Team"
    to_transfer = (
        Auction.objects.exclude(seller_id=team.pk)
        .only("pk", "seller_id")
        .order_by("pk")
    )
    for auction in to_transfer.iterator():
        previous_seller_id = auction.seller_id
        Auction.objects.filter(pk=auction.pk).update(seller_id=team.pk)
        AuctionEvent.objects.create(
            auction_id=auction.pk,
            event_type=OWNERSHIP_TRANSFERRED,
            summary=f"Ownership transferred to {owner_name}"[:255],
            metadata={
                "previous_seller_id": previous_seller_id,
                "owner_id": team.pk,
            },
        )

    Deal.objects.filter(auction__isnull=False).exclude(seller_id=team.pk).update(
        seller_id=team.pk
    )


class Migration(migrations.Migration):
    dependencies = [
        ("accounts", "0007_manzilcart_team_account"),
        ("auctions", "0008_auctionapplication_geo_integrity"),
        ("deals", "0003_deliveryrequest"),
    ]

    operations = [
        migrations.AlterField(
            model_name="auctionevent",
            name="event_type",
            field=models.CharField(
                choices=[
                    ("created", "Auction created"),
                    ("submitted", "Submitted for review"),
                    ("approved", "Auction approved"),
                    ("rejected", "Auction rejected"),
                    ("ownership_transferred", "Ownership transferred"),
                    ("started", "Auction opened for bids"),
                    ("bid_placed", "Bid placed"),
                    ("bid_locked", "Bid locked"),
                    ("selection_offered", "Confirmation requested"),
                    ("selection_confirmed", "Bidder confirmed"),
                    ("selection_declined", "Bidder declined"),
                    ("selection_timed_out", "Bidder timed out"),
                    ("paused", "Auction paused by admin"),
                    ("extended", "End time extended by admin"),
                    ("bid_voided", "Bid voided by admin"),
                    ("awarded", "Auction awarded"),
                    ("unsold", "Auction unsold"),
                    ("cancelled", "Auction cancelled"),
                ],
                db_index=True,
                max_length=32,
            ),
        ),
        migrations.RunPython(forwards, migrations.RunPython.noop),
    ]
