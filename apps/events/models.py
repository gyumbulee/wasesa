from django.db import models
from django.db.models import Q
from django.urls import reverse
from django.utils import timezone
from django.utils.text import slugify


class EventQuerySet(models.QuerySet):
    def published(self):
        return self.filter(is_published=True)

    def upcoming(self):
        now = timezone.now()
        return self.published().filter(Q(end__gte=now) | Q(end__isnull=True, start__gte=now)).order_by("start")

    def past(self):
        now = timezone.now()
        return self.published().exclude(Q(end__gte=now) | Q(end__isnull=True, start__gte=now)).order_by("-start")


class Event(models.Model):
    class Kind(models.TextChoices):
        MEETING = "meeting", "Meeting"
        CONVENTION = "convention", "Convention"
        SEMINAR = "seminar", "Seminar"
        PROGRAMME = "programme", "Programme"
        OTHER = "other", "Other"

    title = models.CharField(max_length=200)
    slug = models.SlugField(max_length=220, unique=True, blank=True)
    kind = models.CharField(max_length=12, choices=Kind.choices, default=Kind.MEETING)
    summary = models.CharField(max_length=300)
    description = models.TextField(blank=True)
    start = models.DateTimeField()
    end = models.DateTimeField(null=True, blank=True)
    venue = models.CharField(max_length=200, blank=True, help_text="Leave blank if not yet confirmed.")
    image = models.ImageField(upload_to="events/", blank=True)
    is_published = models.BooleanField(default=True)
    is_demo = models.BooleanField(default=True, help_text="Untick once this is a real, confirmed record.")

    objects = EventQuerySet.as_manager()

    class Meta:
        ordering = ["-start"]

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.title)[:200] or "event"
            slug, n = base, 2
            while Event.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug, n = f"{base}-{n}", n + 1
            self.slug = slug
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("events:detail", args=[self.slug])

    @property
    def is_upcoming(self):
        return (self.end or self.start) >= timezone.now()
