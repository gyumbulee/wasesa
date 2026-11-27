from django.urls import path

from . import views

app_name = "elcom"

urlpatterns = [
    path("", views.index, name="index"),
    path("candidates/<slug:slug>/", views.candidate_detail, name="candidate"),
    path("<slug:tab>/", views.index, name="tab"),
]
