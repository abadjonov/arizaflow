import pytest

from apps.users.models import Role, User
from apps.users.tests.factories import DEFAULT_PASSWORD, UserFactory

REGISTER_URL = "/api/v1/auth/register/"
LOGIN_URL = "/api/v1/auth/login/"
REFRESH_URL = "/api/v1/auth/token/refresh/"
ME_URL = "/api/v1/auth/me/"


@pytest.mark.django_db
def test_register_creates_user_with_default_user_role(api_client):
    payload = {
        "email": "Aziz@Example.com",
        "password": "StrongPassword123!",
        "first_name": "Aziz",
        "last_name": "Karimov",
        "phone_number": "+998901234567",
    }
    response = api_client.post(REGISTER_URL, payload)

    assert response.status_code == 201
    assert response.data["email"] == "aziz@example.com"
    assert response.data["role"] == Role.USER
    assert response.data["full_name"] == "Aziz Karimov"
    assert response.data["department"] is None
    assert response.data["telegram_linked"] is False
    assert "password" not in response.data

    created = User.objects.get(email="aziz@example.com")
    assert created.check_password("StrongPassword123!") is True
    assert created.role == Role.USER


@pytest.mark.django_db
def test_register_ignores_privileged_role_and_staff_flags(api_client):
    payload = {
        "email": "hacker@example.com",
        "password": "StrongPassword123!",
        "first_name": "Hack",
        "last_name": "Attempt",
        "role": Role.ADMIN,
        "is_staff": True,
        "is_superuser": True,
    }
    response = api_client.post(REGISTER_URL, payload)

    assert response.status_code == 201
    assert response.data["role"] == Role.USER

    created = User.objects.get(email="hacker@example.com")
    assert created.role == Role.USER
    assert created.is_staff is False
    assert created.is_superuser is False


@pytest.mark.django_db
def test_register_rejects_duplicate_email_case_insensitive(api_client):
    UserFactory(email="dup@example.com")

    response = api_client.post(
        REGISTER_URL,
        {
            "email": "DUP@example.com",
            "password": "StrongPassword123!",
            "first_name": "Ali",
            "last_name": "Valiyev",
        },
    )

    assert response.status_code == 400
    assert "email" in response.data


@pytest.mark.django_db
def test_register_rejects_weak_password_and_invalid_phone(api_client):
    response = api_client.post(
        REGISTER_URL,
        {
            "email": "weak@example.com",
            "password": "12345678",
            "first_name": "Ali",
            "last_name": "Valiyev",
            "phone_number": "901234567",
        },
    )

    assert response.status_code == 400
    assert "password" in response.data
    assert "phone_number" in response.data


@pytest.mark.django_db
def test_login_returns_jwt_tokens_and_works_on_me(api_client):
    user = UserFactory(email="aziz@example.com")

    login_response = api_client.post(
        LOGIN_URL,
        {"email": "AZIZ@example.com", "password": DEFAULT_PASSWORD},
    )
    assert login_response.status_code == 200
    assert "access" in login_response.data
    assert "refresh" in login_response.data

    api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {login_response.data['access']}")
    me_response = api_client.get(ME_URL)
    assert me_response.status_code == 200
    assert me_response.data["id"] == user.id
    assert me_response.data["email"] == "aziz@example.com"
    assert me_response.data["role"] == Role.USER


@pytest.mark.django_db
def test_blocked_user_cannot_login(api_client):
    UserFactory(email="blocked@example.com", is_active=False)

    response = api_client.post(
        LOGIN_URL,
        {"email": "blocked@example.com", "password": DEFAULT_PASSWORD},
    )

    assert response.status_code == 401
    assert "access" not in response.data
    assert response.data["code"] == "no_active_account"


@pytest.mark.django_db
def test_token_refresh_returns_new_access_token(api_client):
    UserFactory(email="refresh@example.com")
    login_response = api_client.post(
        LOGIN_URL,
        {"email": "refresh@example.com", "password": DEFAULT_PASSWORD},
    )
    refresh_token = login_response.data["refresh"]

    refresh_response = api_client.post(REFRESH_URL, {"refresh": refresh_token})
    assert refresh_response.status_code == 200
    assert "access" in refresh_response.data

    api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {refresh_response.data['access']}")
    assert api_client.get(ME_URL).status_code == 200


@pytest.mark.django_db
def test_me_requires_authentication(api_client):
    assert api_client.get(ME_URL).status_code == 401
    assert api_client.patch(ME_URL, {"first_name": "Test"}).status_code == 401


@pytest.mark.django_db
def test_me_patch_updates_allowed_fields_only(api_as, user):
    original_email = user.email
    response = api_as(user).patch(
        ME_URL,
        {
            "first_name": "Yangi",
            "last_name": "Ism",
            "phone_number": "+998911112233",
            "role": Role.ADMIN,
            "email": "evil@example.com",
            "is_active": False,
        },
    )

    assert response.status_code == 200
    assert response.data["first_name"] == "Yangi"
    assert response.data["last_name"] == "Ism"
    assert response.data["phone_number"] == "+998911112233"
    assert response.data["role"] == Role.USER
    assert response.data["email"] == original_email

    user.refresh_from_db()
    assert user.role == Role.USER
    assert user.email == original_email
    assert user.is_active is True


@pytest.mark.django_db
def test_me_patch_rejects_invalid_phone(api_as, user):
    response = api_as(user).patch(ME_URL, {"phone_number": "12345"})
    assert response.status_code == 400
    assert "phone_number" in response.data
