"""Moderation decision form used by the listing review screen."""

from __future__ import annotations

from django import forms

# Which decisions make sense for each moderation status. A listing that is
# already published should not offer "Approve and publish" again; a suspended
# item is restored with the approve action, and so on.
DECISIONS_BY_STATUS: dict[str, tuple[str, ...]] = {
    "draft": (),
    "pending": ("approve", "request_changes", "reject"),
    "approved": ("request_changes", "suspend"),
    "rejected": (),
    "changes_requested": ("approve", "reject"),
    "suspended": ("approve", "reject"),
    "reserved": (),
    "sold": (),
    "archived": (),
}

DECISION_LABELS = {
    "approve": "Approve and publish",
    "request_changes": "Request changes",
    "reject": "Reject",
    "suspend": "Suspend (delist immediately)",
}


class ModerationDecisionForm(forms.Form):
    """
    Approve, reject, request changes or suspend a moderated item.

    Rejection / changes-requested / suspension require a reason because the
    seller sees it: a bare "no" is not actionable and generates support work.
    The available decisions depend on the item's current moderation status.
    """

    decision = forms.ChoiceField(
        choices=(),
        widget=forms.RadioSelect,
    )
    reason = forms.CharField(
        required=False,
        max_length=1000,
        label="Reason (required for changes-requested, rejection and suspension)",
        widget=forms.Textarea(
            attrs={
                "rows": 4,
                "class": "vLargeTextField",
                "placeholder": "Explain the decision. This is shown to the seller.",
            }
        ),
    )

    def __init__(self, *args, status: str = "", object_kind: str = "listing", **kwargs):
        super().__init__(*args, **kwargs)
        self.current_status = status
        self.object_kind = object_kind
        self.allowed_decisions = DECISIONS_BY_STATUS.get(status, ())
        self.has_decisions = bool(self.allowed_decisions)

        choices = []
        for value in self.allowed_decisions:
            label = DECISION_LABELS[value]
            if value == "approve" and status == "suspended":
                label = "Restore and publish"
            choices.append((value, label))

        self.fields["decision"].choices = choices
        self.fields["decision"].required = self.has_decisions

    def clean(self):
        cleaned = super().clean()
        decision = cleaned.get("decision")
        if not decision:
            return cleaned
        reason = (cleaned.get("reason") or "").strip()
        if decision in {"reject", "request_changes", "suspend"} and not reason:
            label = {
                "reject": "the item was rejected",
                "request_changes": "changes were requested",
                "suspend": "the item was suspended",
            }[decision]
            self.add_error("reason", f"Please explain why {label}.")
        return cleaned
