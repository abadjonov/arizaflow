import factory

from apps.applications.choices import Priority
from apps.organization.models import Category, Department


class DepartmentFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Department

    name = factory.Sequence(lambda n: f"Bo'lim {n}")
    code = factory.Sequence(lambda n: f"department-{n}")
    description = factory.Faker("sentence")
    is_active = True


class CategoryFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Category

    department = factory.SubFactory(DepartmentFactory)
    name = factory.Sequence(lambda n: f"Kategoriya {n}")
    description = factory.Faker("sentence")
    default_priority = Priority.NORMAL
    is_active = True
