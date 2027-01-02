from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.users.views import StaffViewSet, UserListView, UserRoleUpdateView

app_name = "users_management"

router = DefaultRouter()
router.register("staff", StaffViewSet, basename="staff")

urlpatterns = [
    path("", include(router.urls)),
    path("users/", UserListView.as_view(), name="user-list"),
    path("users/<int:pk>/role/", UserRoleUpdateView.as_view(), name="user-role-update"),
]
