from django.urls import path
from classroom import views
from classroom.autocomplete import TeacherAutocomplete

app_name = "classroom"

urlpatterns = [
    path("classroom/create/", views.classroom_create, name="classroom-create"),
    path("classroom/<int:classroom_id>/", views.classroom, name="classroom-detail"),
    path("classroom/<int:classroom_id>/children/", views.classroom_children_section, name="classroom-children"),

    # diary
    path("classroom/<int:classroom_id>/diary/", views.diary_section, name="diary-section"),
    path("classroom/<int:classroom_id>/diary/create/", views.diary_create, name="diary-create"),
    path("classroom/<int:classroom_id>/diary/<int:diary_id>/", views.diary_detail, name="diary-detail"),

    # attendance
    path("classroom/<int:classroom_id>/attendance/", views.attendance_section, name="attendance-section"),
    path("classroom/<int:classroom_id>/attendance/check/", views.attendance_check, name="attendance-check"),
    path("classroom/<int:classroom_id>/attendance/<int:attendance_id>/", views.attendance_detail, name="attendance-detail"),

    # DAL autocomplete
    path("autocomplete/teachers/", TeacherAutocomplete.as_view(), name="teacher-autocomplete"),
]
