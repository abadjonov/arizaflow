from django.db import transaction
from django.db.models import ProtectedError

from apps.core.exceptions import BusinessError
from apps.organization.models import Category, Department


@transaction.atomic
def create_department(
    *,
    name: str,
    code: str,
    description: str = "",
    is_active: bool = True,
) -> Department:
    return Department.objects.create(
        name=name,
        code=code,
        description=description,
        is_active=is_active,
    )


@transaction.atomic
def update_department(*, department: Department, **data) -> Department:
    update_fields: list[str] = []
    for field in ("name", "code", "description", "is_active"):
        if field in data:
            setattr(department, field, data[field])
            update_fields.append(field)
    if update_fields:
        update_fields.append("updated_at")
        department.save(update_fields=update_fields)
    return department


@transaction.atomic
def delete_department(*, department: Department) -> None:
    try:
        department.delete()
    except ProtectedError as exc:
        raise BusinessError(
            code="has_related_objects",
            detail=(
                "Bog'langan xodimlar, kategoriyalar yoki arizalar bor — "
                "o'chirish o'rniga nofaol qiling."
            ),
            status_code=409,
        ) from exc


@transaction.atomic
def create_category(
    *,
    department: Department,
    name: str,
    description: str = "",
    default_priority: str = "normal",
    is_active: bool = True,
) -> Category:
    return Category.objects.create(
        department=department,
        name=name,
        description=description,
        default_priority=default_priority,
        is_active=is_active,
    )


@transaction.atomic
def update_category(*, category: Category, **data) -> Category:
    update_fields: list[str] = []
    for field in ("department", "name", "description", "default_priority", "is_active"):
        if field in data:
            setattr(category, field, data[field])
            update_fields.append(field)
    if update_fields:
        update_fields.append("updated_at")
        category.save(update_fields=update_fields)
    return category


@transaction.atomic
def delete_category(*, category: Category) -> None:
    try:
        category.delete()
    except ProtectedError as exc:
        raise BusinessError(
            code="has_related_objects",
            detail="Bog'langan arizalar bor — o'chirish o'rniga nofaol qiling.",
            status_code=409,
        ) from exc
