from rest_framework.permissions import BasePermission

from apps.users.models import Role
from apps.users.permissions import IsAdmin, IsApplicant, IsManagerOrAdmin, IsStaff


class CanManageApplication(BasePermission):
    """
    Object-level ruxsat:
      - admin    -> har doim
      - manager  -> o'z bo'limidagi arizalar
      - operator -> faqat o'ziga biriktirilgan arizalar
      - user     -> hech qachon
    """

    message = "Bu arizani boshqarish uchun ruxsatingiz yo'q."

    def has_permission(self, request, view) -> bool:
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.role in (Role.OPERATOR, Role.MANAGER, Role.ADMIN)
        )

    def has_object_permission(self, request, view, obj) -> bool:
        user = request.user
        if user.role == Role.ADMIN:
            return True
        if user.role == Role.MANAGER:
            return obj.department_id == user.department_id
        if user.role == Role.OPERATOR:
            return obj.assigned_to_id == user.id
        return False


__all__ = [
    "CanManageApplication",
    "IsAdmin",
    "IsApplicant",
    "IsManagerOrAdmin",
    "IsStaff",
]
