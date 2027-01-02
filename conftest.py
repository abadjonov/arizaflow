import pytest
from rest_framework.test import APIClient

from apps.organization.tests.factories import CategoryFactory, DepartmentFactory
from apps.users.tests.factories import (
    AdminFactory,
    ManagerFactory,
    OperatorFactory,
    UserFactory,
)


@pytest.fixture
def api_client() -> APIClient:
    return APIClient()


@pytest.fixture
def api_as():
    def _make(user) -> APIClient:
        client = APIClient()
        client.force_authenticate(user=user)
        return client

    return _make


@pytest.fixture
def department(db):
    return DepartmentFactory()


@pytest.fixture
def category(db, department):
    return CategoryFactory(department=department)


@pytest.fixture
def user(db):
    return UserFactory()


@pytest.fixture
def operator(db):
    return OperatorFactory()


@pytest.fixture
def manager(db):
    return ManagerFactory()


@pytest.fixture
def admin_user(db):
    return AdminFactory()
