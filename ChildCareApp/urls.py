from django.contrib import admin
from django.urls import path, include, re_path
from django.conf import settings
from django.conf.urls.static import static

from ChildCareApp import views

urlpatterns = [
    # Main
    path("", views.main, name="main"),
    path("home/", views.home, name="home"),

    # Admin
    path("admin/", admin.site.urls),

    # Registration (django-registration)
    path("accounts/", include("registration.backends.default.urls")),

    # Childcare
    path("childcare/", include(("childcare.urls", "childcare"), namespace="childcare")),

    # Children
    path("children/", include(("child.urls", "child"), namespace="child")),

    # Website slug catch-all (KEEP LAST)
    re_path(
        r"^(?P<childcare_slug>[\w\-]+)/",
        include(("website.urls", "website"), namespace="website"),
    ),
]

# Dev only: serve media/static
if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
