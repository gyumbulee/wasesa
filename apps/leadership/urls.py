from django.urls import path

from . import views

app_name = "leadership"

urlpatterns = [
    path("", views.officer_list, name="list"),
    path("<slug:slug>/", views.officer_detail, name="detail"),
]
