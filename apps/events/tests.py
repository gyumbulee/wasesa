from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from .models import Event


class EventTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("loaddata", "events", verbosity=0)

    def test_upcoming_and_past_partition(self):
        up, past = set(Event.objects.upcoming()), set(Event.objects.past())
        self.assertFalse(up & past)
        self.assertEqual(len(up) + len(past), Event.objects.count())

    def test_tabs_and_filter_via_htmx(self):
        url = reverse("events:list")
        r = self.client.get(url, {"tab": "past"}, HTTP_HX_REQUEST="true")
        self.assertNotContains(r, "<html")
        self.assertTrue(all(not e.is_upcoming for e in r.context["events"]))
        r = self.client.get(url, {"tab": "upcoming", "kind": "meeting"}, HTTP_HX_REQUEST="true")
        self.assertTrue(all(e.kind == "meeting" for e in r.context["events"]))

    def test_detail_and_unpublished(self):
        e = Event.objects.first()
        self.assertContains(self.client.get(e.get_absolute_url()), e.title)
        e.is_published = False
        e.save()
        self.assertEqual(self.client.get(e.get_absolute_url()).status_code, 404)
