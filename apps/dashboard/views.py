from django.contrib import messages
from django.contrib.auth.decorators import user_passes_test
from django.core.paginator import Paginator
from django.db.models import F, Q, Sum
from django.http import Http404, HttpResponseBadRequest
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST
from django.views.decorators.vary import vary_on_headers
from urllib.parse import urlencode

from apps.announcements.models import Announcement
from apps.contact.models import ContactMessage
from apps.elections.models import Candidate, Election
from apps.events.models import Event
from apps.members.models import Member

from . import panels
from .forms import AnnouncementForm, EventForm, LedgerForm, LevyForm, TrackerForm
from .models import LedgerEntry, LevyRecord, TrackerItem, log_activity
from .workspaces import WORKSPACES, get_workspace

PAGE_SIZE = 10


def staff_required(view):
    return user_passes_test(lambda u: u.is_active and u.is_staff, login_url="portal:login")(view)


def is_htmx(request):
    return bool(request.headers.get("HX-Request"))


def render_portal(request, template, ctx=None, active=""):
    ctx = dict(ctx or {})
    ctx.update({
        "workspaces": WORKSPACES,
        "active": active,
        "nav_counts": {
            "pending": Member.objects.filter(status=Member.Status.PENDING).count(),
            "unread": ContactMessage.objects.filter(is_read=False).count(),
        },
    })
    return render(request, template, ctx)


def paginate(request, qs, **extra_qs):
    page = Paginator(qs, PAGE_SIZE).get_page(request.GET.get("page"))
    return page, urlencode({k: v for k, v in extra_qs.items() if v})


# ---------- overview and workspaces ----------
@staff_required
def overview(request):
    return render_portal(request, "dashboard/overview.html", {
        "panels": panels.build(["stats", "breakdown", "activity"], request),
    }, active="overview")


@staff_required
def workspace(request, role):
    ws = get_workspace(role)
    if not ws:
        raise Http404("Workspace not available")
    return render_portal(request, "dashboard/workspace.html", {
        "ws": ws, "panels": panels.build(ws["panels"], request),
    }, active=f"ws-{role}")


# ---------- members ----------
@staff_required
@vary_on_headers("HX-Request")
def members(request):
    q = request.GET.get("q", "").strip()
    category = request.GET.get("category", "")
    status = request.GET.get("status", "")
    qs = Member.objects.all()
    if q:
        qs = qs.filter(Q(full_name__icontains=q) | Q(email__icontains=q) | Q(institution__icontains=q))
    if category in Member.Category.values:
        qs = qs.filter(category=category)
    else:
        category = ""
    if status in Member.Status.values:
        qs = qs.filter(status=status)
    else:
        status = ""
    page, qs_str = paginate(request, qs, q=q, category=category, status=status)
    ctx = {"page": page, "q": q, "category": category, "status": status, "qs": qs_str,
           "categories": Member.Category.choices, "statuses": Member.Status.choices}
    template = "dashboard/members/_results.html" if is_htmx(request) else "dashboard/members/list.html"
    return render_portal(request, template, ctx, active="members")


@staff_required
@require_POST
def member_status(request, pk):
    member = get_object_or_404(Member, pk=pk)
    new = request.POST.get("status", "")
    if new not in Member.Status.values:
        return HttpResponseBadRequest("Invalid status")
    member.status = new
    member.save(update_fields=["status"])
    log_activity(request, f"Set membership status to {member.get_status_display().lower()}: {member.full_name}")
    return render(request, "dashboard/members/_actions.html", {"m": member})


# ---------- announcements ----------
@staff_required
@vary_on_headers("HX-Request")
def announcements(request):
    q = request.GET.get("q", "").strip()
    state = request.GET.get("state", "")
    qs = Announcement.objects.all().order_by("-published_at")
    if q:
        qs = qs.filter(Q(title__icontains=q) | Q(summary__icontains=q))
    if state == "published":
        qs = qs.filter(is_published=True)
    elif state == "draft":
        qs = qs.filter(is_published=False)
    else:
        state = ""
    page, qs_str = paginate(request, qs, q=q, state=state)
    ctx = {"page": page, "q": q, "state": state, "qs": qs_str}
    template = "dashboard/announcements/_results.html" if is_htmx(request) else "dashboard/announcements/list.html"
    return render_portal(request, template, ctx, active="announcements")


@staff_required
def announcement_form(request, pk=None):
    instance = get_object_or_404(Announcement, pk=pk) if pk else None
    form = AnnouncementForm(request.POST or None, instance=instance)
    if request.method == "POST" and form.is_valid():
        obj = form.save()
        log_activity(request, f"{'Updated' if pk else 'Created'} announcement: {obj.title}")
        messages.success(request, "Announcement saved.")
        return redirect("portal:announcements")
    return render_portal(request, "dashboard/announcements/form.html", {"form": form, "instance": instance}, active="announcements")


@staff_required
@require_POST
def announcement_toggle(request, pk):
    obj = get_object_or_404(Announcement, pk=pk)
    obj.is_published = not obj.is_published
    obj.save(update_fields=["is_published"])
    log_activity(request, f"{'Published' if obj.is_published else 'Unpublished'} announcement: {obj.title}")
    return render(request, "dashboard/announcements/_state.html", {"a": obj})


# ---------- events ----------
@staff_required
@vary_on_headers("HX-Request")
def events(request):
    q = request.GET.get("q", "").strip()
    state = request.GET.get("state", "")
    qs = Event.objects.all().order_by("-start")
    if q:
        qs = qs.filter(Q(title__icontains=q) | Q(summary__icontains=q) | Q(venue__icontains=q))
    if state == "published":
        qs = qs.filter(is_published=True)
    elif state == "draft":
        qs = qs.filter(is_published=False)
    else:
        state = ""
    page, qs_str = paginate(request, qs, q=q, state=state)
    ctx = {"page": page, "q": q, "state": state, "qs": qs_str}
    template = "dashboard/events/_results.html" if is_htmx(request) else "dashboard/events/list.html"
    return render_portal(request, template, ctx, active="events")


@staff_required
def event_form(request, pk=None):
    instance = get_object_or_404(Event, pk=pk) if pk else None
    form = EventForm(request.POST or None, instance=instance)
    if request.method == "POST" and form.is_valid():
        obj = form.save()
        log_activity(request, f"{'Updated' if pk else 'Created'} event: {obj.title}")
        messages.success(request, "Event saved.")
        return redirect("portal:events")
    return render_portal(request, "dashboard/events/form.html", {"form": form, "instance": instance}, active="events")


@staff_required
@require_POST
def event_toggle(request, pk):
    obj = get_object_or_404(Event, pk=pk)
    obj.is_published = not obj.is_published
    obj.save(update_fields=["is_published"])
    log_activity(request, f"{'Published' if obj.is_published else 'Unpublished'} event: {obj.title}")
    return render(request, "dashboard/events/_state.html", {"e": obj})


# ---------- contact messages ----------
@staff_required
@vary_on_headers("HX-Request")
def inbox(request):
    state = request.GET.get("state", "")
    qs = ContactMessage.objects.all()
    if state == "unread":
        qs = qs.filter(is_read=False)
    else:
        state = ""
    page, qs_str = paginate(request, qs, state=state)
    ctx = {"page": page, "state": state, "qs": qs_str}
    template = "dashboard/inbox/_results.html" if is_htmx(request) else "dashboard/inbox/list.html"
    return render_portal(request, template, ctx, active="inbox")


@staff_required
@require_POST
def message_read(request, pk):
    msg = get_object_or_404(ContactMessage, pk=pk)
    msg.is_read = not msg.is_read
    msg.save(update_fields=["is_read"])
    return render(request, "dashboard/inbox/_state.html", {"m": msg})


# ---------- generic form helper ----------
def form_page(request, form, *, title, back_url, active, saved_message, log_text=None, redirect_to=None):
    """Render a simple form page; on valid POST save, log and redirect."""
    if request.method == "POST" and form.is_valid():
        obj = form.save()
        if log_text:
            log_activity(request, log_text(obj))
        messages.success(request, saved_message)
        return redirect(redirect_to or back_url)
    return render_portal(request, "dashboard/generic_form.html", {"form": form, "title": title, "back_url": back_url}, active=active)


# ---------- ledger (Treasurer) ----------
@staff_required
@vary_on_headers("HX-Request")
def ledger(request):
    q = request.GET.get("q", "").strip()
    kind = request.GET.get("kind", "")
    qs = LedgerEntry.objects.all()
    if q:
        qs = qs.filter(Q(category__icontains=q) | Q(description__icontains=q))
    if kind in LedgerEntry.Kind.values:
        qs = qs.filter(kind=kind)
    else:
        kind = ""
    page, qs_str = paginate(request, qs, q=q, kind=kind)
    ctx = {"page": page, "q": q, "kind": kind, "kinds": LedgerEntry.Kind.choices, "qs": qs_str,
           "sample": qs.filter(is_demo=True).exists()}
    template = "dashboard/ledger/_results.html" if is_htmx(request) else "dashboard/ledger/list.html"
    return render_portal(request, template, ctx, active="ledger")


@staff_required
def ledger_form(request, pk=None):
    instance = get_object_or_404(LedgerEntry, pk=pk) if pk else None
    form = LedgerForm(request.POST or None, instance=instance)
    return form_page(request, form, title="Edit ledger entry" if pk else "New ledger entry",
                     back_url=reverse("portal:ledger"), active="ledger", saved_message="Ledger entry saved.",
                     log_text=lambda o: f"{'Updated' if pk else 'Recorded'} ledger entry: {o.category}")


# ---------- levies (Financial Secretary) ----------
@staff_required
@vary_on_headers("HX-Request")
def levies(request):
    q = request.GET.get("q", "").strip()
    state = request.GET.get("state", "")
    qs = LevyRecord.objects.select_related("member")
    if q:
        qs = qs.filter(Q(member__full_name__icontains=q) | Q(label__icontains=q))
    if state == "outstanding":
        qs = qs.filter(amount_received__lt=F("amount_due"))
    elif state == "settled":
        qs = qs.filter(amount_received__gte=F("amount_due"))
    else:
        state = ""
    page, qs_str = paginate(request, qs, q=q, state=state)
    ctx = {"page": page, "q": q, "state": state, "qs": qs_str}
    template = "dashboard/levies/_results.html" if is_htmx(request) else "dashboard/levies/list.html"
    return render_portal(request, template, ctx, active="levies")


@staff_required
def levy_form(request, pk=None):
    instance = get_object_or_404(LevyRecord, pk=pk) if pk else None
    form = LevyForm(request.POST or None, instance=instance)
    return form_page(request, form, title="Edit levy record" if pk else "New levy record",
                     back_url=reverse("portal:levies"), active="levies", saved_message="Levy record saved.",
                     log_text=lambda o: f"{'Updated' if pk else 'Created'} levy record: {o.label} ({o.member.full_name})")


@staff_required
@require_POST
def levy_settle(request, pk):
    rec = get_object_or_404(LevyRecord.objects.select_related("member"), pk=pk)
    rec.amount_received = 0 if rec.is_settled else rec.amount_due
    rec.save(update_fields=["amount_received"])
    log_activity(request, f"Marked levy {'settled' if rec.is_settled else 'outstanding'}: {rec.label} ({rec.member.full_name})")
    return render(request, "dashboard/levies/_row.html", {"r": rec})


# ---------- trackers (Welfare / Social / Other) ----------
TRACKER_AREAS = {
    "welfare": ("Welfare items", "welfare-director"),
    "social": ("Social programmes", "social-director"),
    "other": ("Tasks and follow-ups", "other-officers"),
}


def tracker_area(area):
    if area not in TRACKER_AREAS:
        raise Http404("Unknown tracker")
    return TRACKER_AREAS[area]


@staff_required
@vary_on_headers("HX-Request")
def tracker(request, area):
    title, ws_key = tracker_area(area)
    state = request.GET.get("state", "")
    qs = TrackerItem.objects.filter(area=area)
    if state in TrackerItem.Status.values:
        qs = qs.filter(status=state)
    else:
        state = ""
    page, qs_str = paginate(request, qs, state=state)
    ctx = {"page": page, "state": state, "qs": qs_str, "area": area, "area_title": title, "ws_key": ws_key,
           "statuses": TrackerItem.Status.choices}
    template = "dashboard/tracker/_results.html" if is_htmx(request) else "dashboard/tracker/list.html"
    return render_portal(request, template, ctx, active=f"ws-{ws_key}")


@staff_required
def tracker_form(request, area, pk=None):
    title, ws_key = tracker_area(area)
    instance = get_object_or_404(TrackerItem, pk=pk, area=area) if pk else None
    form = TrackerForm(request.POST or None, instance=instance)
    if request.method == "POST" and form.is_valid():
        obj = form.save(commit=False)
        obj.area = area
        obj.save()
        log_activity(request, f"{'Updated' if pk else 'Added'} {area} item: {obj.title}")
        messages.success(request, "Item saved.")
        return redirect("portal:tracker", area=area)
    return render_portal(request, "dashboard/generic_form.html", {
        "form": form, "title": f"{'Edit' if pk else 'New'} item: {title}", "back_url": reverse("portal:tracker", args=[area]),
    }, active=f"ws-{ws_key}")


@staff_required
@require_POST
def tracker_status(request, area, pk):
    tracker_area(area)
    item = get_object_or_404(TrackerItem, pk=pk, area=area)
    new = request.POST.get("status", "")
    if new not in TrackerItem.Status.values:
        return HttpResponseBadRequest("Invalid status")
    item.status = new
    item.save(update_fields=["status"])
    log_activity(request, f"Set {area} item to {item.get_status_display().lower()}: {item.title}")
    return render(request, "dashboard/tracker/_state.html", {"i": item})


# ---------- ELCOM ----------
@staff_required
def elcom_candidates(request):
    election = Election.objects.filter(is_current=True).first() or Election.objects.first()
    offices = []
    if election:
        offices = [(o, o.candidates.all()) for o in election.offices.all()]
    return render_portal(request, "dashboard/elcom/candidates.html", {"election": election, "offices": offices}, active="elcom-candidates")


@staff_required
@require_POST
def candidate_screening(request, pk):
    cand = get_object_or_404(Candidate, pk=pk)
    new = request.POST.get("status", "")
    if new not in Candidate.Screening.values:
        return HttpResponseBadRequest("Invalid status")
    cand.screening_status = new
    cand.save(update_fields=["screening_status"])
    log_activity(request, f"ELCOM screening: {cand.name} set to {cand.get_screening_status_display().lower()}")
    return render(request, "dashboard/elcom/_actions.html", {"c": cand})


@staff_required
@require_POST
def candidate_votes(request, pk):
    cand = get_object_or_404(Candidate, pk=pk)
    raw = request.POST.get("votes", "").strip()
    error = ""
    if raw == "":
        cand.votes = None
    elif raw.isdigit() and int(raw) <= 10_000_000:
        cand.votes = int(raw)
    else:
        error = "Enter a whole number."
    if not error:
        cand.save(update_fields=["votes"])
        log_activity(request, f"ELCOM: recorded votes for {cand.name}")
    return render(request, "dashboard/elcom/_votes.html", {"c": cand, "error": error, "saved": not error})


@staff_required
@require_POST
def election_publish(request, pk):
    election = get_object_or_404(Election, pk=pk)
    election.results_published = not election.results_published
    election.save(update_fields=["results_published"])
    log_activity(request, f"ELCOM: results {'published' if election.results_published else 'unpublished'} for {election.title}")
    return render(request, "dashboard/elcom/_publish.html", {"election": election})
