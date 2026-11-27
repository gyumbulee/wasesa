from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from .models import Officer


class LeadershipTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("loaddata", "leadership", verbosity=0)

    def test_list_shows_all_positions_as_placeholders(self):
        r = self.client.get(reverse("leadership:list"))
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "General Secretary")
        self.assertContains(r, "Placeholder")

    def test_detail_and_404(self):
        o = Officer.objects.get(position="Treasurer")
        self.assertContains(self.client.get(o.get_absolute_url()), "Treasurer")
        self.assertEqual(self.client.get("/leadership/nobody/").status_code, 404)

    def test_initials(self):
        self.assertEqual(Officer(position="General Secretary").initials, "GS")
        self.assertEqual(Officer(position="PRO").initials, "P")
