from django.contrib.auth.decorators import login_required
from django.db import IntegrityError
from django.http import HttpResponse, HttpResponseRedirect
from django.shortcuts import get_object_or_404, render

from childcare.models import Childcare, News
from website.forms import EnrollChildForm
from website.models import Page


def _theme_path(childcare):
    return f"themes/{childcare.theme}.html"


def website(request, childcare_slug):
    childcare = get_object_or_404(Childcare, slug=childcare_slug)
    pages_list = Page.objects.filter(childcare=childcare)
    return render(
        request,
        "website/website_home.html",
        {
            "childcare": childcare,
            "pages_list": pages_list,
            "theme_path": _theme_path(childcare),
        },
    )


def website_news(request, childcare_slug):
    childcare = get_object_or_404(Childcare, slug=childcare_slug)
    website_news_list = News.objects.filter(childcare=childcare, public=True)
    pages_list = Page.objects.filter(childcare=childcare)
    return render(
        request,
        "website/website_news.html",
        {
            "childcare": childcare,
            "news_list": website_news_list,
            "pages_list": pages_list,
            "theme_path": _theme_path(childcare),
        },
    )


def news_detail(request, childcare_slug, news_slug):
    childcare = get_object_or_404(Childcare, slug=childcare_slug)
    news = get_object_or_404(News, childcare=childcare, slug=news_slug)
    pages_list = Page.objects.filter(childcare=childcare)
    return render(
        request,
        "website/news_detail.html",
        {
            "childcare": childcare,
            "news": news,
            "pages_list": pages_list,
            "theme_path": _theme_path(childcare),
        },
    )


@login_required
def enroll_child(request, childcare_slug):
    childcare = get_object_or_404(Childcare, slug=childcare_slug)
    pages_list = Page.objects.filter(childcare=childcare)

    if request.method == "POST":
        form = EnrollChildForm(request.user, request.POST)
        if form.is_valid():
            try:
                enrollment = form.save(commit=False)
                enrollment.childcare = childcare
                enrollment.save()
                return HttpResponseRedirect(f"/{childcare_slug}/enrollment-sent/")
            except IntegrityError:
                return HttpResponse("The enrollment application for your child has already been sent.")
    else:
        form = EnrollChildForm(request.user)

    return render(
        request,
        "website/enroll_child.html",
        {
            "form": form,
            "childcare": childcare,
            "pages_list": pages_list,
            "theme_path": _theme_path(childcare),
        },
    )


def enroll_child_confirmation(request, childcare_slug):
    childcare = get_object_or_404(Childcare, slug=childcare_slug)
    pages_list = Page.objects.filter(childcare=childcare)
    return render(
        request,
        "website/enroll_child_confirmation.html",
        {
            "childcare": childcare,
            "pages_list": pages_list,
            "theme_path": _theme_path(childcare),
        },
    )


def page_detail(request, childcare_slug, page_slug):
    childcare = get_object_or_404(Childcare, slug=childcare_slug)
    page = get_object_or_404(Page, childcare=childcare, slug=page_slug)
    pages_list = Page.objects.filter(childcare=childcare)

    return render(
        request,
        "website/page_detail.html",
        {
            "childcare": childcare,
            "page": page,
            "pages_list": pages_list,
            "theme_path": _theme_path(childcare),
        },
    )
