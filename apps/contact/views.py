from django.contrib import messages
from django.conf import settings
from django.shortcuts import redirect, render
from django.views.decorators.vary import vary_on_headers

from .forms import ContactForm


@vary_on_headers("HX-Request")
def index(request):
    is_htmx = bool(request.headers.get("HX-Request"))
    form = ContactForm(request.POST or None)
    sent = False
    if request.method == "POST" and form.is_valid():
        if not form.cleaned_data.get("website"):  # honeypot: silently drop bot posts
            form.save()
        if not is_htmx:
            messages.success(request, "Thank you. Your message has been sent.")
            return redirect("contact:index")
        sent, form = True, ContactForm()
    if is_htmx and request.method == "POST":
        return render(request, "contact/_form.html", {"form": form, "sent": sent})
    return render(request, "contact/index.html", {
        "form": form,
        "sent": False,
        "office_lat": settings.OFFICE_LATITUDE,
        "office_lng": settings.OFFICE_LONGITUDE,
    })
