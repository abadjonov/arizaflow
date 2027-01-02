from drf_spectacular.utils import OpenApiResponse, extend_schema, extend_schema_view
from rest_framework import status, viewsets
from rest_framework.permissions import IsAuthenticated
from rest_framework.request import Request
from rest_framework.response import Response

from apps.organization import selectors, services
from apps.organization.serializers import (
    CategorySerializer,
    CategoryWriteSerializer,
    DepartmentSerializer,
    DepartmentWriteSerializer,
)
from apps.users.permissions import IsAdmin


@extend_schema_view(
    list=extend_schema(tags=["Departments"], summary="Bo'limlar ro'yxati"),
    retrieve=extend_schema(tags=["Departments"], summary="Bo'lim tafsilotlari"),
    create=extend_schema(
        tags=["Departments"],
        summary="Yangi bo'lim yaratish (Admin)",
        request=DepartmentWriteSerializer,
        responses={
            201: DepartmentSerializer,
            400: OpenApiResponse(description="Validatsiya xatosi"),
        },
    ),
    partial_update=extend_schema(
        tags=["Departments"],
        summary="Bo'limni tahrirlash (Admin)",
        request=DepartmentWriteSerializer,
        responses={
            200: DepartmentSerializer,
            400: OpenApiResponse(description="Validatsiya xatosi"),
        },
    ),
    destroy=extend_schema(
        tags=["Departments"],
        summary="Bo'limni o'chirish (Admin)",
        responses={
            204: OpenApiResponse(description="O'chirildi"),
            409: OpenApiResponse(description="Bog'langan obyektlar mavjud (has_related_objects)"),
        },
    ),
)
class DepartmentViewSet(viewsets.ModelViewSet):
    http_method_names = ["get", "post", "patch", "delete", "head", "options"]
    filterset_fields = ("is_active",)
    search_fields = ("name", "code", "description")
    ordering_fields = ("name", "created_at")

    def get_permissions(self):
        if self.action in ("create", "partial_update", "destroy"):
            return [IsAdmin()]
        return [IsAuthenticated()]

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            return selectors.Department.objects.none()
        return selectors.departments_for(self.request.user)

    def get_serializer_class(self):
        if self.action in ("create", "partial_update"):
            return DepartmentWriteSerializer
        return DepartmentSerializer

    def create(self, request: Request, *args, **kwargs) -> Response:
        serializer = DepartmentWriteSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        department = services.create_department(**serializer.validated_data)
        department = selectors.departments_for(request.user).get(pk=department.pk)
        return Response(DepartmentSerializer(department).data, status=status.HTTP_201_CREATED)

    def partial_update(self, request: Request, *args, **kwargs) -> Response:
        instance = self.get_object()
        serializer = DepartmentWriteSerializer(instance, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        department = services.update_department(department=instance, **serializer.validated_data)
        department = selectors.departments_for(request.user).get(pk=department.pk)
        return Response(DepartmentSerializer(department).data)

    def destroy(self, request: Request, *args, **kwargs) -> Response:
        instance = self.get_object()
        services.delete_department(department=instance)
        return Response(status=status.HTTP_204_NO_CONTENT)


@extend_schema_view(
    list=extend_schema(tags=["Categories"], summary="Kategoriyalar ro'yxati"),
    retrieve=extend_schema(tags=["Categories"], summary="Kategoriya tafsilotlari"),
    create=extend_schema(
        tags=["Categories"],
        summary="Yangi kategoriya yaratish (Admin)",
        request=CategoryWriteSerializer,
        responses={201: CategorySerializer, 400: OpenApiResponse(description="Validatsiya xatosi")},
    ),
    partial_update=extend_schema(
        tags=["Categories"],
        summary="Kategoriyani tahrirlash (Admin)",
        request=CategoryWriteSerializer,
        responses={200: CategorySerializer, 400: OpenApiResponse(description="Validatsiya xatosi")},
    ),
    destroy=extend_schema(
        tags=["Categories"],
        summary="Kategoriyani o'chirish (Admin)",
        responses={
            204: OpenApiResponse(description="O'chirildi"),
            409: OpenApiResponse(description="Bog'langan arizalar mavjud (has_related_objects)"),
        },
    ),
)
class CategoryViewSet(viewsets.ModelViewSet):
    http_method_names = ["get", "post", "patch", "delete", "head", "options"]
    filterset_fields = ("department", "default_priority", "is_active")
    search_fields = ("name", "description", "department__name")
    ordering_fields = ("name", "default_priority", "created_at")

    def get_permissions(self):
        if self.action in ("create", "partial_update", "destroy"):
            return [IsAdmin()]
        return [IsAuthenticated()]

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            return selectors.Category.objects.none()
        return selectors.categories_for(self.request.user)

    def get_serializer_class(self):
        if self.action in ("create", "partial_update"):
            return CategoryWriteSerializer
        return CategorySerializer

    def create(self, request: Request, *args, **kwargs) -> Response:
        serializer = CategoryWriteSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        category = services.create_category(**serializer.validated_data)
        category = selectors.categories_for(request.user).get(pk=category.pk)
        return Response(CategorySerializer(category).data, status=status.HTTP_201_CREATED)

    def partial_update(self, request: Request, *args, **kwargs) -> Response:
        instance = self.get_object()
        serializer = CategoryWriteSerializer(instance, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        category = services.update_category(category=instance, **serializer.validated_data)
        category = selectors.categories_for(request.user).get(pk=category.pk)
        return Response(CategorySerializer(category).data)

    def destroy(self, request: Request, *args, **kwargs) -> Response:
        instance = self.get_object()
        services.delete_category(category=instance)
        return Response(status=status.HTTP_204_NO_CONTENT)
