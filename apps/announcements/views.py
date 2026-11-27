from urllib.parse import urlencode

from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, render
from django.views.decorators.vary import vary_on_headers

from .models import Announcement

PAGE_SIZE = 6


@vary_on_headers("HX-Request")
def announcement_list(request):
    """Full page normally; just the results block when requested by HTMX."""
    category = request.GET.get("category", "")
    q = request.GET.get("q", "").strip()

    qs = Announcement.objects.published()
    if category in Announcement.Category.values:
        qs = qs.filter(category=category)
    else:
        category = ""
    if q:
        qs = qs.filter(Q(title__icontains=q) | Q(summary__icontains=q) | Q(body__icontains=q))

    page = Paginator(qs, PAGE_SIZE).get_page(request.GET.get("page"))
    context = {
        "page": page,
        "category": category,
        "q": q,
        "categories": Announcement.Category.choices,
        "qs": urlencode({k: v for k, v in (("category", category), ("q", q)) if v}),
    }
    template = "announcements/_results.html" if request.headers.get("HX-Request") else "announcements/list.html"
    return render(request, template, context)


def announcement_detail(request, slug):
    item = get_object_or_404(Announcement.objects.published(), slug=slug)
    related = Announcement.objects.published().exclude(pk=item.pk).filter(category=item.category)[:3]
    return render(request, "announcements/detail.html", {"item": item, "related": related})
