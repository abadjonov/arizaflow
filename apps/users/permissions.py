from rest_framework.permissions import BasePermission

from apps.users.models import Role


class IsApplicant(BasePermission):
    message = "Bu amal faqat ariza beruvchilar uchun."

    def has_permission(self, request, view) -> bool:
        return bool(
            request.user and request.user.is_authenticated and request.user.role == Role.USER
        )


class IsStaff(BasePermission):
    message = "Bu amal faqat xodimlar uchun."

    def has_permission(self, request, view) -> bool:
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.role in (Role.OPERATOR, Role.MANAGER, Role.ADMIN)
        )


class IsManagerOrAdmin(BasePermission):
    message = "Bu amal faqat rahbar va administratorlar uchun."

    def has_permission(self, request, view) -> bool:
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.role in (Role.MANAGER, Role.ADMIN)
        )


class IsAdmin(BasePermission):
    message = "Bu amal faqat administratorlar uchun."

    def has_permission(self, request, view) -> bool:
        return bool(
            request.user and request.user.is_authenticated and request.user.role == Role.ADMIN
        )
