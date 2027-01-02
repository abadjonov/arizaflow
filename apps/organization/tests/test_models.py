import pytest
from django.contrib import admin
from django.db import IntegrityError, transaction
from django.db.models import ProtectedError

from apps.applications.choices import Priority
from apps.organization.models import Category, Department
from apps.organization.tests.factories import CategoryFactory, DepartmentFactory
from apps.users.models import User
from apps.users.tests.factories import OperatorFactory


@pytest.mark.django_db
def test_department_creation_and_uniqueness():
    dept = DepartmentFactory(name="Buxgalteriya", code="accounting")
    assert str(dept) == "Buxgalteriya"
    assert dept.is_active is True

    with pytest.raises(IntegrityError), transaction.atomic():
        Department.objects.create(name="Buxgalteriya", code="other")

    with pytest.raises(IntegrityError), transaction.atomic():
        Department.objects.create(name="Boshqa", code="accounting")


@pytest.mark.django_db
def test_category_unique_per_department_only():
    dept_a = DepartmentFactory(name="Dekanat", code="dekanat")
    dept_b = DepartmentFactory(name="IT", code="it")

    cat_a = CategoryFactory(department=dept_a, name="Umumiy murojaat")
    cat_b = CategoryFactory(department=dept_b, name="Umumiy murojaat")

    assert cat_a.default_priority == Priority.NORMAL
    assert str(cat_a) == "Dekanat — Umumiy murojaat"
    assert cat_b.department == dept_b

    with pytest.raises(IntegrityError):
        Category.objects.create(department=dept_a, name="Umumiy murojaat")


@pytest.mark.django_db
def test_department_delete_protected_when_categories_exist():
    category = CategoryFactory()
    with pytest.raises(ProtectedError):
        category.department.delete()


@pytest.mark.django_db
def test_department_delete_protected_when_staff_exist():
    operator = OperatorFactory()
    with pytest.raises(ProtectedError):
        operator.department.delete()


def test_models_registered_in_django_admin():
    assert Department in admin.site._registry
    assert Category in admin.site._registry
    assert User in admin.site._registry
