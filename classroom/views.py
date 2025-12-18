from django.contrib.auth.decorators import login_required
from django.http import HttpResponseRedirect
from django.shortcuts import get_object_or_404, render
from django.urls import reverse
from django.db import IntegrityError

from guardian.decorators import permission_required_or_403
from guardian.shortcuts import assign_perm

from childcare.models import Childcare
from classroom.forms import ClassroomCreateForm, DiaryCreateForm, AttendanceCreateForm
from classroom.models import Classroom, Diary, Attendance
from website.models import EnrolledChild


@login_required
@permission_required_or_403("childcare_view", (Childcare, "pk", "childcare_id"))
def classroom_create(request, childcare_id):
    childcare = get_object_or_404(Childcare, pk=childcare_id)

    if request.method == "POST":
        form = ClassroomCreateForm(request.POST)
        if form.is_valid():
            classroom_obj = form.save(commit=False)
            classroom_obj.childcare = childcare
            classroom_obj.save()

            # Save M2M (teachers)
            form.instance = classroom_obj
            form.save_m2m()

            # Assign permission to each teacher on the childcare
            for teacher in classroom_obj.teachers.all():
                assign_perm("classroom_view", teacher, childcare)

            return HttpResponseRedirect(reverse("childcare:classrooms-section", kwargs={"childcare_id": childcare_id}))
    else:
        form = ClassroomCreateForm()

    return render(request, "classroom/classroom_create.html", {"form": form, "childcare": childcare})


@login_required
@permission_required_or_403("classroom_view", (Childcare, "pk", "childcare_id"))
def classroom(request, childcare_id, classroom_id):
    childcare = get_object_or_404(Childcare, pk=childcare_id)
    classroom_obj = get_object_or_404(Classroom, pk=classroom_id, childcare_id=childcare_id)
    return render(request, "classroom/classroom_detail.html", {"classroom": classroom_obj, "childcare": childcare})


@login_required
@permission_required_or_403("classroom_view", (Childcare, "pk", "childcare_id"))
def classroom_children_section(request, childcare_id, classroom_id):
    childcare = get_object_or_404(Childcare, pk=childcare_id)
    classroom_obj = get_object_or_404(Classroom, pk=classroom_id, childcare_id=childcare_id)

    enrolledchildren_list = EnrolledChild.objects.filter(
        childcare_id=childcare_id,
        approved=True,
        classroom=classroom_obj,
    )

    return render(
        request,
        "classroom/children_section.html",
        {
            "classroom": classroom_obj,
            "childcare": childcare,
            "enrolledchildren_list": enrolledchildren_list,
        },
    )


@login_required
@permission_required_or_403("classroom_view", (Childcare, "pk", "childcare_id"))
def diary_create(request, childcare_id, classroom_id):
    childcare = get_object_or_404(Childcare, pk=childcare_id)
    classroom_obj = get_object_or_404(Classroom, pk=classroom_id, childcare_id=childcare_id)

    if request.method == "POST":
        form = DiaryCreateForm(request.POST)
        if form.is_valid():
            try:
                diary = form.save(commit=False)
                diary.classroom = classroom_obj
                diary.author = request.user
                diary.save()
                return HttpResponseRedirect(
                    reverse("classroom:diary-section", kwargs={"childcare_id": childcare_id, "classroom_id": classroom_id})
                )
            except IntegrityError:
                return render(
                    request,
                    "classroom/error_diary_already_written.html",
                    {"childcare": childcare, "classroom": classroom_obj},
                )
    else:
        form = DiaryCreateForm()

    return render(
        request,
        "classroom/diary_create.html",
        {"form": form, "childcare": childcare, "classroom": classroom_obj},
    )


@login_required
@permission_required_or_403("classroom_view", (Childcare, "pk", "childcare_id"))
def diary_section(request, childcare_id, classroom_id):
    childcare = get_object_or_404(Childcare, pk=childcare_id)
    classroom_obj = get_object_or_404(Classroom, pk=classroom_id, childcare_id=childcare_id)

    diary_list = Diary.objects.filter(classroom=classroom_obj)
    return render(
        request,
        "classroom/diary_section.html",
        {"classroom": classroom_obj, "childcare": childcare, "diary_list": diary_list},
    )


@login_required
@permission_required_or_403("childcare_view", (Childcare, "pk", "childcare_id"))
def diary_detail(request, childcare_id, classroom_id, diary_id):
    childcare = get_object_or_404(Childcare, pk=childcare_id)
    classroom_obj = get_object_or_404(Classroom, pk=classroom_id, childcare_id=childcare_id)
    diary = get_object_or_404(Diary, pk=diary_id, classroom=classroom_obj)

    return render(
        request,
        "classroom/diary_detail.html",
        {"classroom": classroom_obj, "childcare": childcare, "diary": diary},
    )


@login_required
@permission_required_or_403("classroom_view", (Childcare, "pk", "childcare_id"))
def attendance_check(request, childcare_id, classroom_id):
    childcare = get_object_or_404(Childcare, pk=childcare_id)
    classroom_obj = get_object_or_404(Classroom, pk=classroom_id, childcare_id=childcare_id)

    if request.method == "POST":
        form = AttendanceCreateForm(request.POST, classroom=classroom_obj)
        if form.is_valid():
            try:
                attendance = form.save(commit=False)
                attendance.classroom = classroom_obj
                attendance.author = request.user
                attendance.save()
                form.instance = attendance
                form.save_m2m()
                return HttpResponseRedirect(
                    reverse("classroom:attendance-section", kwargs={"childcare_id": childcare_id, "classroom_id": classroom_id})
                )
            except IntegrityError:
                return render(
                    request,
                    "classroom/error_attendance_check_already_exists.html",
                    {"childcare": childcare, "classroom": classroom_obj},
                )
    else:
        form = AttendanceCreateForm(classroom=classroom_obj)

    return render(
        request,
        "classroom/attendance_create.html",
        {"form": form, "childcare": childcare, "classroom": classroom_obj},
    )


@login_required
@permission_required_or_403("classroom_view", (Childcare, "pk", "childcare_id"))
def attendance_section(request, childcare_id, classroom_id):
    childcare = get_object_or_404(Childcare, pk=childcare_id)
    classroom_obj = get_object_or_404(Classroom, pk=classroom_id, childcare_id=childcare_id)

    attendance_list = Attendance.objects.filter(classroom=classroom_obj)
    return render(
        request,
        "classroom/attendance_section.html",
        {"classroom": classroom_obj, "childcare": childcare, "attendance_list": attendance_list},
    )


@login_required
@permission_required_or_403("childcare_view", (Childcare, "pk", "childcare_id"))
def attendance_detail(request, childcare_id, classroom_id, attendance_id):
    childcare = get_object_or_404(Childcare, pk=childcare_id)
    classroom_obj = get_object_or_404(Classroom, pk=classroom_id, childcare_id=childcare_id)
    attendance = get_object_or_404(Attendance, pk=attendance_id, classroom=classroom_obj)

    return render(
        request,
        "classroom/attendance_detail.html",
        {"classroom": classroom_obj, "childcare": childcare, "attendance": attendance},
    )
