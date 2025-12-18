from dal import autocomplete
from django.contrib.auth import get_user_model

User = get_user_model()


class TeacherAutocomplete(autocomplete.Select2QuerySetView):
    def get_queryset(self):
        qs = User.objects.all().order_by("username")

        if self.q:
            qs = qs.filter(username__icontains=self.q) | qs.filter(email__icontains=self.q)

        return qs
