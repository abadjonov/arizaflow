from django.contrib.auth.models import AbstractUser
from django.core.exceptions import ValidationError
from django.core.validators import RegexValidator
from django.db import models

from apps.users.managers import UserManager

phone_number_validator = RegexValidator(
    regex=r"^\+998\d{9}$",
    message="Telefon raqami +998XXXXXXXXX formatida bo'lishi kerak.",
)


class Role(models.TextChoices):
    USER = "user", "Foydalanuvchi"
    OPERATOR = "operator", "Operator"
    MANAGER = "manager", "Rahbar"
    ADMIN = "admin", "Administrator"


class User(AbstractUser):
    username = None
    email = models.EmailField(unique=True)
    first_name = models.CharField(max_length=150)
    last_name = models.CharField(max_length=150)
    phone_number = models.CharField(
        max_length=13,
        blank=True,
        validators=[phone_number_validator],
    )
    role = models.CharField(
        max_length=20,
        choices=Role.choices,
        default=Role.USER,
        db_index=True,
    )
    department = models.ForeignKey(
        "organization.Department",
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="staff",
    )
    telegram_chat_id = models.BigIntegerField(null=True, blank=True, unique=True)
    telegram_link_token = models.CharField(
        max_length=64,
        null=True,
        blank=True,
        unique=True,
    )

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["first_name", "last_name"]

    objects = UserManager()

    class Meta:
        ordering = ["-date_joined"]
        constraints = [
            models.CheckConstraint(
                condition=(
                    (
                        models.Q(role__in=[Role.OPERATOR, Role.MANAGER])
                        & models.Q(department__isnull=False)
                    )
                    | (
                        models.Q(role__in=[Role.USER, Role.ADMIN])
                        & models.Q(department__isnull=True)
                    )
                ),
                name="user_department_matches_role",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.full_name} ({self.email})"

    def clean(self) -> None:
        super().clean()
        if self.role in (Role.OPERATOR, Role.MANAGER) and self.department_id is None:
            raise ValidationError({"department": "Operator va rahbar uchun bo'lim majburiy."})
        if self.role in (Role.USER, Role.ADMIN) and self.department_id is not None:
            raise ValidationError({"department": "User va admin bo'limga biriktirilmaydi."})

    @property
    def full_name(self) -> str:
        name = f"{self.first_name} {self.last_name}".strip()
        return name or self.email
