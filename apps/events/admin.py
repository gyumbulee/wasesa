from django.contrib import admin

from .models import Event


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ("title", "kind", "start", "venue", "is_published", "is_demo")
    list_filter = ("kind", "is_published", "is_demo")
    search_fields = ("title", "summary", "venue")
    date_hierarchy = "start"
    prepopulated_fields = {"slug": ("title",)}
