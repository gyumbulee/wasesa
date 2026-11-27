from django.db import models
from django.urls import reverse
from django.utils import timezone
from django.utils.text import slugify


class Election(models.Model):
    title = models.CharField(max_length=200)
    slug = models.SlugField(max_length=220, unique=True, blank=True)
    description = models.TextField(blank=True)
    is_current = models.BooleanField(default=True, help_text="The election shown on the public ELCOM pages.")
    results_published = models.BooleanField(default=False)
    is_demo = models.BooleanField(default=True, help_text="Untick once this is a real, confirmed election.")

    class Meta:
        ordering = ["-is_current", "-id"]

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)[:200] or "election"
        super().save(*args, **kwargs)


class CommitteeMember(models.Model):
    election = models.ForeignKey(Election, on_delete=models.CASCADE, related_name="committee")
    name = models.CharField(max_length=120)
    role = models.CharField(max_length=80, help_text="e.g. Chairman, Secretary, Member")
    bio = models.TextField(blank=True)
    photo = models.ImageField(upload_to="elcom/", blank=True)
    order = models.PositiveSmallIntegerField(default=100)
    is_demo = models.BooleanField(default=True)

    class Meta:
        ordering = ["order", "id"]

    def __str__(self):
        return f"{self.role}: {self.name}"

    @property
    def initials(self):
        words = [w for w in self.role.split() if w[0].isalpha()]
        return "".join(w[0] for w in words[:2]).upper() or "E"


class Guideline(models.Model):
    title = models.CharField(max_length=150)
    body = models.TextField()
    order = models.PositiveSmallIntegerField(default=100)
    is_demo = models.BooleanField(default=True)

    class Meta:
        ordering = ["order", "id"]

    def __str__(self):
        return self.title


class TimetableEntry(models.Model):
    class Stage(models.TextChoices):
        NOMINATION = "nomination", "Nomination"
        SCREENING = "screening", "Screening"
        CAMPAIGN = "campaign", "Campaign"
        ELECTION = "election", "Election day"
        RESULTS = "results", "Results"
        OTHER = "other", "Other"

    election = models.ForeignKey(Election, on_delete=models.CASCADE, related_name="timetable")
    stage = models.CharField(max_length=12, choices=Stage.choices, default=Stage.OTHER)
    title = models.CharField(max_length=150)
    start_date = models.DateField()
    end_date = models.DateField(null=True, blank=True)
    description = models.CharField(max_length=300, blank=True)
    is_demo = models.BooleanField(default=True)

    class Meta:
        ordering = ["start_date", "id"]
        verbose_name_plural = "timetable entries"

    def __str__(self):
        return self.title

    @property
    def status(self):
        today = timezone.localdate()
        end = self.end_date or self.start_date
        if end < today:
            return "completed"
        if self.start_date <= today:
            return "ongoing"
        return "upcoming"


class Office(models.Model):
    """A position being contested, e.g. President."""
    election = models.ForeignKey(Election, on_delete=models.CASCADE, related_name="offices")
    title = models.CharField(max_length=100)
    order = models.PositiveSmallIntegerField(default=100)

    class Meta:
        ordering = ["order", "id"]

    def __str__(self):
        return self.title

    def result_rows(self):
        """Cleared candidates with votes, percentages and the leading candidate flagged (ties are not hidden)."""
        cands = [c for c in self.candidates.filter(screening_status=Candidate.Screening.CLEARED) if c.votes is not None]
        total = sum(c.votes for c in cands)
        top = max((c.votes for c in cands), default=None)
        leaders = [c for c in cands if c.votes == top] if top else []
        rows = []
        for c in sorted(cands, key=lambda c: -c.votes):
            rows.append({
                "candidate": c,
                "votes": c.votes,
                "pct": round(c.votes * 100 / total, 1) if total else 0,
                "leading": c in leaders and len(leaders) == 1,
                "tied": c in leaders and len(leaders) > 1,
            })
        return {"office": self, "rows": rows, "total": total}


class Candidate(models.Model):
    class Screening(models.TextChoices):
        PENDING = "pending", "Pending screening"
        CLEARED = "cleared", "Cleared"
        NOT_CLEARED = "not_cleared", "Not cleared"

    office = models.ForeignKey(Office, on_delete=models.CASCADE, related_name="candidates")
    name = models.CharField(max_length=120)
    slug = models.SlugField(max_length=140, unique=True, blank=True)
    institution = models.CharField(max_length=200, blank=True)
    programme = models.CharField(max_length=150, blank=True)
    manifesto = models.TextField(blank=True)
    photo = models.ImageField(upload_to="elcom/candidates/", blank=True)
    screening_status = models.CharField(max_length=12, choices=Screening.choices, default=Screening.PENDING)
    votes = models.PositiveIntegerField(null=True, blank=True, help_text="Enter only for a published, real result.")
    is_demo = models.BooleanField(default=True)

    class Meta:
        ordering = ["office__order", "name"]

    def __str__(self):
        return f"{self.name} ({self.office.title})"

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(f"{self.name}-{self.office.title}")[:130] or "candidate"
            slug, n = base, 2
            while Candidate.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug, n = f"{base}-{n}", n + 1
            self.slug = slug
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("elcom:candidate", args=[self.slug])

    @property
    def initials(self):
        parts = [w for w in self.name.split() if w[0].isalnum()]
        return "".join(w[0] for w in parts[:2]).upper() or "C"
