from django.contrib import admin

from .models import Candidate, CommitteeMember, Election, Guideline, Office, TimetableEntry


class TimetableInline(admin.TabularInline):
    model = TimetableEntry
    extra = 0


class OfficeInline(admin.TabularInline):
    model = Office
    extra = 0


class CommitteeInline(admin.TabularInline):
    model = CommitteeMember
    extra = 0


@admin.register(Election)
class ElectionAdmin(admin.ModelAdmin):
    list_display = ("title", "is_current", "results_published", "is_demo")
    inlines = [CommitteeInline, TimetableInline, OfficeInline]


@admin.register(Candidate)
class CandidateAdmin(admin.ModelAdmin):
    list_display = ("name", "office", "screening_status", "votes", "is_demo")
    list_filter = ("office", "screening_status", "is_demo")
    search_fields = ("name",)


admin.site.register(Guideline)
