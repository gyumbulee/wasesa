from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from .models import Announcement


class AnnouncementTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("loaddata", "announcements", verbosity=0)

    def test_full_page_and_htmx_partial(self):
        url = reverse("announcements:list")
        full = self.client.get(url)
        self.assertContains(full, "<html")
        part = self.client.get(url, HTTP_HX_REQUEST="true")
        self.assertNotContains(part, "<html")
        self.assertContains(part, 'id="news-results"')

    def test_category_filter(self):
        r = self.client.get(reverse("announcements:list"), {"category": "notice"}, HTTP_HX_REQUEST="true")
        for a in r.context["page"]:
            self.assertEqual(a.category, "notice")
        self.assertTrue(len(r.context["page"]) > 0)

    def test_search_and_empty(self):
        r = self.client.get(reverse("announcements:list"), {"q": "screening"}, HTTP_HX_REQUEST="true")
        self.assertEqual(r.context["page"].paginator.count, 1)
        r = self.client.get(reverse("announcements:list"), {"q": "zzzz"}, HTTP_HX_REQUEST="true")
        self.assertContains(r, "Nothing matches")

    def test_pagination_and_unpublished_hidden(self):
        r = self.client.get(reverse("announcements:list"))
        self.assertEqual(r.context["page"].paginator.num_pages, 2)
        a = Announcement.objects.first()
        a.is_published = False
        a.save()
        self.assertEqual(self.client.get(a.get_absolute_url()).status_code, 404)

    def test_detail(self):
        a = Announcement.objects.published().first()
        self.assertContains(self.client.get(a.get_absolute_url()), a.title)
