import pytest
from django.db import OperationalError, connection
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.test import APIClient

from apps.core.exceptions import BusinessError, custom_exception_handler


@pytest.mark.django_db
def test_health_check_returns_200_and_db_ok():
    client = APIClient()
    response = client.get("/health/")

    assert response.status_code == 200
    assert response.json() == {"db": "ok"}


@pytest.mark.django_db
def test_health_check_returns_503_when_db_unavailable(monkeypatch):
    def broken_cursor():
        raise OperationalError("DB ulanish xatosi")

    monkeypatch.setattr(connection, "cursor", broken_cursor)

    client = APIClient()
    response = client.get("/health/")

    assert response.status_code == 503
    assert response.json() == {"db": "error"}


def test_business_error_handler_returns_unified_format():
    exc = BusinessError(
        code="already_assigned",
        detail="Ariza allaqachon boshqa xodimga biriktirilgan.",
        status_code=409,
    )
    response = custom_exception_handler(exc, {})

    assert response is not None
    assert response.status_code == 409
    assert response.data == {
        "detail": "Ariza allaqachon boshqa xodimga biriktirilgan.",
        "code": "already_assigned",
    }


def test_business_error_uses_400_by_default():
    exc = BusinessError(code="not_assigned", detail="Avval mas'ul xodimga biriktiring.")
    response = custom_exception_handler(exc, {})

    assert response is not None
    assert response.status_code == 400
    assert response.data["code"] == "not_assigned"


def test_validation_error_preserves_drf_field_structure():
    exc = ValidationError({"reason": ["Rad etish sababi majburiy."]})
    response = custom_exception_handler(exc, {})

    assert response is not None
    assert response.status_code == 400
    assert "reason" in response.data
    assert "code" not in response.data


def test_standard_api_exception_gets_code_field():
    response = custom_exception_handler(PermissionDenied(), {})

    assert response is not None
    assert response.status_code == 403
    assert "detail" in response.data
    assert response.data["code"] == "permission_denied"
