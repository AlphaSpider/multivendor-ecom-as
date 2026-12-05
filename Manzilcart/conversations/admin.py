"""Customer conversations are intentionally hidden from Django admin.

Staff do not need to browse member-to-member chat history from the admin
dashboard. The ``Conversation`` and ``Message`` models stay available to the
storefront and to the governance support/auction-message views; only the
generic admin app section is removed from the sidebar.
"""
