from django.db import models


class Member(models.Model):
    class Category(models.TextChoices):
        ACTIVE = "active", "Active student"
        GRADUATE = "graduate", "Graduate"
        ALUMNI = "alumni", "Alumni / former student"

    class Status(models.TextChoices):
        PENDING = "pending", "Pending review"
        APPROVED = "approved", "Approved"
        DECLINED = "declined", "Declined"

    full_name = models.CharField(max_length=150)
    email = models.EmailField()
    phone = models.CharField(max_length=30, blank=True)
    category = models.CharField(max_length=10, choices=Category.choices)
    institution = models.CharField(max_length=200, help_text="Institution attended or currently attending.")
    programme = models.CharField(max_length=150, blank=True, help_text="Course or programme of study.")
    graduation_year = models.PositiveSmallIntegerField(null=True, blank=True)
    community = models.CharField(max_length=120, blank=True, help_text="Ward or community in Wase, if provided.")
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PENDING)
    created_at = models.DateTimeField(auto_now_add=True)
    is_demo = models.BooleanField(default=False, help_text="Sample record, not a real person.")

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.full_name} ({self.get_category_display()})"
