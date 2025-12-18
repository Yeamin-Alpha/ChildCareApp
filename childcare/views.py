from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import Group
from django.http import HttpResponseRedirect
from django.shortcuts import get_object_or_404, render
from django.urls import reverse

from guardian.decorators import permission_required_or_403

from child.models import Child
from classroom.models import Classroom
from website.models import EnrolledChild, Page

from .forms import (
    ChildcareCreateForm,
    NewsCreateForm,
    EnrollmentApplicationForm,
    EmployeesAddForm,
    WebsitePageCreateForm,
    FirstPageForm,
    ChooseThemeForm,
)
from .models import Childcare, News


@login_required
def childcare_create(request):
    if request.method == "POST":
        form = ChildcareCreateForm(request.POST)
        if form.is_valid():
            childcare = form.save(commit=False)
            childcare.manager = request.user
            childcare.save()  # FIXED

            # Add manager to group created by roles_childcare_init_new(childcare)
            try:
                group = Group.objects.get(name=f"{childcare.slug}: Manager")
                request.user.groups.add(group)
            except Group.DoesNotExist:
                # If roles init didn't create it yet, don't hard-crash
                pass

            return HttpResponseRedirect(reverse("home"))
    else:
        form = ChildcareCreateForm()

    return render(request, "childcare/childcare_create.html", {"form": form})


@login_required
@permission_required_or_403("childcare_view", (Childcare, "pk", "childcare_id"))
def childcare(request, childcare_id):
    childcare_obj = get_object_or_404(Childcare, pk=childcare_id)
    childcare_news = News.objects.filter(childcare=childcare_obj)
    classroom_list = Classroom.objects.filter(childcare=childcare_obj)

    return render(
        request,
        "childcare/childcare_detail.html",
        {
            "childcare": childcare_obj,
            "news_list": childcare_news,
            "classroom_list": classroom_list,
        },
    )


@login_required
@permission_required_or_403("childcare_view", (Childcare, "pk", "childcare_id"))
def childcare_news_create(request, childcare_id):
    childcare_obj = get_object_or_404(Childcare, pk=childcare_id)

    if request.method == "POST":
        form = NewsCreateForm(request.POST)
        if form.is_valid():
            news = form.save(commit=False)
            news.author = request.user
            news.childcare = childcare_obj
            news.save()  # FIXED

            return HttpResponseRedirect(reverse("childcare:newsboard-section", kwargs={"childcare_id": childcare_id}))
    else:
        form = NewsCreateForm()

    return render(
        request,
        "childcare/childcare_news_create.html",
        {"form": form, "childcare": childcare_obj},
    )


@login_required
@permission_required_or_403("childcare_view", (Childcare, "pk", "childcare_id"))
def childcare_news_detail(request, childcare_id, news_id):
    childcare_obj = get_object_or_404(Childcare, pk=childcare_id)
    news = get_object_or_404(News, pk=news_id, childcare_id=childcare_id)

    return render(
        request,
        "childcare/childcare_news_detail.html",
        {"childcare": childcare_obj, "news": news},
    )


@login_required
@permission_required_or_403("childcare_view", (Childcare, "pk", "childcare_id"))
def children_enrollment_list(request, childcare_id):
    childcare_obj = get_object_or_404(Childcare, pk=childcare_id)
    enrollment_list = EnrolledChild.objects.filter(childcare_id=childcare_id, approved=False)

    return render(
        request,
        "childcare/childcare_enrollment_list.html",
        {"childcare": childcare_obj, "enrollment_list": enrollment_list},
    )


@login_required
@permission_required_or_403("childcare_view", (Childcare, "pk", "childcare_id"))
def child_enrollment_application(request, childcare_id, child_id):
    childcare_obj = get_object_or_404(Childcare, pk=childcare_id)
    child_obj = get_object_or_404(Child, pk=child_id)

    application = get_object_or_404(
        EnrolledChild,
        child=child_obj,
        childcare_id=childcare_id,
    )

    if request.method == "POST":
        form = EnrollmentApplicationForm(childcare_id, request.POST, instance=application)
        if form.is_valid():
            form.save()
            return HttpResponseRedirect(reverse("childcare:waiting-list", kwargs={"childcare_id": childcare_id}))
    else:
        form = EnrollmentApplicationForm(childcare_id, instance=application)

    return render(
        request,
        "childcare/child_enrollment_application.html",
        {"childcare": childcare_obj, "application": application, "form": form},
    )


@login_required
@permission_required_or_403("childcare_view", (Childcare, "pk", "childcare_id"))
def classrooms_section(request, childcare_id):
    childcare_obj = get_object_or_404(Childcare, pk=childcare_id)
    classroom_list = Classroom.objects.filter(childcare_id=childcare_id)

    return render(
        request,
        "childcare/classes_section.html",
        {"childcare": childcare_obj, "classroom_list": classroom_list},
    )


@login_required
@permission_required_or_403("childcare_view", (Childcare, "pk", "childcare_id"))
def newsboard_section(request, childcare_id):
    childcare_obj = get_object_or_404(Childcare, pk=childcare_id)
    news_list = News.objects.filter(childcare_id=childcare_id)

    return render(
        request,
        "childcare/newsboard_section.html",
        {"childcare": childcare_obj, "news_list": news_list},
    )


@login_required
@permission_required_or_403("childcare_view", (Childcare, "pk", "childcare_id"))
def employees_add(request, childcare_id):
    childcare_obj = get_object_or_404(Childcare, pk=childcare_id)

    if request.method == "POST":
        form = EmployeesAddForm(request.POST, instance=childcare_obj)
        if form.is_valid():
            form.save()
            return HttpResponseRedirect(reverse("childcare:employees-section", kwargs={"childcare_id": childcare_id}))
    else:
        form = EmployeesAddForm(instance=childcare_obj)

    return render(
        request,
        "childcare/employees_add.html",
        {"form": form, "childcare": childcare_obj},
    )


@login_required
@permission_required_or_403("childcare_view", (Childcare, "pk", "childcare_id"))
def employees_section(request, childcare_id):
    childcare_obj = get_object_or_404(Childcare, pk=childcare_id)
    return render(
        request,
        "childcare/employees_section.html",
        {"childcare": childcare_obj},
    )


@login_required
@permission_required_or_403("childcare_view", (Childcare, "pk", "childcare_id"))
def website_section(request, childcare_id):
    childcare_obj = get_object_or_404(Childcare, pk=childcare_id)

    website_news_list = News.objects.filter(childcare_id=childcare_id, public=True)
    pages_list = Page.objects.filter(childcare_id=childcare_id)

    return render(
        request,
        "childcare/website_section.html",
        {
            "childcare": childcare_obj,
            "website_news_list": website_news_list,
            "pages_list": pages_list,
        },
    )


@login_required
@permission_required_or_403("childcare_view", (Childcare, "pk", "childcare_id"))
def website_page_create(request, childcare_id):
    childcare_obj = get_object_or_404(Childcare, pk=childcare_id)

    if request.method == "POST":
        form = WebsitePageCreateForm(request.POST)
        if form.is_valid():
            page = form.save(commit=False)
            page.childcare = childcare_obj
            page.save()  # FIXED
            return HttpResponseRedirect(reverse("childcare:website-section", kwargs={"childcare_id": childcare_id}))
    else:
        form = WebsitePageCreateForm()

    return render(
        request,
        "childcare/website_page_create.html",
        {"form": form, "childcare": childcare_obj},
    )


@login_required
@permission_required_or_403("childcare_view", (Childcare, "pk", "childcare_id"))
def website_first_page_edit(request, childcare_id):
    childcare_obj = get_object_or_404(Childcare, pk=childcare_id)

    if request.method == "POST":
        form = FirstPageForm(request.POST, instance=childcare_obj)
        if form.is_valid():
            form.save()
            return HttpResponseRedirect(reverse("childcare:website-section", kwargs={"childcare_id": childcare_id}))
    else:
        form = FirstPageForm(instance=childcare_obj)

    return render(
        request,
        "childcare/first_page_edit.html",
        {"form": form, "childcare": childcare_obj},
    )


@login_required
@permission_required_or_403("childcare_view", (Childcare, "pk", "childcare_id"))
def website_choose_theme(request, childcare_id):
    childcare_obj = get_object_or_404(Childcare, pk=childcare_id)

    if request.method == "POST":
        form = ChooseThemeForm(request.POST, instance=childcare_obj)
        if form.is_valid():
            obj = form.save(commit=False)
            obj.theme_image = form.cleaned_data["theme"]
            obj.save()  # FIXED
            return HttpResponseRedirect(reverse("childcare:website-section", kwargs={"childcare_id": childcare_id}))
    else:
        form = ChooseThemeForm(instance=childcare_obj)

    return render(
        request,
        "childcare/website_choose_theme.html",
        {"form": form, "childcare": childcare_obj},
    )
