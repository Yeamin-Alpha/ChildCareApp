from django.conf import settings
from django.db import models
from django.template.defaultfilters import slugify

from child.models import Child
from childcare.models import Childcare
from classroom.models import Classroom


class Page(models.Model):
    title = models.CharField(max_length=100)
    slug = models.SlugField(max_length=100, unique=True)

    created = models.DateTimeField(auto_now_add=True)
    modified = models.DateTimeField(auto_now=True)

    content = models.TextField()
    childcare = models.ForeignKey(Childcare, on_delete=models.CASCADE, related_name="pages")
    order = models.SmallIntegerField(default=1)

    def __str__(self):
        return self.title

    class Meta:
        ordering = ["order"]

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)


class PageFile(models.Model):
    file = models.FileField(upload_to="files/page/")
    description = models.CharField(max_length=500, blank=True)

    uploader = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    page = models.ForeignKey(Page, on_delete=models.CASCADE, related_name="files")

    created = models.DateTimeField(auto_now_add=True)


class EnrolledChild(models.Model):
    child = models.ForeignKey(Child, on_delete=models.CASCADE, related_name="enrollments")
    childcare = models.ForeignKey(Childcare, on_delete=models.CASCADE, related_name="enrollments")

    classroom = models.ForeignKey(
        Classroom,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="enrollments",
    )

    approved = models.BooleanField(default=False)
    created = models.DateTimeField(auto_now_add=True)
    modified = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ["child", "childcare"]

    def __str__(self):
        return str(self.child)
