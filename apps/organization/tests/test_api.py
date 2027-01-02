import pytest
from django.db.models import ProtectedError

from apps.applications.choices import Priority
from apps.organization.models import Category, Department
from apps.organization.tests.factories import CategoryFactory, DepartmentFactory
from apps.users.tests.factories import OperatorFactory

DEPARTMENTS_URL = "/api/v1/departments/"
CATEGORIES_URL = "/api/v1/categories/"


@pytest.mark.django_db
def test_departments_list_requires_auth_and_hides_inactive_for_user(
    api_client, api_as, user, admin_user
):
    assert api_client.get(DEPARTMENTS_URL).status_code == 401

    active_dept = DepartmentFactory(name="Dekanat", code="dekanat", is_active=True)
    inactive_dept = DepartmentFactory(name="Arxiv", code="archive", is_active=False)

    user_resp = api_as(user).get(DEPARTMENTS_URL)
    assert user_resp.status_code == 200
    user_ids = {item["id"] for item in user_resp.data["results"]}
    assert active_dept.id in user_ids
    assert inactive_dept.id not in user_ids

    admin_resp = api_as(admin_user).get(DEPARTMENTS_URL)
    assert admin_resp.status_code == 200
    admin_ids = {item["id"] for item in admin_resp.data["results"]}
    assert {active_dept.id, inactive_dept.id}.issubset(admin_ids)


@pytest.mark.django_db
@pytest.mark.parametrize("role_fixture", ["user", "operator", "manager"])
def test_non_admin_cannot_manage_departments(request, api_as, role_fixture):
    actor = request.getfixturevalue(role_fixture)
    dept = DepartmentFactory()

    assert api_as(actor).post(DEPARTMENTS_URL, {"name": "New", "code": "new"}).status_code == 403
    assert api_as(actor).patch(f"{DEPARTMENTS_URL}{dept.id}/", {"name": "Edit"}).status_code == 403
    assert api_as(actor).delete(f"{DEPARTMENTS_URL}{dept.id}/").status_code == 403


@pytest.mark.django_db
def test_admin_department_crud_and_409_when_related_objects_exist(api_as, admin_user):
    create_resp = api_as(admin_user).post(
        DEPARTMENTS_URL,
        {"name": "IT bo'limi", "code": "it", "description": "Texnik yordam"},
    )
    assert create_resp.status_code == 201
    dept_id = create_resp.data["id"]

    patch_resp = api_as(admin_user).patch(
        f"{DEPARTMENTS_URL}{dept_id}/",
        {"description": "Yangilangan tavsif"},
    )
    assert patch_resp.status_code == 200
    assert patch_resp.data["description"] == "Yangilangan tavsif"

    # Bog'langan xodim bo'lsa o'chirib bo'lmaydi -> 409 has_related_objects
    dept_with_staff = DepartmentFactory()
    OperatorFactory(department=dept_with_staff)
    conflict_resp = api_as(admin_user).delete(f"{DEPARTMENTS_URL}{dept_with_staff.id}/")
    assert conflict_resp.status_code == 409
    assert conflict_resp.data["code"] == "has_related_objects"

    # Bog'lanmagan bo'lim o'chiriladi -> 204
    delete_resp = api_as(admin_user).delete(f"{DEPARTMENTS_URL}{dept_id}/")
    assert delete_resp.status_code == 204
    assert not Department.objects.filter(pk=dept_id).exists()


@pytest.mark.django_db
def test_categories_visibility_and_department_filter(api_as, user, operator):
    dept_a = DepartmentFactory(is_active=True)
    dept_b = DepartmentFactory(is_active=True)
    inactive_dept = DepartmentFactory(is_active=False)

    cat_active = CategoryFactory(department=dept_a, is_active=True)
    cat_other = CategoryFactory(department=dept_b, is_active=True)
    cat_inactive = CategoryFactory(department=dept_a, is_active=False)
    cat_inactive_dept = CategoryFactory(department=inactive_dept, is_active=True)

    # User faqat faol kategoriyalarni (faol bo'limdagilarini) ko'radi
    user_resp = api_as(user).get(CATEGORIES_URL)
    assert user_resp.status_code == 200
    user_ids = {item["id"] for item in user_resp.data["results"]}
    assert {cat_active.id, cat_other.id}.issubset(user_ids)
    assert cat_inactive.id not in user_ids
    assert cat_inactive_dept.id not in user_ids
    assert api_as(user).get(f"{CATEGORIES_URL}{cat_inactive.id}/").status_code == 404

    # ?department= filtri
    filtered = api_as(user).get(f"{CATEGORIES_URL}?department={dept_a.id}")
    assert {item["id"] for item in filtered.data["results"]} == {cat_active.id}

    # Xodim nofaol kategoriyalarni ham ko'radi
    staff_resp = api_as(operator).get(CATEGORIES_URL)
    staff_ids = {item["id"] for item in staff_resp.data["results"]}
    assert cat_inactive.id in staff_ids


@pytest.mark.django_db
def test_admin_category_crud_and_protected_delete_409(api_as, admin_user, manager, monkeypatch):
    dept = DepartmentFactory()

    # Manager yarata olmaydi
    assert (
        api_as(manager).post(CATEGORIES_URL, {"department_id": dept.id, "name": "Test"}).status_code
        == 403
    )

    # Admin yaratadi
    create_resp = api_as(admin_user).post(
        CATEGORIES_URL,
        {
            "department_id": dept.id,
            "name": "Texnik yordam",
            "default_priority": Priority.URGENT,
        },
    )
    assert create_resp.status_code == 201
    assert create_resp.data["default_priority"] == Priority.URGENT
    assert create_resp.data["department"]["id"] == dept.id
    cat_id = create_resp.data["id"]

    # Bir bo'limda bir xil nom -> 400
    dup_resp = api_as(admin_user).post(
        CATEGORIES_URL,
        {"department_id": dept.id, "name": "Texnik yordam"},
    )
    assert dup_resp.status_code == 400
    assert "name" in dup_resp.data

    # Tahrirlash -> is_active=False
    patch_resp = api_as(admin_user).patch(f"{CATEGORIES_URL}{cat_id}/", {"is_active": False})
    assert patch_resp.status_code == 200
    assert patch_resp.data["is_active"] is False

    # Bog'liq arizalar bo'lganda ProtectedError -> 409 has_related_objects
    def raise_protected(self, *args, **kwargs):
        raise ProtectedError("Related applications exist", set())

    monkeypatch.setattr(Category, "delete", raise_protected)
    conflict_resp = api_as(admin_user).delete(f"{CATEGORIES_URL}{cat_id}/")
    assert conflict_resp.status_code == 409
    assert conflict_resp.data["code"] == "has_related_objects"
