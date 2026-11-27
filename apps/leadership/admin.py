from django.contrib import admin

from .models import Officer


@admin.register(Officer)
class OfficerAdmin(admin.ModelAdmin):
    list_display = ("position", "name", "tier", "order", "is_active", "is_demo")
    list_filter = ("tier", "is_active", "is_demo")
    search_fields = ("name", "position")
    prepopulated_fields = {"slug": ("position",)}
