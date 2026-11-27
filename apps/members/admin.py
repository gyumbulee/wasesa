from django.contrib import admin

from .models import Member


@admin.action(description="Approve selected members")
def approve(modeladmin, request, queryset):
    queryset.update(status=Member.Status.APPROVED)


@admin.register(Member)
class MemberAdmin(admin.ModelAdmin):
    list_display = ("full_name", "category", "institution", "status", "created_at", "is_demo")
    list_filter = ("category", "status", "is_demo")
    search_fields = ("full_name", "email", "institution")
    actions = [approve]
