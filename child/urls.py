from django.urls import path
from child import views
from child.autocomplete import UserAutocomplete

app_name = "child"

urlpatterns = [
    path("create/", views.child_create, name="child-create"),
    path("<int:pk>/", views.child, name="child-detail"),

    # Autocomplete endpoint
    path("autocomplete/users/", UserAutocomplete.as_view(), name="user-autocomplete"),
]
