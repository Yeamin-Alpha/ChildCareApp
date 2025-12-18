import datetime
from django import forms
from django.forms.widgets import SelectDateWidget
from django.contrib.auth import get_user_model
from dal import autocomplete

from child.models import Child
from classroom.models import Classroom, Diary, Attendance
from website.models import EnrolledChild

User = get_user_model()


class ClassroomCreateForm(forms.ModelForm):
    teachers = forms.ModelMultipleChoiceField(
        queryset=User.objects.all(),
        widget=autocomplete.ModelSelect2Multiple(url="classroom:teacher-autocomplete"),
        required=True,
    )

    class Meta:
        model = Classroom
        fields = ("name", "description", "teachers")


class DiaryCreateForm(forms.ModelForm):
    date = forms.DateField(widget=SelectDateWidget, initial=datetime.date.today)

    class Meta:
        model = Diary
        fields = ("date", "content")


class AttendanceCreateForm(forms.ModelForm):
    date = forms.DateField(widget=SelectDateWidget, initial=datetime.date.today)

    def __init__(self, *args, classroom=None, **kwargs):
        super().__init__(*args, **kwargs)

        if classroom is None:
            self.fields["attendance"] = forms.ModelMultipleChoiceField(
                queryset=Child.objects.none(),
                widget=forms.CheckboxSelectMultiple(),
                required=True,
            )
            return

        enrolled = EnrolledChild.objects.filter(classroom=classroom, approved=True)
        children_ids = enrolled.values_list("child_id", flat=True)

        self.fields["attendance"] = forms.ModelMultipleChoiceField(
            queryset=Child.objects.filter(id__in=list(children_ids)),
            widget=forms.CheckboxSelectMultiple(),
            required=True,
        )

    class Meta:
        model = Attendance
        fields = ("date", "attendance")
