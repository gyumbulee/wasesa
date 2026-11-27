from django.db import models


class ActivityLog(models.Model):
    """Simple audit trail shown in the portal's activity feed."""
    actor = models.CharField(max_length=150, blank=True)
    message = models.CharField(max_length=300)
    created_at = models.DateTimeField(auto_now_add=True)
    is_demo = models.BooleanField(default=False)

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return self.message


def log_activity(request, message):
    ActivityLog.objects.create(actor=request.user.get_username(), message=message[:300])


class LedgerEntry(models.Model):
    """Simple bookkeeping line for the Treasurer. Records only; no payments are processed."""
    class Kind(models.TextChoices):
        INCOME = "income", "Income"
        EXPENSE = "expense", "Expenditure"

    date = models.DateField()
    kind = models.CharField(max_length=8, choices=Kind.choices)
    category = models.CharField(max_length=80)
    description = models.CharField(max_length=200, blank=True)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    is_demo = models.BooleanField(default=True, help_text="Sample figure, not an official record.")

    class Meta:
        ordering = ["-date", "-id"]
        verbose_name_plural = "ledger entries"

    def __str__(self):
        return f"{self.get_kind_display()}: {self.category} ({self.amount})"


class LevyRecord(models.Model):
    """Dues or levy owed by a member, tracked by the Financial Secretary. Bookkeeping only."""
    member = models.ForeignKey("members.Member", on_delete=models.CASCADE, related_name="levies")
    label = models.CharField(max_length=120, help_text="e.g. Annual dues")
    amount_due = models.DecimalField(max_digits=12, decimal_places=2)
    amount_received = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    due_date = models.DateField(null=True, blank=True)
    is_demo = models.BooleanField(default=True, help_text="Sample figure, not an official record.")

    class Meta:
        ordering = ["member__full_name", "id"]

    def __str__(self):
        return f"{self.label}: {self.member.full_name}"

    @property
    def outstanding(self):
        return max(self.amount_due - self.amount_received, 0)

    @property
    def is_settled(self):
        return self.amount_received >= self.amount_due


class TrackerItem(models.Model):
    """Generic task or case tracker used by Welfare, Social and other appointed officers.
    Deliberately holds no member names or personal details."""
    class Area(models.TextChoices):
        WELFARE = "welfare", "Welfare"
        SOCIAL = "social", "Social"
        OTHER = "other", "Other"

    class Status(models.TextChoices):
        OPEN = "open", "Open"
        IN_PROGRESS = "in_progress", "In progress"
        DONE = "done", "Done"

    area = models.CharField(max_length=8, choices=Area.choices)
    title = models.CharField(max_length=160)
    category = models.CharField(max_length=80, blank=True)
    detail = models.TextField(blank=True, help_text="Keep free of personal or sensitive details.")
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.OPEN)
    due_date = models.DateField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    is_demo = models.BooleanField(default=True, help_text="Sample item, not an official record.")

    class Meta:
        ordering = ["status", "due_date", "-id"]

    def __str__(self):
        return f"[{self.get_area_display()}] {self.title}"
