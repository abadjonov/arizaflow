import factory

from apps.organization.tests.factories import DepartmentFactory
from apps.users.models import Role, User

DEFAULT_PASSWORD = "TestPassword123!"


class UserFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = User
        skip_postgeneration_save = True

    email = factory.Sequence(lambda n: f"user{n}@arizaflow.uz")
    first_name = factory.Faker("first_name")
    last_name = factory.Faker("last_name")
    phone_number = factory.Sequence(lambda n: f"+99890{n:07d}")
    role = Role.USER
    is_active = True

    @factory.post_generation
    def password(self, create: bool, extracted: str | None, **kwargs) -> None:
        raw_password = extracted or DEFAULT_PASSWORD
        self.set_password(raw_password)
        if create:
            self.save(update_fields=["password"])


class OperatorFactory(UserFactory):
    email = factory.Sequence(lambda n: f"operator{n}@arizaflow.uz")
    role = Role.OPERATOR
    department = factory.SubFactory(DepartmentFactory)


class ManagerFactory(UserFactory):
    email = factory.Sequence(lambda n: f"manager{n}@arizaflow.uz")
    role = Role.MANAGER
    department = factory.SubFactory(DepartmentFactory)


class AdminFactory(UserFactory):
    email = factory.Sequence(lambda n: f"admin{n}@arizaflow.uz")
    role = Role.ADMIN
    is_staff = True
    is_superuser = True
