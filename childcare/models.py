from datetime import timedelta

from django.conf import settings
from django.db import models
from django.template.defaultfilters import slugify
from django.urls import reverse
from django.utils import timezone

from childcare import countries, themes, subscriptions
from utils.roles import roles_childcare_init_new
from utils.slugify import unique_slugify

from localflavor.us.models import USStateField


def one_month_trial():
    return timezone.now() + timedelta(days=30)


class Childcare(models.Model):
    name = models.CharField(max_length=100)
    slug = models.SlugField(verbose_name="URL: kindy.at/", unique=True, max_length=100)

    logo = models.ImageField(upload_to="images/logos/", blank=True, null=True)
    slogan = models.CharField(max_length=100, blank=True)
    description = models.TextField(blank=True)

    street_address = models.CharField(max_length=100)
    city = models.CharField(max_length=100)
    state = USStateField(blank=True)

    country = countries.CountryField()

    manager = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        related_name="childcare_manager",
        on_delete=models.CASCADE,
    )
    employees = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        related_name="childcare_employees",
        blank=True,
    )

    theme = themes.ThemeField(default="default")
    theme_image = models.CharField(max_length=100, blank=True, default="default")

    email = models.CharField(max_length=100, blank=True)
    phone_number = models.CharField(max_length=100, blank=True)

    subscription = subscriptions.SubscriptionField(default="trial")
    subscription_expires = models.DateTimeField(default=one_month_trial)

    disabled = models.BooleanField(default=False)

    def __str__(self):
        return self.name

    class Meta:
        permissions = (
            ("childcare_view", "View childcare dashboard"),
            ("childcare_update", "Updating childcare settings"),
            ("classroom_view", "View classroom dashboard"),
        )

    def save(self, *args, **kwargs):
        is_create = self.pk is None

        if not self.slug:
            self.slug = unique_slugify(self, self.name)

        super().save(*args, **kwargs)

        if is_create:
            roles_childcare_init_new(self)

    def get_absolute_url(self):
        return reverse("childcare:childcare-detail", kwargs={"childcare_id": self.pk})


class GroupChildcare(models.Model):
    childcare = models.ForeignKey(Childcare, on_delete=models.CASCADE)
    group = models.ForeignKey("auth.Group", on_delete=models.CASCADE)

    created = models.DateTimeField(auto_now_add=True)
    modified = models.DateTimeField(auto_now=True)

    def __str__(self):
        return str(self.group.name)

    class Meta:
        unique_together = ["childcare", "group"]


class News(models.Model):
    title = models.CharField(max_length=100)
    slug = models.SlugField(max_length=100, unique=True)

    created = models.DateTimeField(auto_now_add=True)
    modified = models.DateTimeField(auto_now=True)

    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    content = models.TextField()

    childcare = models.ForeignKey(Childcare, on_delete=models.CASCADE)
    public = models.BooleanField(default=False)

    def __str__(self):
        return self.title

    class Meta:
        ordering = ["-created"]

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)


class NewsImage(models.Model):
    image = models.ImageField(upload_to="images/news/", blank=True, null=True)
    news = models.ForeignKey(News, on_delete=models.CASCADE)
    # If GalleryThumbnail comes from imagekit generators, confirm it still works in your project.
    # Keeping your line here would require the class to be compatible.
    # thumbnail = GalleryThumbnail(source="image")


class NewsFile(models.Model):
    file = models.FileField(upload_to="files/news/")
    description = models.CharField(max_length=500, blank=True)
    uploader = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    news = models.ForeignKey(News, on_delete=models.CASCADE)


class Task(models.Model):
    childcare = models.ForeignKey(Childcare, on_delete=models.CASCADE)
    content = models.TextField()
    due = models.DateTimeField(blank=True, null=True)
    done = models.BooleanField(default=False)

    created = models.DateTimeField(auto_now_add=True)
    modified = models.DateTimeField(auto_now=True)


class Meal(models.Model):
    content = models.TextField()
    date = models.DateField()
    childcare = models.ForeignKey(Childcare, on_delete=models.CASCADE)

    created = models.DateTimeField(auto_now_add=True)
    modified = models.DateTimeField(auto_now=True)


class Event(models.Model):
    childcare = models.ForeignKey(Childcare, on_delete=models.CASCADE)
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)

    title = models.CharField(max_length=400)
    date = models.DateTimeField()
    description = models.TextField(blank=True)
    location = models.CharField(max_length=100, blank=True)

    created = models.DateTimeField(auto_now_add=True)
    modified = models.DateTimeField(auto_now=True)
