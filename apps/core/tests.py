"""Site-wide smoke and accessibility checks across every public and portal page."""
from html.parser import HTMLParser

from django.contrib.auth import get_user_model
from django.conf import settings
from django.core.management import call_command
from django.test import TestCase, override_settings
from django.urls import reverse


class Audit(HTMLParser):
    """Collects the structural facts we assert on."""

    def __init__(self):
        super().__init__()
        self.h1 = 0
        self.ids, self.dup_ids = set(), set()
        self.imgs_without_alt = 0
        self.labels_for, self.fields = set(), []
        self.main = 0
        self.html_lang = ""
        self.title = False
        self._in_title = False
        self._label_depth = 0

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "html":
            self.html_lang = a.get("lang", "")
        if tag == "h1":
            self.h1 += 1
        if tag == "main":
            self.main += 1
        if tag == "title":
            self._in_title = True
        if tag == "label":
            self._label_depth += 1
            if a.get("for"):
                self.labels_for.add(a["for"])
        if "id" in a:
            (self.dup_ids if a["id"] in self.ids else self.ids).add(a["id"])
        if tag == "img" and "alt" not in a:
            self.imgs_without_alt += 1
        if tag in ("input", "select", "textarea"):
            if a.get("type") in ("hidden", "submit", "button", "radio", "checkbox") and tag == "input":
                if a.get("type") in ("radio", "checkbox"):
                    self.fields.append((a.get("id"), a.get("aria-label"), self._label_depth > 0))
                return
            self.fields.append((a.get("id"), a.get("aria-label"), self._label_depth > 0))

    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title = False
        if tag == "label":
            self._label_depth -= 1

    def handle_data(self, data):
        if self._in_title and data.strip():
            self.title = True

    def unlabelled(self):
        return [f for f in self.fields if not (f[0] in self.labels_for or f[1] or f[2])]


PUBLIC = ["core:home", "core:about", "core:privacy", "leadership:list", "announcements:list", "events:list",
          "membership:index", "membership:join", "contact:index", "elcom:index"]
ELCOM_TABS = ["committee", "guidelines", "timetable", "candidates", "results"]


class SiteAuditTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_demo", verbosity=0)
        cls.staff = get_user_model().objects.create_user("auditor", password="pw-audit-1", is_staff=True)

    def audit(self, url):
        r = self.client.get(url)
        self.assertEqual(r.status_code, 200, url)
        p = Audit()
        p.feed(r.content.decode())
        self.assertEqual(p.html_lang, "en-GB", url)
        self.assertTrue(p.title, f"{url} has no title")
        self.assertEqual(p.main, 1, f"{url} should have one <main>")
        self.assertLessEqual(p.h1, 1, f"{url} has more than one h1")
        self.assertEqual(p.dup_ids, set(), f"{url} has duplicate ids")
        self.assertEqual(p.imgs_without_alt, 0, f"{url} has images without alt")
        self.assertEqual(p.unlabelled(), [], f"{url} has unlabelled form controls")
        return r

    def test_public_pages(self):
        urls = [reverse(n) for n in PUBLIC] + [reverse("elcom:tab", args=[t]) for t in ELCOM_TABS]
        urls += ["/leadership/president/", "/news/sample-1-news/", "/events/sample-2-convention/",
                 "/elcom/candidates/sample-candidate-01/"]
        for u in urls:
            self.audit(u)

    def test_no_third_party_requests_in_pages(self):
        for n in PUBLIC:
            html = self.client.get(reverse(n)).content.decode()
            self.assertNotIn("googleapis", html)
            self.assertNotIn("gstatic", html)

    def test_portal_pages(self):
        self.client.force_login(self.staff)
        names = ["overview", "members", "announcements", "announcement_new", "events", "event_new", "inbox",
                 "ledger", "ledger_new", "levies", "levy_new", "elcom_candidates"]
        urls = [reverse(f"portal:{n}") for n in names]
        urls += [reverse("portal:workspace", args=[k]) for k in (
            "president", "vice-president", "general-secretary", "assistant-secretary", "treasurer",
            "financial-secretary", "pro", "welfare-director", "social-director", "elcom", "other-officers")]
        urls += [reverse("portal:tracker", args=[a]) for a in ("welfare", "social", "other")]
        for u in urls:
            self.audit(u)

    @override_settings(DEBUG=False, ALLOWED_HOSTS=["testserver"])
    def test_branded_404(self):
        r = self.client.get("/definitely-not-here/")
        self.assertEqual(r.status_code, 404)
        self.assertContains(r, "couldn", status_code=404)

    def test_static_fonts_declared_locally(self):
        css = (settings.BASE_DIR / "static" / "css" / "fonts.css").read_text()
        self.assertIn("font-display:swap", css)
        self.assertNotIn("http", css)
