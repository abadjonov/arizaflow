from django.shortcuts import get_object_or_404
from drf_spectacular.utils import OpenApiResponse, extend_schema, extend_schema_view
from rest_framework import generics, mixins, status, viewsets
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.serializers import TokenRefreshSerializer
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from apps.users import selectors, services
from apps.users.permissions import IsAdmin, IsManagerOrAdmin
from apps.users.serializers import (
    LoginSerializer,
    RegisterSerializer,
    StaffCreateSerializer,
    StaffSerializer,
    StaffUpdateSerializer,
    TokenPairResponseSerializer,
    UserProfileSerializer,
    UserProfileUpdateSerializer,
    UserRoleUpdateSerializer,
)


class RegisterView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]

    @extend_schema(
        tags=["Auth"],
        summary="Ro'yxatdan o'tish",
        description="Yangi foydalanuvchi yaratadi. Ochiq ro'yxatdan o'tishda rol har doim `user`.",
        request=RegisterSerializer,
        responses={
            201: UserProfileSerializer,
            400: OpenApiResponse(description="Validatsiya xatosi"),
        },
    )
    def post(self, request: Request) -> Response:
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = services.register_user(**serializer.validated_data)
        return Response(UserProfileSerializer(user).data, status=status.HTTP_201_CREATED)


class LoginView(TokenObtainPairView):
    permission_classes = [AllowAny]
    serializer_class = LoginSerializer

    @extend_schema(
        tags=["Auth"],
        summary="Tizimga kirish (JWT)",
        description="Email va parol orqali `access` va `refresh` token oladi.",
        request=LoginSerializer,
        responses={
            200: TokenPairResponseSerializer,
            401: OpenApiResponse(description="Noto'g'ri login/parol yoki bloklangan hisob"),
        },
    )
    def post(self, request: Request, *args, **kwargs) -> Response:
        return super().post(request, *args, **kwargs)


class RefreshTokenView(TokenRefreshView):
    permission_classes = [AllowAny]

    @extend_schema(
        tags=["Auth"],
        summary="Access tokenni yangilash",
        request=TokenRefreshSerializer,
        responses={
            200: TokenRefreshSerializer,
            401: OpenApiResponse(description="Refresh token yaroqsiz yoki muddati o'tgan"),
        },
    )
    def post(self, request: Request, *args, **kwargs) -> Response:
        return super().post(request, *args, **kwargs)


class MeView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=["Auth"],
        summary="O'z profilini ko'rish",
        responses={
            200: UserProfileSerializer,
            401: OpenApiResponse(description="Token yo'q yoki yaroqsiz"),
        },
    )
    def get(self, request: Request) -> Response:
        return Response(UserProfileSerializer(request.user).data)

    @extend_schema(
        tags=["Auth"],
        summary="O'z profilini tahrirlash",
        description="Faqat ism, familiya va telefon raqamini yangilaydi. Rol/bo'lim o'zgarmaydi.",
        request=UserProfileUpdateSerializer,
        responses={
            200: UserProfileSerializer,
            400: OpenApiResponse(description="Validatsiya xatosi"),
            401: OpenApiResponse(description="Token yo'q yoki yaroqsiz"),
        },
    )
    def patch(self, request: Request) -> Response:
        serializer = UserProfileUpdateSerializer(data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        user = services.update_profile(user=request.user, **serializer.validated_data)
        return Response(UserProfileSerializer(user).data)


@extend_schema_view(
    list=extend_schema(
        tags=["Staff"],
        summary="Xodimlar ro'yxati",
        description="Manager faqat o'z bo'limi xodimlarini, admin barchasini ko'radi.",
    ),
    retrieve=extend_schema(
        tags=["Staff"],
        summary="Xodim tafsilotlari va yuklamasi",
    ),
    create=extend_schema(
        tags=["Staff"],
        summary="Yangi xodim (operator/manager/admin) yaratish",
        request=StaffCreateSerializer,
        responses={201: StaffSerializer, 400: OpenApiResponse(description="Validatsiya xatosi")},
    ),
    partial_update=extend_schema(
        tags=["Staff"],
        summary="Xodim ma'lumotlarini tahrirlash (Admin)",
        request=StaffUpdateSerializer,
        responses={200: StaffSerializer, 400: OpenApiResponse(description="Validatsiya xatosi")},
    ),
)
class StaffViewSet(
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    mixins.CreateModelMixin,
    mixins.UpdateModelMixin,
    viewsets.GenericViewSet,
):
    http_method_names = ["get", "post", "patch", "head", "options"]
    filterset_fields = ("role", "department", "is_active")
    search_fields = ("email", "first_name", "last_name", "phone_number")
    ordering_fields = ("date_joined", "first_name", "email")

    def get_permissions(self):
        if self.action in ("create", "partial_update"):
            return [IsAdmin()]
        return [IsManagerOrAdmin()]

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            return selectors.User.objects.none()
        return selectors.staff_for(self.request.user)

    def get_serializer_class(self):
        if self.action == "create":
            return StaffCreateSerializer
        if self.action == "partial_update":
            return StaffUpdateSerializer
        return StaffSerializer

    def create(self, request: Request, *args, **kwargs) -> Response:
        serializer = StaffCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        staff_user = services.create_staff(**serializer.validated_data)
        staff_user = selectors.staff_for(request.user).get(pk=staff_user.pk)
        return Response(StaffSerializer(staff_user).data, status=status.HTTP_201_CREATED)

    def partial_update(self, request: Request, *args, **kwargs) -> Response:
        instance = self.get_object()
        serializer = StaffUpdateSerializer(instance, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        staff_user = services.update_staff(staff_user=instance, **serializer.validated_data)
        return Response(StaffSerializer(staff_user).data)


@extend_schema(
    tags=["Users"],
    summary="Barcha foydalanuvchilar ro'yxati (Admin)",
)
class UserListView(generics.ListAPIView):
    permission_classes = [IsAdmin]
    serializer_class = UserProfileSerializer
    filterset_fields = ("role", "department", "is_active")
    search_fields = ("email", "first_name", "last_name", "phone_number")
    ordering_fields = ("date_joined", "email")

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            return selectors.User.objects.none()
        return selectors.users_for(self.request.user)


class UserRoleUpdateView(APIView):
    permission_classes = [IsAdmin]

    @extend_schema(
        tags=["Users"],
        summary="Foydalanuvchi rolini o'zgartirish (Admin)",
        description=(
            "Operator/manager uchun `department_id` majburiy; user/admin uchun bo'lim tozalanadi."
        ),
        request=UserRoleUpdateSerializer,
        responses={
            200: UserProfileSerializer,
            400: OpenApiResponse(description="Validatsiya xatosi"),
            403: OpenApiResponse(description="Faqat admin uchun"),
            404: OpenApiResponse(description="Foydalanuvchi topilmadi"),
        },
    )
    def patch(self, request: Request, pk: int) -> Response:
        target_user = get_object_or_404(selectors.users_for(request.user), pk=pk)
        serializer = UserRoleUpdateSerializer(target_user, data=request.data, partial=False)
        serializer.is_valid(raise_exception=True)
        updated = services.change_user_role(
            target_user=target_user,
            role=serializer.validated_data["role"],
            department=serializer.validated_data["department"],
        )
        return Response(UserProfileSerializer(updated).data)
