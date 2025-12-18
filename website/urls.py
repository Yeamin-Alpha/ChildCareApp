from django.urls import path
from website import views

app_name = "website"

urlpatterns = [
    path("", views.website, name="home"),
    path("news/", views.website_news, name="news"),
    path("news/<slug:news_slug>/", views.news_detail, name="news-detail"),
    path("enroll/", views.enroll_child, name="enroll"),
    path("enrollment-sent/", views.enroll_child_confirmation, name="enrollment-sent"),
    path("<slug:page_slug>/", views.page_detail, name="page-detail"),
]
