from django import forms
from django.contrib.auth import get_user_model
from dal import autocomplete

from child.models import Child

User = get_user_model()


class ChildCreateForm(forms.ModelForm):
    guardians = forms.ModelMultipleChoiceField(
        queryset=User.objects.all(),
        widget=autocomplete.ModelSelect2Multiple(url="user-autocomplete"),
        required=True,
    )

    class Meta:
        model = Child
        exclude = (
            "information",
            "teacher_notes",
        )
