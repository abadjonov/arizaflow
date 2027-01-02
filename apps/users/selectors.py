from django.db.models import QuerySet

from apps.users.models import Role, User


def staff_for(user: User) -> QuerySet[User]:
    qs = User.objects.select_related("department").filter(
        role__in=[Role.OPERATOR, Role.MANAGER, Role.ADMIN]
    )
    if user.role == Role.ADMIN:
        return qs
    if user.role == Role.MANAGER:
        return qs.filter(role__in=[Role.OPERATOR, Role.MANAGER], department_id=user.department_id)
    return qs.none()


def users_for(user: User) -> QuerySet[User]:
    if user.role == Role.ADMIN:
        return User.objects.select_related("department")
    return User.objects.none()
