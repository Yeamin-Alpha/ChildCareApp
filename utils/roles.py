from django.contrib.auth.models import Group
from guardian.shortcuts import assign_perm


def roles_childcare_init_new(childcare_obj):
    from childcare.models import GroupChildcare  # local import avoids circular issues

    childcare_employees, _ = Group.objects.get_or_create(name=f"{childcare_obj.slug}: Employee")
    childcare_manager, _ = Group.objects.get_or_create(name=f"{childcare_obj.slug}: Manager")
    childcare_teacher, _ = Group.objects.get_or_create(name=f"{childcare_obj.slug}: Teacher")

    assign_perm("childcare_view", childcare_manager, childcare_obj)
    assign_perm("childcare_update", childcare_manager, childcare_obj)
    assign_perm("classroom_view", childcare_manager, childcare_obj)

    assign_perm("childcare_view", childcare_employees, childcare_obj)
    assign_perm("classroom_view", childcare_employees, childcare_obj)

    assign_perm("classroom_view", childcare_teacher, childcare_obj)

    GroupChildcare.objects.get_or_create(group=childcare_employees, childcare=childcare_obj)
    GroupChildcare.objects.get_or_create(group=childcare_manager, childcare=childcare_obj)
    GroupChildcare.objects.get_or_create(group=childcare_teacher, childcare=childcare_obj)
    return True


def roles_child_init_new(child_obj):
    from child.models import GroupChild  # local import avoids circular issues

    guardians, _ = Group.objects.get_or_create(name=f"Child {child_obj.pk}: Guardian")
    teachers, _ = Group.objects.get_or_create(name=f"Child {child_obj.pk}: Teacher")
    others, _ = Group.objects.get_or_create(name=f"Child {child_obj.pk}: Other")

    assign_perm("child_view", guardians, child_obj)
    assign_perm("child_update_guardian", guardians, child_obj)

    assign_perm("child_view", teachers, child_obj)
    assign_perm("child_update_teacher", teachers, child_obj)

    assign_perm("child_view", others, child_obj)

    GroupChild.objects.get_or_create(group=guardians, child=child_obj)
    GroupChild.objects.get_or_create(group=teachers, child=child_obj)
    GroupChild.objects.get_or_create(group=others, child=child_obj)
    return True
