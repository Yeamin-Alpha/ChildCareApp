from django.conf import settings
from django.db import models
from django.urls import reverse

from utils.roles import roles_child_init_new

GENDER_CHOICES = (
    ("M", "male"),
    ("F", "female"),
    ("S", "startup"),
)


class Child(models.Model):
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)

    image = models.ImageField(upload_to="images/child/", blank=True, null=True)

    date_of_birth = models.DateField()
    gender = models.CharField(max_length=1, choices=GENDER_CHOICES)

    information = models.TextField(blank=True)
    teacher_notes = models.TextField(blank=True)

    guardians = models.ManyToManyField(settings.AUTH_USER_MODEL, related_name="children")

    created = models.DateTimeField(auto_now_add=True)
    modified = models.DateTimeField(auto_now=True)
    disabled = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.first_name} {self.last_name}"

    class Meta:
        permissions = (
            ("child_view", "View child profile"),
            ("child_update_guardian", "Update child - all permissions"),
            ("child_update_teacher", "Update child - limited permissions"),
        )

    def save(self, *args, **kwargs):
        is_create = self.pk is None
        super().save(*args, **kwargs)
        if is_create:
            roles_child_init_new(self)

    def get_image(self):
        # In Django, accessing image field won't raise IOError typically;
        # return it if set
        return self.image if self.image else None

    def get_absolute_url(self):
        return reverse("child:child-detail", kwargs={"pk": self.pk})


class ChildFile(models.Model):
    file = models.FileField(upload_to="files/child/")
    description = models.CharField(max_length=500, blank=True)

    uploader = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="uploaded_child_files"
    )
    child = models.ForeignKey(Child, on_delete=models.CASCADE, related_name="files")

    created = models.DateTimeField(auto_now_add=True)


class TeacherNote(models.Model):
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="teacher_notes"
    )
    child = models.ForeignKey(Child, on_delete=models.CASCADE, related_name="teacher_note_items")


    content = models.TextField()
    created = models.DateTimeField(auto_now_add=True)


class GroupChild(models.Model):
    child = models.ForeignKey(Child, on_delete=models.CASCADE)
    group = models.ForeignKey("auth.Group", on_delete=models.CASCADE)

    created = models.DateTimeField(auto_now_add=True)
    modified = models.DateTimeField(auto_now=True)

    def __str__(self):
        return str(self.group.name)

    class Meta:
        unique_together = ["child", "group"]
