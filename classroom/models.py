from django.conf import settings
from django.db import models
from django.urls import reverse

from child.models import Child
from childcare.models import Childcare


class Classroom(models.Model):
    name = models.CharField(max_length=100)
    description = models.CharField(max_length=255)

    childcare = models.ForeignKey(Childcare, on_delete=models.CASCADE, related_name="classrooms")
    teachers = models.ManyToManyField(settings.AUTH_USER_MODEL, related_name="classrooms")

    created = models.DateTimeField(auto_now_add=True)
    modified = models.DateTimeField(auto_now=True)
    disabled = models.BooleanField(default=False)

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse(
            "classroom:classroom-detail",
            kwargs={"childcare_id": self.childcare_id, "classroom_id": self.pk},
        )


class Attendance(models.Model):
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    date = models.DateField(blank=True)

    created = models.DateTimeField(auto_now_add=True)
    modified = models.DateTimeField(auto_now=True)

    classroom = models.ForeignKey(Classroom, on_delete=models.CASCADE, related_name="attendances")
    attendance = models.ManyToManyField(Child, related_name="attendances")

    class Meta:
        unique_together = ["classroom", "date"]


class Diary(models.Model):
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    date = models.DateField(blank=True)

    created = models.DateTimeField(auto_now_add=True)
    modified = models.DateTimeField(auto_now=True)

    classroom = models.ForeignKey(Classroom, on_delete=models.CASCADE, related_name="diaries")
    content = models.TextField()

    class Meta:
        unique_together = ["classroom", "date"]


class DiaryImage(models.Model):
    image = models.ImageField(upload_to="images/childcare/", blank=True, null=True)
    diary = models.ForeignKey(Diary, on_delete=models.CASCADE, related_name="images")
    # thumbnail = GalleryThumbnail(source="image")


class Plan(models.Model):
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    classrooms = models.ManyToManyField(Classroom, related_name="plans")

    start_date = models.DateField()
    end_date = models.DateField()
    content = models.TextField()

    file = models.FileField(upload_to="files/plan/", blank=True, null=True)

    created = models.DateTimeField(auto_now_add=True)
    modified = models.DateTimeField(auto_now=True)
