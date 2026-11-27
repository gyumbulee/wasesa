from django.shortcuts import render

from apps.announcements.models import Announcement
from apps.events.models import Event

QUICK_LINKS = [
    {"icon": "bi-people", "title": "Join WASESA", "text": "Active students, graduates and alumni.", "url": "membership:index"},
    {"icon": "bi-megaphone", "title": "Latest News", "text": "Notices and official updates.", "url": "announcements:list"},
    {"icon": "bi-calendar-event", "title": "Events", "text": "Meetings, conventions and seminars.", "url": "events:list"},
    {"icon": "bi-check2-square", "title": "ELCOM", "text": "Electoral committee and timetable.", "url": "elcom:index"},
]

HIGHLIGHTS = [
    {"icon": "bi-mortarboard", "title": "Active Students", "text": "Wase indigenes currently enrolled in higher institutions anywhere in Nigeria."},
    {"icon": "bi-award", "title": "Graduates", "text": "Members who have completed their studies and continue to serve the community."},
    {"icon": "bi-bookmark-heart", "title": "Alumni", "text": "Former students who remain connected to the association."},
]


def home(request):
    latest = Announcement.objects.published()[:3]
    return render(request, "core/home.html", {"quick_links": QUICK_LINKS, "highlights": HIGHLIGHTS, "latest_news": latest, "upcoming_events": Event.objects.upcoming()[:3]})


ABOUT_SECTIONS = [
    {"icon": "bi-clock-history", "title": "History", "text": "The association's official history will be added once supplied."},
    {"icon": "bi-bullseye", "title": "Mission", "text": "The official mission statement will be added once confirmed."},
    {"icon": "bi-eye", "title": "Vision", "text": "The official vision statement will be added once confirmed."},
    {"icon": "bi-list-check", "title": "Objectives", "text": "The association's objectives will be listed here once confirmed."},
    {"icon": "bi-journal-text", "title": "Constitution", "text": "Constitutional provisions will be published here only when the official document is provided. None are invented."},
]


def about(request):
    return render(request, "core/about.html", {"sections": ABOUT_SECTIONS})


def privacy(request):
    return render(request, "core/privacy.html")
