"""Smoke tests for the public Terms and Privacy pages and their footer links."""

from django.test import TestCase, override_settings
from django.urls import reverse


class LegalPagesTests(TestCase):
    def test_terms_page_renders_for_anonymous_visitors(self):
        response = self.client.get(reverse("core:terms"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Terms and Conditions")
        self.assertContains(response, "ManzilCart does not process, hold or")

    def test_privacy_page_renders_for_anonymous_visitors(self):
        response = self.client.get(reverse("core:privacy"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Privacy Policy")
        self.assertContains(response, "do not sell your personal data")

    def test_pages_live_at_short_urls(self):
        self.assertEqual(reverse("core:terms"), "/terms/")
        self.assertEqual(reverse("core:privacy"), "/privacy/")

    def test_footer_links_to_both_pages_on_every_page(self):
        response = self.client.get(reverse("locations:landing"))
        self.assertContains(response, 'href="/terms/"')
        self.assertContains(response, 'href="/privacy/"')

    @override_settings(LEGAL_CONTACT_EMAIL="hello@example.test")
    def test_contact_email_comes_from_settings(self):
        response = self.client.get(reverse("core:privacy"))
        self.assertContains(response, "hello@example.test")

    def test_post_is_not_allowed(self):
        self.assertEqual(self.client.post(reverse("core:terms")).status_code, 405)
