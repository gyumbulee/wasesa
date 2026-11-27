from django.db import models
from django.urls import reverse
from django.utils import timezone
from django.utils.text import slugify


class AnnouncementQuerySet(models.QuerySet):
    def published(self):
        return self.filter(is_published=True, published_at__lte=timezone.now())


class Announcement(models.Model):
    class Category(models.TextChoices):
        NEWS = "news", "News"
        NOTICE = "notice", "Notice"
        OFFICIAL = "official", "Official update"

    title = models.CharField(max_length=200)
    slug = models.SlugField(max_length=220, unique=True, blank=True)
    category = models.CharField(max_length=10, choices=Category.choices, default=Category.NEWS)
    summary = models.CharField(max_length=300, help_text="Short teaser shown in lists.")
    body = models.TextField()
    image = models.ImageField(upload_to="announcements/", blank=True)
    published_at = models.DateTimeField(default=timezone.now)
    is_pinned = models.BooleanField(default=False)
    is_published = models.BooleanField(default=True)
    is_demo = models.BooleanField(default=True, help_text="Untick once this is a real, confirmed record.")

    objects = AnnouncementQuerySet.as_manager()

    class Meta:
        ordering = ["-is_pinned", "-published_at"]

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.title)[:200] or "post"
            slug, n = base, 2
            while Announcement.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug, n = f"{base}-{n}", n + 1
            self.slug = slug
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("announcements:detail", args=[self.slug])
