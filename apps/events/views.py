from django.shortcuts import get_object_or_404, render
from django.views.decorators.vary import vary_on_headers

from .models import Event


@vary_on_headers("HX-Request")
def event_list(request):
    tab = "past" if request.GET.get("tab") == "past" else "upcoming"
    kind = request.GET.get("kind", "")
    events = Event.objects.past() if tab == "past" else Event.objects.upcoming()
    if kind in Event.Kind.values:
        events = events.filter(kind=kind)
    else:
        kind = ""
    context = {"events": events, "tab": tab, "kind": kind, "kinds": Event.Kind.choices}
    template = "events/_results.html" if request.headers.get("HX-Request") else "events/list.html"
    return render(request, template, context)


def event_detail(request, slug):
    event = get_object_or_404(Event.objects.published(), slug=slug)
    return render(request, "events/detail.html", {"event": event})
