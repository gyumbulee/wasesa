from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from .models import Member

VALID = {
    "full_name": "Test Person", "email": "t@example.com", "category": "graduate", "institution": "Test Institution",
    "graduation_year": 2020, "confirms_indigene": "on", "consent": "on",
}


class MembershipTests(TestCase):
    def test_index_counts_only_approved_and_flags_sample(self):
        call_command("loaddata", "members", verbosity=0)
        r = self.client.get(reverse("membership:index"))
        self.assertEqual(r.context["total"], 23)
        self.assertContains(r, "Sample statistics")

    def test_valid_registration_is_pending(self):
        r = self.client.post(reverse("membership:join"), VALID)
        self.assertRedirects(r, reverse("membership:index"))
        self.assertEqual(Member.objects.get().status, "pending")

    def test_graduate_requires_year_and_consent(self):
        bad = {**VALID, "graduation_year": ""}
        bad.pop("consent")
        r = self.client.post(reverse("membership:join"), bad)
        self.assertEqual(r.status_code, 200)
        self.assertEqual(Member.objects.count(), 0)
        self.assertIn("graduation_year", r.context["form"].errors)
        self.assertIn("consent", r.context["form"].errors)

    def test_honeypot_blocks_bots(self):
        self.client.post(reverse("membership:join"), {**VALID, "website": "http://spam"})
        self.assertEqual(Member.objects.count(), 0)

    def test_active_student_needs_no_year(self):
        self.client.post(reverse("membership:join"), {**VALID, "category": "active", "graduation_year": ""})
        self.assertEqual(Member.objects.count(), 1)
