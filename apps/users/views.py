from drf_spectacular.utils import OpenApiResponse, extend_schema
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.serializers import TokenRefreshSerializer
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from apps.users import services
from apps.users.serializers import (
    LoginSerializer,
    RegisterSerializer,
    TokenPairResponseSerializer,
    UserProfileSerializer,
    UserProfileUpdateSerializer,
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
