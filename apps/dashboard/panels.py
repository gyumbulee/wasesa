"""Reusable dashboard panels. Each builder returns the data its template needs."""
from django.db.models import Count, F, Sum

from apps.announcements.models import Announcement
from apps.contact.models import ContactMessage
from apps.elections.models import Candidate
from apps.elections.views import current_election
from apps.events.models import Event
from apps.members.models import Member

from .models import ActivityLog, LedgerEntry, LevyRecord, TrackerItem


def _sample_members():
    return Member.objects.filter(is_demo=True).exists()


def stats(request):
    approved = Member.objects.filter(status=Member.Status.APPROVED)
    return {
        "sample": _sample_members(),
        "cards": [
            {"label": "Approved members", "value": approved.count(), "icon": "bi-people"},
            {"label": "Pending approvals", "value": Member.objects.filter(status=Member.Status.PENDING).count(), "icon": "bi-hourglass-split"},
            {"label": "Published announcements", "value": Announcement.objects.filter(is_published=True).count(), "icon": "bi-megaphone"},
            {"label": "Upcoming events", "value": Event.objects.upcoming().count(), "icon": "bi-calendar-event"},
        ],
    }


def breakdown(request):
    counts = dict(Member.objects.filter(status=Member.Status.APPROVED).values_list("category").annotate(n=Count("id")))
    top = max(counts.values(), default=0)
    rows = [{"label": label, "n": counts.get(key, 0), "pct": round(counts.get(key, 0) * 100 / top) if top else 0}
            for key, label in Member.Category.choices]
    return {"rows": rows, "sample": _sample_members()}


def pending_members(request):
    qs = Member.objects.filter(status=Member.Status.PENDING)
    return {"members": qs[:5], "total": qs.count()}


def upcoming_events(request):
    return {"events": Event.objects.upcoming()[:3]}


def recent_announcements(request):
    return {"items": Announcement.objects.all().order_by("-published_at")[:5]}


def activity(request):
    return {"entries": ActivityLog.objects.all()[:8]}


def messages_panel(request):
    qs = ContactMessage.objects.filter(is_read=False)
    return {"messages": qs[:5], "total": qs.count()}


# ---- finance ----
def ledger_summary(request):
    def total(kind):
        return LedgerEntry.objects.filter(kind=kind).aggregate(t=Sum("amount"))["t"] or 0
    income, expense = total(LedgerEntry.Kind.INCOME), total(LedgerEntry.Kind.EXPENSE)
    return {"income": income, "expense": expense, "balance": income - expense,
            "sample": LedgerEntry.objects.filter(is_demo=True).exists()}


def ledger_categories(request):
    rows = list(LedgerEntry.objects.filter(kind=LedgerEntry.Kind.EXPENSE)
                .values("category").annotate(total=Sum("amount")).order_by("-total")[:6])
    top = max((r["total"] for r in rows), default=0)
    for r in rows:
        r["pct"] = round(float(r["total"]) * 100 / float(top)) if top else 0
    return {"rows": rows, "sample": LedgerEntry.objects.filter(is_demo=True).exists()}


def recent_ledger(request):
    return {"entries": LedgerEntry.objects.all()[:6]}


def levy_summary(request):
    agg = LevyRecord.objects.aggregate(due=Sum("amount_due"), received=Sum("amount_received"))
    due, received = agg["due"] or 0, agg["received"] or 0
    return {
        "due": due, "received": received, "outstanding": max(due - received, 0),
        "pct": round(float(received) * 100 / float(due)) if due else 0,
        "settled": LevyRecord.objects.filter(amount_received__gte=F("amount_due")).count(),
        "open": LevyRecord.objects.filter(amount_received__lt=F("amount_due")).count(),
        "sample": LevyRecord.objects.filter(is_demo=True).exists(),
    }


def levy_outstanding(request):
    qs = LevyRecord.objects.filter(amount_received__lt=F("amount_due")).select_related("member")
    return {"records": qs[:6], "total": qs.count()}


# ---- trackers (welfare / social / other) ----
def _tracker_summary(area):
    def build(request):
        qs = TrackerItem.objects.filter(area=area)
        counts = dict(qs.values_list("status").annotate(n=Count("id")))
        return {"area": area, "cards": [
            {"label": "Open", "value": counts.get("open", 0), "icon": "bi-circle"},
            {"label": "In progress", "value": counts.get("in_progress", 0), "icon": "bi-arrow-repeat"},
            {"label": "Done", "value": counts.get("done", 0), "icon": "bi-check-circle"},
        ], "sample": qs.filter(is_demo=True).exists()}
    return build


def _tracker_items(area):
    def build(request):
        qs = TrackerItem.objects.filter(area=area).exclude(status=TrackerItem.Status.DONE)
        return {"area": area, "items": qs[:6], "total": qs.count()}
    return build


# ---- ELCOM ----
def elcom_overview(request):
    return {"election": current_election()}


def elcom_screening(request):
    election = current_election()
    qs = Candidate.objects.filter(office__election=election, screening_status=Candidate.Screening.PENDING) if election else Candidate.objects.none()
    return {"candidates": qs[:6], "total": qs.count()}


def elcom_timetable(request):
    election = current_election()
    return {"entries": election.timetable.all() if election else []}


# (title, template, builder, wide). Wide panels render full-width and draw their own cards.
PANELS = {
    "stats": ("Key figures", "dashboard/panels/stats.html", stats, True),
    "breakdown": ("Members by category", "dashboard/panels/breakdown.html", breakdown, False),
    "pending_members": ("Approvals queue", "dashboard/panels/pending_members.html", pending_members, False),
    "upcoming_events": ("Upcoming events", "dashboard/panels/upcoming_events.html", upcoming_events, False),
    "recent_announcements": ("Recent announcements", "dashboard/panels/recent_announcements.html", recent_announcements, False),
    "activity": ("Recent activity", "dashboard/panels/activity.html", activity, False),
    "messages": ("Unread messages", "dashboard/panels/messages.html", messages_panel, False),
    "ledger_summary": ("Financial summary", "dashboard/panels/ledger_summary.html", ledger_summary, True),
    "ledger_categories": ("Expenditure by category", "dashboard/panels/ledger_categories.html", ledger_categories, False),
    "recent_ledger": ("Recent ledger entries", "dashboard/panels/recent_ledger.html", recent_ledger, False),
    "levy_summary": ("Dues and levies", "dashboard/panels/levy_summary.html", levy_summary, True),
    "levy_outstanding": ("Largest outstanding balances", "dashboard/panels/levy_outstanding.html", levy_outstanding, False),
    "welfare_summary": ("Welfare overview", "dashboard/panels/tracker_summary.html", _tracker_summary("welfare"), True),
    "welfare_items": ("Active welfare items", "dashboard/panels/tracker_items.html", _tracker_items("welfare"), False),
    "social_summary": ("Social overview", "dashboard/panels/tracker_summary.html", _tracker_summary("social"), True),
    "social_items": ("Active social programmes", "dashboard/panels/tracker_items.html", _tracker_items("social"), False),
    "other_summary": ("Task overview", "dashboard/panels/tracker_summary.html", _tracker_summary("other"), True),
    "other_items": ("Active tasks", "dashboard/panels/tracker_items.html", _tracker_items("other"), False),
    "elcom_overview": ("Election", "dashboard/panels/elcom_overview.html", elcom_overview, False),
    "elcom_screening": ("Screening queue", "dashboard/panels/elcom_screening.html", elcom_screening, False),
    "elcom_timetable": ("Timetable", "dashboard/panels/elcom_timetable.html", elcom_timetable, False),
}


def build(keys, request):
    out = []
    for k in keys:
        title, template, fn, wide = PANELS[k]
        out.append({"key": k, "title": title, "template": template, "wide": wide, "data": fn(request)})
    return out
