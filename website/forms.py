from django import forms
from child.models import Child
from website.models import EnrolledChild


class EnrollChildForm(forms.ModelForm):
    def __init__(self, user=None, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._user = user

        if self._user is not None:
            self.fields["child"].queryset = Child.objects.filter(guardians__id=self._user.pk)
        else:
            self.fields["child"].queryset = Child.objects.none()

    class Meta:
        model = EnrolledChild
        fields = ("child",)
