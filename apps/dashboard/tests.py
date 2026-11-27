from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from apps.announcements.models import Announcement
from apps.contact.models import ContactMessage
from apps.events.models import Event
from apps.members.models import Member

from .models import ActivityLog
from .workspaces import WORKSPACES

User = get_user_model()


class PortalBase(TestCase):
    @classmethod
    def setUpTestData(cls):
        for f in ("members", "announcements", "events", "dashboard"):
            call_command("loaddata", f, verbosity=0)
        ContactMessage.objects.create(name="A", email="a@example.com", subject="Hello", message="Hi")
        cls.staff = User.objects.create_user("officer", password="pw-for-tests-1", is_staff=True)
        cls.plain = User.objects.create_user("visitor", password="pw-for-tests-1")


class AccessTests(PortalBase):
    def test_anonymous_redirected_to_login(self):
        for name in ("overview", "members", "announcements", "events", "inbox"):
            r = self.client.get(reverse(f"portal:{name}"))
            self.assertEqual(r.status_code, 302)
            self.assertIn(reverse("portal:login"), r["Location"])

    def test_non_staff_cannot_sign_in_or_view(self):
        r = self.client.post(reverse("portal:login"), {"username": "visitor", "password": "pw-for-tests-1"})
        self.assertContains(r, "authorised officers only")
        self.client.force_login(self.plain)
        self.assertEqual(self.client.get(reverse("portal:overview")).status_code, 302)

    def test_staff_login_and_logout(self):
        r = self.client.post(reverse("portal:login"), {"username": "officer", "password": "pw-for-tests-1"})
        self.assertRedirects(r, reverse("portal:overview"))
        self.assertEqual(self.client.post(reverse("portal:logout")).status_code, 302)
        self.assertEqual(self.client.get(reverse("portal:overview")).status_code, 302)

    def test_mutations_need_post_and_login(self):
        m = Member.objects.filter(status="pending").first()
        url = reverse("portal:member_status", args=[m.pk])
        self.assertEqual(self.client.post(url, {"status": "approved"}).status_code, 302)
        self.client.force_login(self.staff)
        self.assertEqual(self.client.get(url).status_code, 405)


class PageTests(PortalBase):
    def setUp(self):
        self.client.force_login(self.staff)

    def test_overview_and_ready_workspaces(self):
        self.assertContains(self.client.get(reverse("portal:overview")), "Sample statistics")
        for w in WORKSPACES:
            r = self.client.get(reverse("portal:workspace", args=[w["key"]]))
            self.assertEqual(r.status_code, 200 if w["ready"] else 404, w["key"])
        self.assertEqual(self.client.get("/portal/w/nobody/").status_code, 404)

    def test_member_filters_and_htmx_partial(self):
        url = reverse("portal:members")
        r = self.client.get(url, {"status": "pending"}, HTTP_HX_REQUEST="true")
        self.assertNotContains(r, "<html")
        self.assertEqual(r.context["page"].paginator.count, 3)
        r = self.client.get(url, {"q": "Sample Member 05", "category": "active"}, HTTP_HX_REQUEST="true")
        self.assertEqual(r.context["page"].paginator.count, 1)
        self.assertEqual(self.client.get(url).context["page"].paginator.num_pages, 3)

    def test_list_pages_render(self):
        for name in ("announcements", "events", "inbox", "announcement_new", "event_new"):
            self.assertEqual(self.client.get(reverse(f"portal:{name}")).status_code, 200)
        r = self.client.get(reverse("portal:announcements"), {"state": "draft"}, HTTP_HX_REQUEST="true")
        self.assertNotContains(r, "<html")


class ActionTests(PortalBase):
    def setUp(self):
        self.client.force_login(self.staff)

    def test_approve_decline_and_log(self):
        m = Member.objects.filter(status="pending").first()
        url = reverse("portal:member_status", args=[m.pk])
        r = self.client.post(url, {"status": "approved"}, HTTP_HX_REQUEST="true")
        self.assertContains(r, "Approved")
        m.refresh_from_db()
        self.assertEqual(m.status, "approved")
        self.assertTrue(ActivityLog.objects.filter(message__contains=m.full_name, actor="officer").exists())
        self.assertEqual(self.client.post(url, {"status": "hacked"}).status_code, 400)
        self.assertEqual(self.client.post(reverse("portal:member_status", args=[99999]), {"status": "approved"}).status_code, 404)

    def test_create_and_edit_announcement(self):
        data = {"title": "Portal test", "category": "news", "summary": "S", "body": "B", "published_at": "2026-11-20T09:30",
                "is_published": "on", "is_demo": "on"}
        r = self.client.post(reverse("portal:announcement_new"), data)
        self.assertRedirects(r, reverse("portal:announcements"))
        a = Announcement.objects.get(title="Portal test")
        self.assertEqual(a.slug, "portal-test")
        data["title"] = "Portal test edited"
        self.client.post(reverse("portal:announcement_edit", args=[a.pk]), data)
        a.refresh_from_db()
        self.assertEqual(a.title, "Portal test edited")
        r = self.client.post(reverse("portal:announcement_toggle", args=[a.pk]), HTTP_HX_REQUEST="true")
        a.refresh_from_db()
        self.assertFalse(a.is_published)
        self.assertContains(r, "Draft")

    def test_announcement_validation(self):
        r = self.client.post(reverse("portal:announcement_new"), {"title": ""})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(Announcement.objects.filter(title="").count(), 0)

    def test_event_create_and_date_validation(self):
        base = {"title": "Portal event", "kind": "meeting", "summary": "S", "start": "2027-03-01T10:00", "is_published": "on"}
        bad = self.client.post(reverse("portal:event_new"), {**base, "end": "2027-03-01T08:00"})
        self.assertEqual(bad.status_code, 200)
        self.assertIn("end", bad.context["form"].errors)
        ok = self.client.post(reverse("portal:event_new"), {**base, "end": "2027-03-01T12:00"})
        self.assertRedirects(ok, reverse("portal:events"))
        self.assertTrue(Event.objects.filter(title="Portal event").exists())

    def test_message_read_toggle(self):
        msg = ContactMessage.objects.get()
        self.client.post(reverse("portal:message_read", args=[msg.pk]), HTTP_HX_REQUEST="true")
        msg.refresh_from_db()
        self.assertTrue(msg.is_read)


# ---------------- Part 2: finance, trackers, ELCOM ----------------
from decimal import Decimal  # noqa: E402

from apps.elections.models import Candidate, Election  # noqa: E402

from .models import LedgerEntry, LevyRecord, TrackerItem  # noqa: E402


class Part2Base(PortalBase):
    @classmethod
    def setUpTestData(cls):
        super().setUpTestData()
        for f in ("elections", "finance", "trackers"):
            call_command("loaddata", f, verbosity=0)

    def setUp(self):
        self.client.force_login(self.staff)


class FinanceTests(Part2Base):
    def test_all_workspaces_now_ready(self):
        for w in WORKSPACES:
            self.assertTrue(w["ready"], w["key"])
            self.assertEqual(self.client.get(reverse("portal:workspace", args=[w["key"]])).status_code, 200, w["key"])

    def test_ledger_totals_and_sample_flags(self):
        inc = sum(e.amount for e in LedgerEntry.objects.filter(kind="income"))
        exp = sum(e.amount for e in LedgerEntry.objects.filter(kind="expense"))
        r = self.client.get(reverse("portal:workspace", args=["treasurer"]))
        self.assertEqual(r.status_code, 200)
        summary = [p for p in r.context["panels"] if p["key"] == "ledger_summary"][0]["data"]
        self.assertEqual(summary["income"], inc)
        self.assertEqual(summary["balance"], inc - exp)
        self.assertContains(r, "Sample figures")

    def test_ledger_filter_and_form_validation(self):
        r = self.client.get(reverse("portal:ledger"), {"kind": "income"}, HTTP_HX_REQUEST="true")
        self.assertNotContains(r, "<html")
        self.assertTrue(all(e.kind == "income" for e in r.context["page"]))
        bad = self.client.post(reverse("portal:ledger_new"), {"date": "2026-11-01", "kind": "income", "category": "X", "amount": "-5"})
        self.assertEqual(bad.status_code, 200)
        self.assertIn("amount", bad.context["form"].errors)
        ok = self.client.post(reverse("portal:ledger_new"), {"date": "2026-11-01", "kind": "income", "category": "Test", "amount": "150.50"})
        self.assertRedirects(ok, reverse("portal:ledger"))
        self.assertEqual(LedgerEntry.objects.get(category="Test").amount, Decimal("150.50"))

    def test_levy_settle_toggle_and_validation(self):
        rec = LevyRecord.objects.filter(amount_received=0).first()
        url = reverse("portal:levy_settle", args=[rec.pk])
        self.assertContains(self.client.post(url, HTTP_HX_REQUEST="true"), "Settled")
        rec.refresh_from_db()
        self.assertTrue(rec.is_settled)
        self.client.post(url, HTTP_HX_REQUEST="true")
        rec.refresh_from_db()
        self.assertEqual(rec.amount_received, 0)
        bad = self.client.post(reverse("portal:levy_edit", args=[rec.pk]), {
            "member": rec.member_id, "label": "L", "amount_due": "1000", "amount_received": "2000"})
        self.assertIn("amount_received", bad.context["form"].errors)

    def test_levy_filter(self):
        r = self.client.get(reverse("portal:levies"), {"state": "outstanding"}, HTTP_HX_REQUEST="true")
        self.assertTrue(all(not x.is_settled for x in r.context["page"]))


class TrackerTests(Part2Base):
    def test_tracker_pages_and_unknown_area(self):
        for area in ("welfare", "social", "other"):
            self.assertEqual(self.client.get(reverse("portal:tracker", args=[area])).status_code, 200)
        self.assertEqual(self.client.get("/portal/tracker/secrets/").status_code, 404)

    def test_create_status_flow_and_invalid_status(self):
        r = self.client.post(reverse("portal:tracker_new", args=["welfare"]), {"title": "T", "status": "open"})
        self.assertRedirects(r, reverse("portal:tracker", args=["welfare"]))
        item = TrackerItem.objects.get(title="T")
        self.assertEqual(item.area, "welfare")
        url = reverse("portal:tracker_status", args=["welfare", item.pk])
        self.assertContains(self.client.post(url, {"status": "in_progress"}, HTTP_HX_REQUEST="true"), "In progress")
        self.assertEqual(self.client.post(url, {"status": "bogus"}).status_code, 400)
        # an item cannot be reached through the wrong area
        self.assertEqual(self.client.post(reverse("portal:tracker_status", args=["social", item.pk]), {"status": "done"}).status_code, 404)


class ElcomPortalTests(Part2Base):
    def test_screening_updates_public_visibility(self):
        cand = Candidate.objects.get(slug="sample-candidate-08")
        self.assertEqual(self.client.get("/elcom/candidates/sample-candidate-08/").status_code, 404)
        r = self.client.post(reverse("portal:candidate_screening", args=[cand.pk]), {"status": "cleared"}, HTTP_HX_REQUEST="true")
        self.assertContains(r, "Cleared")
        self.assertEqual(self.client.get("/elcom/candidates/sample-candidate-08/").status_code, 200)
        self.assertEqual(self.client.post(reverse("portal:candidate_screening", args=[cand.pk]), {"status": "x"}).status_code, 400)

    def test_votes_validation(self):
        cand = Candidate.objects.get(slug="sample-candidate-01")
        url = reverse("portal:candidate_votes", args=[cand.pk])
        self.assertContains(self.client.post(url, {"votes": "abc"}, HTTP_HX_REQUEST="true"), "whole number")
        cand.refresh_from_db()
        self.assertEqual(cand.votes, 412)
        self.client.post(url, {"votes": "500"}, HTTP_HX_REQUEST="true")
        cand.refresh_from_db()
        self.assertEqual(cand.votes, 500)
        self.client.post(url, {"votes": ""}, HTTP_HX_REQUEST="true")
        cand.refresh_from_db()
        self.assertIsNone(cand.votes)

    def test_publish_toggle_controls_public_results(self):
        e = Election.objects.get()
        self.assertContains(self.client.get("/elcom/results/"), "Sample Candidate 01")
        self.assertContains(self.client.post(reverse("portal:election_publish", args=[e.pk]), HTTP_HX_REQUEST="true"), "Results hidden")
        self.assertContains(self.client.get("/elcom/results/"), "have not been published")

    def test_candidates_page_and_anonymous_blocked(self):
        self.assertEqual(self.client.get(reverse("portal:elcom_candidates")).status_code, 200)
        self.client.logout()
        self.assertEqual(self.client.post(reverse("portal:candidate_votes", args=[1]), {"votes": "1"}).status_code, 302)
