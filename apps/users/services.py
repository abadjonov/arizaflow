from django.db import transaction

from apps.organization.models import Department
from apps.users.models import Role, User


@transaction.atomic
def register_user(
    *,
    email: str,
    password: str,
    first_name: str,
    last_name: str,
    phone_number: str = "",
) -> User:
    return User.objects.create_user(
        email=email,
        password=password,
        first_name=first_name,
        last_name=last_name,
        phone_number=phone_number,
        role=Role.USER,
    )


@transaction.atomic
def update_profile(
    *,
    user: User,
    first_name: str | None = None,
    last_name: str | None = None,
    phone_number: str | None = None,
) -> User:
    update_fields: list[str] = []
    if first_name is not None:
        user.first_name = first_name
        update_fields.append("first_name")
    if last_name is not None:
        user.last_name = last_name
        update_fields.append("last_name")
    if phone_number is not None:
        user.phone_number = phone_number
        update_fields.append("phone_number")

    if update_fields:
        user.save(update_fields=update_fields)
    return user


@transaction.atomic
def create_staff(
    *,
    email: str,
    password: str,
    first_name: str,
    last_name: str,
    role: str,
    department: Department | None = None,
    phone_number: str = "",
    is_active: bool = True,
) -> User:
    return User.objects.create_user(
        email=email,
        password=password,
        first_name=first_name,
        last_name=last_name,
        phone_number=phone_number,
        role=role,
        department=department,
        is_active=is_active,
        is_staff=(role == Role.ADMIN),
    )


@transaction.atomic
def update_staff(*, staff_user: User, **data) -> User:
    update_fields: list[str] = []

    if "role" in data:
        new_role = data["role"]
        staff_user.role = new_role
        update_fields.append("role")
        if new_role in (Role.USER, Role.ADMIN) and "department" not in data:
            staff_user.department = None
            update_fields.append("department")

    for field in ("first_name", "last_name", "phone_number", "department", "is_active"):
        if field in data:
            setattr(staff_user, field, data[field])
            if field not in update_fields:
                update_fields.append(field)

    if update_fields:
        staff_user.save(update_fields=update_fields)
    return staff_user


@transaction.atomic
def change_user_role(
    *,
    target_user: User,
    role: str,
    department: Department | None = None,
) -> User:
    target_user.role = role
    target_user.department = department if role in (Role.OPERATOR, Role.MANAGER) else None
    target_user.save(update_fields=["role", "department"])
    return target_user
