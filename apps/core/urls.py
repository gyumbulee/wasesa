from django.urls import path

from . import views

app_name = "core"

# Section pages live in their own apps; core holds home, about and privacy.
urlpatterns = [
    path("", views.home, name="home"),
    path("about/", views.about, name="about"),
    path("privacy/", views.privacy, name="privacy"),
]
