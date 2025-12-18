from django.urls import path, include
from childcare import views
from childcare.autocomplete import UserAutocomplete

app_name = "childcare"

urlpatterns = [
    # childcare
    path("create/", views.childcare_create, name="childcare-create"),
    path("<int:childcare_id>/", views.childcare, name="childcare-detail"),

    # employees
    path("<int:childcare_id>/employees/", views.employees_section, name="employees-section"),
    path("<int:childcare_id>/employees/add/", views.employees_add, name="employees-add"),

    # newsboard
    path("<int:childcare_id>/newsboard/", views.newsboard_section, name="newsboard-section"),
    path("<int:childcare_id>/news/create/", views.childcare_news_create, name="news-create"),
    path("<int:childcare_id>/news/<int:news_id>/", views.childcare_news_detail, name="news-detail"),

    # classroom
    path("<int:childcare_id>/classrooms/", views.classrooms_section, name="classrooms-section"),
    path("<int:childcare_id>/", include(("classroom.urls", "classroom"), namespace="classroom")),

    # enrollment
    path("<int:childcare_id>/waiting-list/", views.children_enrollment_list, name="waiting-list"),
    path("<int:childcare_id>/waiting-list/<int:child_id>/", views.child_enrollment_application, name="waiting-list-application"),

    # website
    path("<int:childcare_id>/website/", views.website_section, name="website-section"),
    path("<int:childcare_id>/website/page/create/", views.website_page_create, name="website-page-create"),
    path("<int:childcare_id>/website/first-page/edit/", views.website_first_page_edit, name="website-first-page-edit"),
    path("<int:childcare_id>/website/choose-theme/", views.website_choose_theme, name="website-choose-theme"),

    # DAL autocomplete
    path("autocomplete/users/", UserAutocomplete.as_view(), name="user-autocomplete"),
]
