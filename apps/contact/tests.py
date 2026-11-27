from django.test import TestCase, override_settings
from django.urls import reverse

from .models import ContactMessage

DATA = {"name": "A", "email": "a@example.com", "subject": "Hello", "message": "Testing"}


class ContactTests(TestCase):
    def test_page_without_coordinates_hides_map(self):
        r = self.client.get(reverse("contact:index"))
        self.assertContains(r, "map will appear here")
        self.assertNotContains(r, "leaflet.js")

    @override_settings(OFFICE_LATITUDE="1.5", OFFICE_LONGITUDE="2.5")
    def test_map_shown_when_coordinates_supplied(self):
        r = self.client.get(reverse("contact:index"))
        self.assertContains(r, "leaflet.js")
        self.assertContains(r, 'data-lat="1.5"')

    def test_htmx_submit_success_and_errors(self):
        url = reverse("contact:index")
        r = self.client.post(url, DATA, HTTP_HX_REQUEST="true")
        self.assertContains(r, "Message sent")
        self.assertNotContains(r, "<html")
        self.assertEqual(ContactMessage.objects.count(), 1)
        r = self.client.post(url, {**DATA, "email": "bad"}, HTTP_HX_REQUEST="true")
        self.assertNotContains(r, "Message sent")
        self.assertEqual(ContactMessage.objects.count(), 1)

    def test_plain_post_redirects_and_honeypot(self):
        url = reverse("contact:index")
        self.assertRedirects(self.client.post(url, DATA), url)
        self.client.post(url, {**DATA, "website": "spam"})
        self.assertEqual(ContactMessage.objects.count(), 1)
