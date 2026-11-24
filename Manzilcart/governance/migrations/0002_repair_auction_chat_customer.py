"""
Point auction moderation threads at the applicant, not the platform account.

Ownership of auction posts moved to the ManzilCart team account, but the person
operations talks to about a submitted item is still the applicant recorded on
``AuctionApplication``. A thread opened while the ownership switch was rolling out
may name the platform account as its customer; hand it back so the applicant sees
staff messages in their support inbox.
"""

from __future__ import annotations

from django.db import migrations


def forwards(apps, schema_editor):
    ContentType = apps.get_model("contenttypes", "ContentType")
    Thread = apps.get_model("governance", "ListingChatThread")
    Application = apps.get_model("auctions", "AuctionApplication")

    auction_type = ContentType.objects.filter(
        app_label="auctions", model="auction"
    ).first()
    if auction_type is None:
        return

    applicant_by_auction = dict(
        Application.objects.filter(auction__isnull=False).values_list(
            "auction_id", "applicant_id"
        )
    )
    if not applicant_by_auction:
        return

    threads = Thread.objects.filter(
        content_type=auction_type,
        customer__is_platform_account=True,
        object_id__in=list(applicant_by_auction),
    )
    for thread in threads.iterator():
        Thread.objects.filter(pk=thread.pk).update(
            customer_id=applicant_by_auction[thread.object_id]
        )


class Migration(migrations.Migration):
    dependencies = [
        ("governance", "0001_initial"),
        ("accounts", "0007_manzilcart_team_account"),
        ("auctions", "0009_transfer_auction_ownership"),
    ]

    operations = [
        migrations.RunPython(forwards, migrations.RunPython.noop),
    ]
