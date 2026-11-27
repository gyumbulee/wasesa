from django.contrib.auth import views as auth_views
from django.urls import path

from . import views
from .forms import PortalAuthForm

app_name = "portal"

urlpatterns = [
    path("login/", auth_views.LoginView.as_view(template_name="dashboard/login.html", authentication_form=PortalAuthForm, redirect_authenticated_user=True), name="login"),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("", views.overview, name="overview"),
    path("w/<slug:role>/", views.workspace, name="workspace"),
    path("members/", views.members, name="members"),
    path("members/<int:pk>/status/", views.member_status, name="member_status"),
    path("announcements/", views.announcements, name="announcements"),
    path("announcements/new/", views.announcement_form, name="announcement_new"),
    path("announcements/<int:pk>/edit/", views.announcement_form, name="announcement_edit"),
    path("announcements/<int:pk>/toggle/", views.announcement_toggle, name="announcement_toggle"),
    path("events/", views.events, name="events"),
    path("events/new/", views.event_form, name="event_new"),
    path("events/<int:pk>/edit/", views.event_form, name="event_edit"),
    path("events/<int:pk>/toggle/", views.event_toggle, name="event_toggle"),
    path("ledger/", views.ledger, name="ledger"),
    path("ledger/new/", views.ledger_form, name="ledger_new"),
    path("ledger/<int:pk>/edit/", views.ledger_form, name="ledger_edit"),
    path("levies/", views.levies, name="levies"),
    path("levies/new/", views.levy_form, name="levy_new"),
    path("levies/<int:pk>/edit/", views.levy_form, name="levy_edit"),
    path("levies/<int:pk>/settle/", views.levy_settle, name="levy_settle"),
    path("tracker/<slug:area>/", views.tracker, name="tracker"),
    path("tracker/<slug:area>/new/", views.tracker_form, name="tracker_new"),
    path("tracker/<slug:area>/<int:pk>/edit/", views.tracker_form, name="tracker_edit"),
    path("tracker/<slug:area>/<int:pk>/status/", views.tracker_status, name="tracker_status"),
    path("elcom/candidates/", views.elcom_candidates, name="elcom_candidates"),
    path("elcom/candidates/<int:pk>/screening/", views.candidate_screening, name="candidate_screening"),
    path("elcom/candidates/<int:pk>/votes/", views.candidate_votes, name="candidate_votes"),
    path("elcom/election/<int:pk>/publish/", views.election_publish, name="election_publish"),
    path("messages/", views.inbox, name="inbox"),
    path("messages/<int:pk>/read/", views.message_read, name="message_read"),
]
