from django.contrib import messages
from django.db.models import Count
from django.shortcuts import redirect, render

from .forms import MemberRegistrationForm
from .models import Member

CATEGORY_INFO = [
    ("active", "bi-mortarboard", "Active students", "Wase indigenes currently enrolled in higher institutions anywhere in Nigeria."),
    ("graduate", "bi-award", "Graduates", "Members who have completed their studies."),
    ("alumni", "bi-bookmark-heart", "Alumni / former students", "Former students who remain connected to the association."),
]


def index(request):
    approved = Member.objects.filter(status=Member.Status.APPROVED)
    counts = dict(approved.values_list("category").annotate(n=Count("id")))
    categories = [
        {"key": k, "icon": i, "title": t, "text": x, "count": counts.get(k, 0)}
        for k, i, t, x in CATEGORY_INFO
    ]
    return render(request, "members/index.html", {
        "categories": categories,
        "total": sum(counts.values()),
        "stats_are_sample": approved.filter(is_demo=True).exists(),
    })


def join(request):
    initial = {"category": request.GET.get("category", "")}
    form = MemberRegistrationForm(request.POST or None, initial=initial)
    if request.method == "POST" and form.is_valid():
        form.save()  # status defaults to "pending"; officers review in the dashboard
        messages.success(request, "Thank you. Your registration has been received and will be reviewed by the membership officers.")
        return redirect("membership:index")
    return render(request, "members/join.html", {"form": form})
