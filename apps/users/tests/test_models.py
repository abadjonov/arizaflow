import pytest
from django.core.exceptions import ValidationError
from django.db import IntegrityError

from apps.users.models import Role, User


@pytest.mark.django_db
def test_create_user_defaults_to_user_role_and_normalizes_email():
    user = User.objects.create_user(
        email="  Aziz@Example.COM ",
        password="StrongPassword123!",
        first_name="Aziz",
        last_name="Karimov",
    )

    assert user.email == "aziz@example.com"
    assert user.role == Role.USER
    assert user.is_staff is False
    assert user.is_superuser is False
    assert user.check_password("StrongPassword123!") is True
    assert user.full_name == "Aziz Karimov"


@pytest.mark.django_db
def test_create_superuser_sets_admin_role_and_flags():
    admin = User.objects.create_superuser(
        email="admin@arizaflow.uz",
        password="StrongPassword123!",
        first_name="Admin",
        last_name="User",
    )

    assert admin.role == Role.ADMIN
    assert admin.is_staff is True
    assert admin.is_superuser is True


@pytest.mark.django_db
def test_create_user_requires_email():
    with pytest.raises(ValueError):
        User.objects.create_user(email="", password="StrongPassword123!")


@pytest.mark.django_db
def test_user_email_is_unique():
    User.objects.create_user(
        email="same@example.com",
        password="StrongPassword123!",
        first_name="A",
        last_name="B",
    )

    with pytest.raises(IntegrityError):
        User.objects.create_user(
            email="same@example.com",
            password="StrongPassword123!",
            first_name="C",
            last_name="D",
        )


@pytest.mark.django_db
def test_user_phone_number_validator():
    valid_user = User(
        email="phone@example.com",
        first_name="Ali",
        last_name="Valiyev",
        phone_number="+998901234567",
    )
    valid_user.set_password("StrongPassword123!")
    valid_user.full_clean()

    invalid_user = User(
        email="badphone@example.com",
        first_name="Ali",
        last_name="Valiyev",
        phone_number="901234567",
    )
    invalid_user.set_password("StrongPassword123!")
    with pytest.raises(ValidationError) as exc_info:
        invalid_user.full_clean()

    assert "phone_number" in exc_info.value.message_dict


def test_user_full_name_falls_back_to_email():
    user = User(email="noname@example.com", first_name="", last_name="")
    assert user.full_name == "noname@example.com"
