from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from .models import Candidate, Election, Office


class ElcomTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("loaddata", "elections", verbosity=0)

    def test_every_tab_renders_full_and_partial(self):
        for key in ["overview", "committee", "guidelines", "timetable", "candidates", "results"]:
            url = reverse("elcom:tab", args=[key])
            self.assertContains(self.client.get(url), "<html")
            part = self.client.get(url, HTTP_HX_REQUEST="true")
            self.assertEqual(part.status_code, 200)
            self.assertNotContains(part, "<html")
        self.assertEqual(self.client.get(reverse("elcom:index")).status_code, 200)

    def test_unknown_tab_404(self):
        self.assertEqual(self.client.get("/elcom/vote-now/").status_code, 404)

    def test_no_voting_notice_and_sample_flags(self):
        r = self.client.get(reverse("elcom:index"))
        self.assertContains(r, "No online voting")
        self.assertContains(r, "Sample data")

    def test_results_math_and_leader(self):
        block = Office.objects.get(title="President").result_rows()
        self.assertEqual(block["total"], 966)
        self.assertEqual(block["rows"][0]["candidate"].name, "Sample Candidate 01")
        self.assertTrue(block["rows"][0]["leading"])
        self.assertAlmostEqual(sum(r["pct"] for r in block["rows"]), 100, delta=0.2)

    def test_tie_is_not_declared_winner(self):
        o = Office.objects.get(title="Treasurer")
        Candidate.objects.filter(office=o, name="Sample Candidate 07").update(votes=268)
        rows = o.result_rows()["rows"]
        self.assertTrue(all(r["tied"] and not r["leading"] for r in rows))

    def test_unpublished_results_hidden(self):
        Election.objects.update(results_published=False)
        r = self.client.get(reverse("elcom:tab", args=["results"]))
        self.assertContains(r, "have not been published")
        self.assertNotContains(r, "Sample Candidate 01")

    def test_only_cleared_candidates_public(self):
        r = self.client.get(reverse("elcom:tab", args=["candidates"]))
        self.assertNotContains(r, "Sample Candidate 08")
        self.assertEqual(self.client.get("/elcom/candidates/sample-candidate-08/").status_code, 404)
        self.assertContains(self.client.get("/elcom/candidates/sample-candidate-01/"), "Sample Candidate 01")


class PrivacyTests(TestCase):
    def test_privacy_page_and_links(self):
        self.assertContains(self.client.get(reverse("core:privacy")), "Privacy Notice")
        for url in (reverse("core:home"), reverse("membership:join"), reverse("contact:index")):
            self.assertContains(self.client.get(url), reverse("core:privacy"))
