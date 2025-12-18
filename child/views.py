from django.contrib.auth.decorators import login_required
from django.http import HttpResponseRedirect
from django.shortcuts import get_object_or_404, render
from django.urls import reverse

from guardian.decorators import permission_required_or_403
from guardian.shortcuts import assign_perm

from child.forms import ChildCreateForm
from child.models import Child


@login_required
def child_create(request):
    if request.method == "POST":
        form = ChildCreateForm(request.POST, request.FILES)
        if form.is_valid():
            guardians = form.cleaned_data["guardians"]
            obj = form.save()

            for user in guardians:
                assign_perm("child_view", user, obj)
                assign_perm("child_update_guardian", user, obj)

            return HttpResponseRedirect(reverse("child:child-detail", kwargs={"pk": obj.pk}))
    else:
        form = ChildCreateForm()

    return render(request, "child/child_create.html", {"form": form})


@login_required
@permission_required_or_403("child_view", (Child, "pk", "pk"))
def child(request, pk):
    obj = get_object_or_404(Child, pk=pk)
    return render(request, "child/child_detail.html", {"child": obj})
