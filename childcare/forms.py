from django import forms
from django.contrib.auth import get_user_model
from dal import autocomplete

from classroom.models import Classroom
from childcare.models import Childcare, News
from website.models import EnrolledChild, Page

User = get_user_model()


class ChildcareCreateForm(forms.ModelForm):
    class Meta:
        model = Childcare
        fields = (
            "name",
            "slug",
            "street_address",
            "city",
            "country",
        )


class NewsCreateForm(forms.ModelForm):
    class Meta:
        model = News
        fields = ("title", "content", "public")


class EnrollmentApplicationForm(forms.ModelForm):
    def __init__(self, childcare_id=None, *args, **kwargs):
        super().__init__(*args, **kwargs)

        if childcare_id is not None:
            self.fields["classroom"].queryset = Classroom.objects.filter(childcare_id=childcare_id)
        else:
            self.fields["classroom"].queryset = Classroom.objects.none()

    class Meta:
        model = EnrolledChild
        fields = ("classroom", "approved")


class EmployeesAddForm(forms.ModelForm):
    employees = forms.ModelMultipleChoiceField(
        queryset=User.objects.all(),
        widget=autocomplete.ModelSelect2Multiple(url="childcare:user-autocomplete"),
        required=False,
    )

    class Meta:
        model = Childcare
        fields = ("employees",)


class FirstPageForm(forms.ModelForm):
    class Meta:
        model = Childcare
        fields = ("description",)


class WebsitePageCreateForm(forms.ModelForm):
    class Meta:
        model = Page
        fields = ("title", "content", "order")


class ChooseThemeForm(forms.ModelForm):
    class Meta:
        model = Childcare
        fields = ("theme",)
