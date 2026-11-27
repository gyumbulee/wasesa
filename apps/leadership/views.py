from django.shortcuts import get_object_or_404, render

from .models import Officer


def officer_list(request):
    officers = Officer.objects.filter(is_active=True)
    return render(request, "leadership/list.html", {
        "executives": officers.filter(tier=Officer.Tier.EXECUTIVE),
        "appointed": officers.filter(tier=Officer.Tier.APPOINTED),
    })


def officer_detail(request, slug):
    officer = get_object_or_404(Officer, slug=slug, is_active=True)
    return render(request, "leadership/detail.html", {"officer": officer})
