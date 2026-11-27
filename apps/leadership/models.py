from django.db import models
from django.urls import reverse
from django.utils.text import slugify


class Officer(models.Model):
    class Tier(models.TextChoices):
        EXECUTIVE = "executive", "Executive officers"
        APPOINTED = "appointed", "Appointed officers"

    name = models.CharField(max_length=120)
    position = models.CharField(max_length=80, help_text="e.g. President, General Secretary")
    slug = models.SlugField(max_length=90, unique=True, blank=True)
    tier = models.CharField(max_length=12, choices=Tier.choices, default=Tier.EXECUTIVE)
    portfolio = models.TextField(blank=True, help_text="Responsibilities of this office.")
    bio = models.TextField(blank=True)
    photo = models.ImageField(upload_to="leadership/", blank=True)
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=30, blank=True)
    order = models.PositiveSmallIntegerField(default=100, help_text="Lower numbers appear first.")
    is_active = models.BooleanField(default=True)
    is_demo = models.BooleanField(default=True, help_text="Untick once this is a real, confirmed record.")

    class Meta:
        ordering = ["order", "position"]

    def __str__(self):
        return f"{self.position}: {self.name}"

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.position)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("leadership:detail", args=[self.slug])

    @property
    def initials(self):
        words = [w for w in self.position.replace("&", " ").split() if w[0].isalpha()]
        return "".join(w[0] for w in words[:2]).upper() or "W"
