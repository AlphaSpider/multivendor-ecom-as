"""
Deal back office: cancellations, delivery requests and deal events.

The ``Deal`` and ``DealOffer`` ModelAdmins are intentionally commented out for
now; their code is kept below so the full negotiation view can be restored
later. Records are never deleted from the admin, and the remaining models stay
read-only.
"""

from __future__ import annotations

from django.contrib import admin, messages

from core.exceptions import DomainError
from deals import services
from deals.models import (
    Deal,
    DealCancellation,
    DealEvent,
    DealOffer,
    DealServiceSelection,
    DeliveryRequest,
)


class DealOfferInline(admin.TabularInline):
    model = DealOffer
    extra = 0
    can_delete = False
    fields = ("sender", "amount", "status", "note", "in_response_to", "created_at", "responded_at")
    readonly_fields = fields

    def has_add_permission(self, request, obj=None):
        return False


class DealCancellationInline(admin.TabularInline):
    model = DealCancellation
    extra = 0
    can_delete = False
    fields = (
        "requested_by",
        "reason",
        "status",
        "responded_by",
        "response_note",
        "created_at",
        "responded_at",
        "resolved_at",
    )
    readonly_fields = fields

    def has_add_permission(self, request, obj=None):
        return False


class DealServiceSelectionInline(admin.TabularInline):
    model = DealServiceSelection
    extra = 0
    can_delete = False
    fields = ("service_option", "created_at")
    readonly_fields = fields

    def has_add_permission(self, request, obj=None):
        return False


class DealEventInline(admin.TabularInline):
    model = DealEvent
    extra = 0
    can_delete = False
    fields = ("event_type", "actor", "summary", "metadata", "created_at")
    readonly_fields = fields

    def has_add_permission(self, request, obj=None):
        return False


# ---------------------------------------------------------------------------
# Deals and offers are hidden from the admin dashboard for now. The full
# ModelAdmin blocks are kept below, commented out, so they can be restored
# without rewriting them.
#
# @admin.register(Deal)
# class DealAdmin(admin.ModelAdmin):
#     list_display = (
#         "reference_display",
#         "item_display",
#         "buyer",
#         "seller",
#         "emirate",
#         "status",
#         "agreed_price",
#         "accepted_at",
#         "created_at",
#     )
#     list_filter = ("status", "emirate", "created_at")
#     search_fields = (
#         "id",
#         "listing__title",
#         "auction__title",
#         "buyer__phone",
#         "buyer__display_name",
#         "seller__phone",
#         "seller__display_name",
#     )
#     list_select_related = ("listing", "auction", "buyer", "seller", "emirate")
#     date_hierarchy = "created_at"
#     readonly_fields = (
#         "listing",
#         "auction",
#         "buyer",
#         "seller",
#         "emirate",
#         "conversation",
#         "status",
#         "agreed_price",
#         "accepted_offer",
#         "accepted_at",
#         "cancelled_at",
#         "created_at",
#         "updated_at",
#     )
#     fieldsets = (
#         (
#             "Deal",
#             {"fields": ("listing", "auction", "buyer", "seller", "emirate", "conversation")},
#         ),
#         ("Outcome", {
#             "fields": (
#                 "status",
#                 "agreed_price",
#                 "accepted_offer",
#                 "accepted_at",
#                 "cancelled_at",
#             )
#         }),
#         ("Timestamps", {"fields": ("created_at", "updated_at")}),
#     )
#     inlines = (
#         DealOfferInline,
#         DealServiceSelectionInline,
#         DealCancellationInline,
#         DealEventInline,
#     )
#     actions = ("finalize_selected_cancellations",)
#
#     @admin.display(description="Reference")
#     def reference_display(self, obj):
#         return obj.reference
#
#     @admin.display(description="Item")
#     def item_display(self, obj):
#         return obj.item_title
#
#     def has_add_permission(self, request):
#         return False
#
#     def has_delete_permission(self, request, obj=None):
#         return False
#
#     @admin.action(description="Finalise cancellation for selected deals (operations)")
#     def finalize_selected_cancellations(self, request, queryset):
#         finalised = skipped = 0
#         for deal in queryset:
#             try:
#                 services.finalize_cancellation(
#                     deal, actor=request.user, note="Finalised from Django Admin", request=request
#                 )
#                 finalised += 1
#             except DomainError as exc:
#                 skipped += 1
#                 self.message_user(
#                     request, f"{deal.reference}: {exc.message}", messages.WARNING
#                 )
#         self.message_user(
#             request,
#             f"{finalised} deal(s) cancelled, {skipped} skipped.",
#             messages.SUCCESS if finalised else messages.WARNING,
#         )


@admin.register(DeliveryRequest)
class DeliveryRequestAdmin(admin.ModelAdmin):
    list_display = (
        "reference_display",
        "listing",
        "buyer",
        "seller",
        "status",
        "status_updated_at",
        "created_at",
    )
    list_filter = ("status", "listing__emirate", "created_at")
    search_fields = (
        "id",
        "listing__title",
        "buyer__phone",
        "buyer__display_name",
        "seller__phone",
        "seller__display_name",
    )
    list_select_related = ("listing", "buyer", "seller", "status_updated_by")
    date_hierarchy = "created_at"
    readonly_fields = (
        "listing",
        "buyer",
        "seller",
        "status",
        "status_updated_by",
        "status_updated_at",
        "created_at",
        "updated_at",
    )

    @admin.display(description="Reference")
    def reference_display(self, obj):
        return obj.reference

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(DealCancellation)
class DealCancellationAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "deal",
        "requested_by",
        "status",
        "created_at",
        "responded_at",
    )
    list_filter = ("status", "created_at")
    search_fields = ("deal__id", "deal__listing__title", "deal__auction__title", "requested_by__phone")
    list_select_related = ("deal", "requested_by", "responded_by")
    readonly_fields = (
        "deal",
        "requested_by",
        "reason",
        "status",
        "responded_by",
        "response_note",
        "responded_at",
        "resolved_at",
        "created_at",
        "updated_at",
    )

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


# Offers are hidden from the admin dashboard too; restore this block when the
# offers admin is needed again.
#
# @admin.register(DealOffer)
# class DealOfferAdmin(admin.ModelAdmin):
#     list_display = ("id", "deal", "sender", "amount", "status", "created_at", "responded_at")
#     list_filter = ("status", "created_at")
#     search_fields = ("deal__id", "deal__listing__title", "sender__phone")
#     list_select_related = ("deal", "sender")
#     readonly_fields = (
#         "deal",
#         "sender",
#         "amount",
#         "status",
#         "note",
#         "in_response_to",
#         "created_at",
#         "responded_at",
#     )
#
#     def has_add_permission(self, request):
#         return False
#
#     def has_delete_permission(self, request, obj=None):
#         return False


@admin.register(DealEvent)
class DealEventAdmin(admin.ModelAdmin):
    list_display = ("id", "deal", "event_type", "actor", "created_at")
    list_filter = ("event_type", "created_at")
    search_fields = ("deal__id", "deal__listing__title", "deal__auction__title", "summary")
    list_select_related = ("deal", "actor")
    readonly_fields = ("deal", "actor", "event_type", "summary", "metadata", "created_at")

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
