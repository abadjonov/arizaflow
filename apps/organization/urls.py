from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.organization.views import CategoryViewSet, DepartmentViewSet

app_name = "organization"

router = DefaultRouter()
router.register("departments", DepartmentViewSet, basename="department")
router.register("categories", CategoryViewSet, basename="category")

urlpatterns = [
    path("", include(router.urls)),
]
