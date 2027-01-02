from django.db.models import Count, QuerySet

from apps.organization.models import Category, Department
from apps.users.models import Role, User


def departments_for(user: User) -> QuerySet[Department]:
    qs = Department.objects.annotate(categories_count=Count("categories", distinct=True)).order_by(
        "name"
    )
    if user.role == Role.USER:
        return qs.filter(is_active=True)
    return qs


def categories_for(user: User) -> QuerySet[Category]:
    qs = Category.objects.select_related("department")
    if user.role == Role.USER:
        return qs.filter(is_active=True, department__is_active=True)
    return qs
