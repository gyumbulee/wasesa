from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("django-admin/", admin.site.urls),
    path("leadership/", include("apps.leadership.urls")),
    path("news/", include("apps.announcements.urls")),
    path("events/", include("apps.events.urls")),
    path("membership/", include("apps.members.urls")),
    path("contact/", include("apps.contact.urls")),
    path("portal/", include("apps.dashboard.urls")),
    path("elcom/", include("apps.elections.urls")),
    path("", include("apps.core.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
