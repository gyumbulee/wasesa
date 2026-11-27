from django.contrib import admin

from .models import ActivityLog


@admin.register(ActivityLog)
class ActivityLogAdmin(admin.ModelAdmin):
    list_display = ("message", "actor", "created_at", "is_demo")
    list_filter = ("is_demo",)

from .models import LedgerEntry, LevyRecord, TrackerItem


@admin.register(LedgerEntry)
class LedgerEntryAdmin(admin.ModelAdmin):
    list_display = ("date", "kind", "category", "amount", "is_demo")
    list_filter = ("kind", "is_demo")


@admin.register(LevyRecord)
class LevyRecordAdmin(admin.ModelAdmin):
    list_display = ("member", "label", "amount_due", "amount_received", "is_demo")
    list_filter = ("is_demo",)


@admin.register(TrackerItem)
class TrackerItemAdmin(admin.ModelAdmin):
    list_display = ("title", "area", "status", "due_date", "is_demo")
    list_filter = ("area", "status", "is_demo")
