from django.contrib.auth.models import AbstractUser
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

    def __str__(self) -> str:
        return f"{self.full_name} ({self.email})"

    @property
    def full_name(self) -> str:
        name = f"{self.first_name} {self.last_name}".strip()
        return name or self.email
