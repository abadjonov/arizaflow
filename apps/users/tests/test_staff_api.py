import pytest

from apps.organization.tests.factories import DepartmentFactory
from apps.users.models import Role, User
from apps.users.tests.factories import (
    DEFAULT_PASSWORD,
    ManagerFactory,
    OperatorFactory,
    UserFactory,
)

STAFF_URL = "/api/v1/staff/"
USERS_URL = "/api/v1/users/"


@pytest.mark.django_db
def test_staff_list_permissions_and_department_scope(api_as, user, operator, admin_user):
    assert api_as(user).get(STAFF_URL).status_code == 403
    assert api_as(operator).get(STAFF_URL).status_code == 403

    dept_a = DepartmentFactory(name="Dekanat", code="dekanat-s")
    dept_b = DepartmentFactory(name="IT", code="it-s")
    mgr_a = ManagerFactory(department=dept_a)
    op_a = OperatorFactory(department=dept_a)
    op_b = OperatorFactory(department=dept_b)

    # Manager faqat o'z bo'limi xodimlarini ko'radi; boshqa bo'lim xodimi -> 404
    mgr_resp = api_as(mgr_a).get(STAFF_URL)
    assert mgr_resp.status_code == 200
    mgr_ids = {item["id"] for item in mgr_resp.data["results"]}
    assert {mgr_a.id, op_a.id} == mgr_ids
    assert op_b.id not in mgr_ids

    detail_own = api_as(mgr_a).get(f"{STAFF_URL}{op_a.id}/")
    assert detail_own.status_code == 200
    assert detail_own.data["active_applications_count"] == 0

    assert api_as(mgr_a).get(f"{STAFF_URL}{op_b.id}/").status_code == 404

    # Admin barchasini ko'radi va filtrlaydi
    admin_resp = api_as(admin_user).get(f"{STAFF_URL}?role=operator&department={dept_b.id}")
    assert admin_resp.status_code == 200
    assert {item["id"] for item in admin_resp.data["results"]} == {op_b.id}


@pytest.mark.django_db
def test_admin_can_create_and_update_staff_while_manager_cannot(
    api_client, api_as, admin_user, manager
):
    dept = DepartmentFactory()

    # Manager xodim yarata olmaydi
    assert (
        api_as(manager)
        .post(
            STAFF_URL,
            {
                "email": "nope@arizaflow.uz",
                "password": DEFAULT_PASSWORD,
                "first_name": "No",
                "last_name": "Perm",
                "role": Role.OPERATOR,
                "department_id": dept.id,
            },
        )
        .status_code
        == 403
    )

    # Operator yaratishda department_id majburiy (BR-9)
    missing_dept = api_as(admin_user).post(
        STAFF_URL,
        {
            "email": "nodept@arizaflow.uz",
            "password": DEFAULT_PASSWORD,
            "first_name": "No",
            "last_name": "Dept",
            "role": Role.OPERATOR,
        },
    )
    assert missing_dept.status_code == 400
    assert "department_id" in missing_dept.data

    # Admin muvaffaqiyatli operator yaratadi
    create_resp = api_as(admin_user).post(
        STAFF_URL,
        {
            "email": "op.new@arizaflow.uz",
            "password": DEFAULT_PASSWORD,
            "first_name": "Dilnoza",
            "last_name": "Rahimova",
            "phone_number": "+998901112233",
            "role": Role.OPERATOR,
            "department_id": dept.id,
        },
    )
    assert create_resp.status_code == 201
    staff_id = create_resp.data["id"]
    assert create_resp.data["role"] == Role.OPERATOR
    assert create_resp.data["department"]["id"] == dept.id

    # Admin xodimni bloklaydi -> endi login qila olmaydi (BR-20)
    patch_resp = api_as(admin_user).patch(f"{STAFF_URL}{staff_id}/", {"is_active": False})
    assert patch_resp.status_code == 200
    assert patch_resp.data["is_active"] is False

    login_resp = api_client.post(
        "/api/v1/auth/login/",
        {"email": "op.new@arizaflow.uz", "password": DEFAULT_PASSWORD},
    )
    assert login_resp.status_code == 401


@pytest.mark.django_db
def test_only_admin_can_list_users_and_change_roles(api_as, user, operator, manager, admin_user):
    assert api_as(user).get(USERS_URL).status_code == 403
    assert api_as(operator).get(USERS_URL).status_code == 403
    assert api_as(manager).get(USERS_URL).status_code == 403

    target = UserFactory()
    dept = DepartmentFactory()

    # Manager rol bera olmaydi -> 403
    assert (
        api_as(manager)
        .patch(f"{USERS_URL}{target.id}/role/", {"role": Role.OPERATOR, "department_id": dept.id})
        .status_code
        == 403
    )

    # Admin department_id siz operator qila olmaydi -> 400
    bad_promote = api_as(admin_user).patch(
        f"{USERS_URL}{target.id}/role/",
        {"role": Role.OPERATOR},
    )
    assert bad_promote.status_code == 400
    assert "department_id" in bad_promote.data

    # Admin userni operatorga ko'taradi -> 200
    promote_resp = api_as(admin_user).patch(
        f"{USERS_URL}{target.id}/role/",
        {"role": Role.OPERATOR, "department_id": dept.id},
    )
    assert promote_resp.status_code == 200
    assert promote_resp.data["role"] == Role.OPERATOR
    assert promote_resp.data["department"]["id"] == dept.id

    # Admin operatorni userga tushirganda department avtomatik tozalanadi
    demote_resp = api_as(admin_user).patch(
        f"{USERS_URL}{target.id}/role/",
        {"role": Role.USER},
    )
    assert demote_resp.status_code == 200
    assert demote_resp.data["role"] == Role.USER
    assert demote_resp.data["department"] is None

    target.refresh_from_db()
    assert target.role == Role.USER
    assert target.department is None

    # Admin /users/ ro'yxatini ko'radi
    users_resp = api_as(admin_user).get(USERS_URL)
    assert users_resp.status_code == 200
    assert users_resp.data["count"] >= User.objects.count()
