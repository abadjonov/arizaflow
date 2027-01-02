from types import SimpleNamespace

import pytest
from django.contrib.auth.models import AnonymousUser

from apps.applications.permissions import (
    CanManageApplication,
    IsAdmin,
    IsApplicant,
    IsManagerOrAdmin,
    IsStaff,
)
from apps.organization.tests.factories import DepartmentFactory
from apps.users.tests.factories import (
    AdminFactory,
    ManagerFactory,
    OperatorFactory,
    UserFactory,
)


def _req(user):
    return SimpleNamespace(user=user)


@pytest.mark.django_db
def test_role_permission_classes():
    anon = AnonymousUser()
    applicant = UserFactory()
    operator = OperatorFactory()
    manager = ManagerFactory()
    admin = AdminFactory()

    assert IsApplicant().has_permission(_req(applicant), None) is True
    assert IsApplicant().has_permission(_req(operator), None) is False
    assert IsApplicant().has_permission(_req(anon), None) is False

    assert IsStaff().has_permission(_req(applicant), None) is False
    assert IsStaff().has_permission(_req(operator), None) is True
    assert IsStaff().has_permission(_req(manager), None) is True
    assert IsStaff().has_permission(_req(admin), None) is True

    assert IsManagerOrAdmin().has_permission(_req(applicant), None) is False
    assert IsManagerOrAdmin().has_permission(_req(operator), None) is False
    assert IsManagerOrAdmin().has_permission(_req(manager), None) is True
    assert IsManagerOrAdmin().has_permission(_req(admin), None) is True

    assert IsAdmin().has_permission(_req(manager), None) is False
    assert IsAdmin().has_permission(_req(admin), None) is True


@pytest.mark.django_db
def test_can_manage_application_object_level():
    dept_a = DepartmentFactory()
    dept_b = DepartmentFactory()

    applicant = UserFactory()
    op_a1 = OperatorFactory(department=dept_a)
    op_a2 = OperatorFactory(department=dept_a)
    mgr_a = ManagerFactory(department=dept_a)
    mgr_b = ManagerFactory(department=dept_b)
    admin = AdminFactory()

    app_assigned = SimpleNamespace(department_id=dept_a.id, assigned_to_id=op_a1.id)
    app_unassigned = SimpleNamespace(department_id=dept_a.id, assigned_to_id=None)

    perm = CanManageApplication()

    assert perm.has_permission(_req(applicant), None) is False
    assert perm.has_permission(_req(op_a1), None) is True
    assert perm.has_permission(_req(mgr_a), None) is True
    assert perm.has_permission(_req(admin), None) is True

    assert perm.has_object_permission(_req(admin), None, app_assigned) is True
    assert perm.has_object_permission(_req(admin), None, app_unassigned) is True

    assert perm.has_object_permission(_req(mgr_a), None, app_assigned) is True
    assert perm.has_object_permission(_req(mgr_a), None, app_unassigned) is True
    assert perm.has_object_permission(_req(mgr_b), None, app_assigned) is False

    assert perm.has_object_permission(_req(op_a1), None, app_assigned) is True
    assert perm.has_object_permission(_req(op_a2), None, app_assigned) is False
    assert perm.has_object_permission(_req(op_a1), None, app_unassigned) is False
    assert perm.has_object_permission(_req(applicant), None, app_assigned) is False
