from django.http import Http404
from django.shortcuts import get_object_or_404, render
from django.views.decorators.vary import vary_on_headers

from .models import Candidate, Election, Guideline

TABS = [
    ("overview", "Overview", "bi-info-circle"),
    ("committee", "Committee", "bi-people"),
    ("guidelines", "Guidelines", "bi-journal-check"),
    ("timetable", "Timetable", "bi-calendar-week"),
    ("candidates", "Candidates", "bi-person-vcard"),
    ("results", "Results", "bi-bar-chart"),
]
TAB_KEYS = [t[0] for t in TABS]


def current_election():
    return Election.objects.filter(is_current=True).first() or Election.objects.first()


@vary_on_headers("HX-Request")
def index(request, tab="overview"):
    if tab not in TAB_KEYS:
        raise Http404("Unknown ELCOM section")
    election = current_election()
    ctx = {"election": election, "tab": tab, "tabs": TABS, "panel_template": f"elections/tabs/{tab}.html"}

    if election:
        if tab == "overview":
            ctx["stage_count"] = election.timetable.count()
            ctx["office_count"] = election.offices.count()
            ctx["candidate_count"] = Candidate.objects.filter(
                office__election=election, screening_status=Candidate.Screening.CLEARED).count()
        elif tab == "committee":
            ctx["committee"] = election.committee.all()
        elif tab == "timetable":
            ctx["entries"] = election.timetable.all()
        elif tab == "candidates":
            ctx["offices"] = [
                (o, o.candidates.filter(screening_status=Candidate.Screening.CLEARED))
                for o in election.offices.all()
            ]
        elif tab == "results" and election.results_published:
            ctx["results"] = [o.result_rows() for o in election.offices.all()]
    if tab == "guidelines":
        ctx["guidelines"] = Guideline.objects.all()

    template = "elections/_block.html" if request.headers.get("HX-Request") else "elections/index.html"
    return render(request, template, ctx)


def candidate_detail(request, slug):
    cand = get_object_or_404(Candidate, slug=slug, screening_status=Candidate.Screening.CLEARED)
    return render(request, "elections/candidate.html", {"candidate": cand})
