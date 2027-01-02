from django.contrib.auth.password_validation import validate_password
from drf_spectacular.utils import extend_schema_field
from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

from apps.organization.models import Department
from apps.users.models import Role, User, phone_number_validator


class DepartmentBriefSerializer(serializers.Serializer):
    id = serializers.IntegerField(read_only=True)
    name = serializers.CharField(read_only=True)
    code = serializers.CharField(read_only=True)


class UserProfileSerializer(serializers.ModelSerializer):
    full_name = serializers.CharField(read_only=True)
    department = serializers.SerializerMethodField()
    telegram_linked = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = (
            "id",
            "email",
            "first_name",
            "last_name",
            "full_name",
            "phone_number",
            "role",
            "department",
            "is_active",
            "telegram_linked",
            "date_joined",
        )
        read_only_fields = fields

    @extend_schema_field(DepartmentBriefSerializer(allow_null=True))
    def get_department(self, obj: User) -> dict | None:
        department = getattr(obj, "department", None)
        if department is None:
            return None
        return {
            "id": department.id,
            "name": department.name,
            "code": department.code,
        }

    @extend_schema_field(serializers.BooleanField())
    def get_telegram_linked(self, obj: User) -> bool:
        return obj.telegram_chat_id is not None


class StaffSerializer(UserProfileSerializer):
    active_applications_count = serializers.SerializerMethodField()

    class Meta(UserProfileSerializer.Meta):
        fields = (*UserProfileSerializer.Meta.fields, "active_applications_count")
        read_only_fields = fields

    @extend_schema_field(serializers.IntegerField())
    def get_active_applications_count(self, obj: User) -> int:
        return int(getattr(obj, "_active_applications_count", 0))


class RegisterSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True, min_length=8)
    first_name = serializers.CharField(max_length=150)
    last_name = serializers.CharField(max_length=150)
    phone_number = serializers.CharField(
        max_length=13,
        required=False,
        allow_blank=True,
        default="",
        validators=[phone_number_validator],
    )

    def validate_email(self, value: str) -> str:
        normalized = value.strip().lower()
        if User.objects.filter(email__iexact=normalized).exists():
            raise serializers.ValidationError("Bu email allaqachon ro'yxatdan o'tgan.")
        return normalized

    def validate_first_name(self, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise serializers.ValidationError("Ism bo'sh bo'lishi mumkin emas.")
        return cleaned

    def validate_last_name(self, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise serializers.ValidationError("Familiya bo'sh bo'lishi mumkin emas.")
        return cleaned

    def validate_password(self, value: str) -> str:
        validate_password(value)
        return value


class UserProfileUpdateSerializer(serializers.Serializer):
    first_name = serializers.CharField(max_length=150, required=False)
    last_name = serializers.CharField(max_length=150, required=False)
    phone_number = serializers.CharField(
        max_length=13,
        required=False,
        allow_blank=True,
        validators=[phone_number_validator],
    )

    def validate_first_name(self, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise serializers.ValidationError("Ism bo'sh bo'lishi mumkin emas.")
        return cleaned

    def validate_last_name(self, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise serializers.ValidationError("Familiya bo'sh bo'lishi mumkin emas.")
        return cleaned


class LoginSerializer(TokenObtainPairSerializer):
    default_error_messages = {
        "no_active_account": "Email yoki parol noto'g'ri yoki hisob bloklangan.",
    }

    def validate(self, attrs: dict) -> dict:
        email = attrs.get(self.username_field)
        if isinstance(email, str):
            attrs[self.username_field] = email.strip().lower()
        return super().validate(attrs)


class TokenPairResponseSerializer(serializers.Serializer):
    access = serializers.CharField(read_only=True)
    refresh = serializers.CharField(read_only=True)


def _validate_role_department(role: str, department: Department | None) -> None:
    if role in (Role.OPERATOR, Role.MANAGER) and department is None:
        raise serializers.ValidationError(
            {"department_id": "Operator va rahbar uchun bo'lim majburiy."}
        )
    if role in (Role.USER, Role.ADMIN) and department is not None:
        raise serializers.ValidationError(
            {"department_id": "User va admin bo'limga biriktirilmaydi."}
        )


class StaffCreateSerializer(serializers.Serializer):
    STAFF_ROLES = (
        (Role.OPERATOR, Role.OPERATOR.label),
        (Role.MANAGER, Role.MANAGER.label),
        (Role.ADMIN, Role.ADMIN.label),
    )

    email = serializers.EmailField()
    password = serializers.CharField(write_only=True, min_length=8)
    first_name = serializers.CharField(max_length=150)
    last_name = serializers.CharField(max_length=150)
    phone_number = serializers.CharField(
        max_length=13,
        required=False,
        allow_blank=True,
        default="",
        validators=[phone_number_validator],
    )
    role = serializers.ChoiceField(choices=STAFF_ROLES)
    department_id = serializers.PrimaryKeyRelatedField(
        queryset=Department.objects.all(),
        source="department",
        required=False,
        allow_null=True,
        default=None,
    )
    is_active = serializers.BooleanField(required=False, default=True)

    def validate_email(self, value: str) -> str:
        normalized = value.strip().lower()
        if User.objects.filter(email__iexact=normalized).exists():
            raise serializers.ValidationError("Bu email allaqachon ro'yxatdan o'tgan.")
        return normalized

    def validate_password(self, value: str) -> str:
        validate_password(value)
        return value

    def validate(self, attrs: dict) -> dict:
        _validate_role_department(attrs["role"], attrs.get("department"))
        return attrs


class StaffUpdateSerializer(serializers.Serializer):
    first_name = serializers.CharField(max_length=150, required=False)
    last_name = serializers.CharField(max_length=150, required=False)
    phone_number = serializers.CharField(
        max_length=13,
        required=False,
        allow_blank=True,
        validators=[phone_number_validator],
    )
    role = serializers.ChoiceField(choices=Role.choices, required=False)
    department_id = serializers.PrimaryKeyRelatedField(
        queryset=Department.objects.all(),
        source="department",
        required=False,
        allow_null=True,
    )
    is_active = serializers.BooleanField(required=False)

    def validate(self, attrs: dict) -> dict:
        instance: User | None = self.instance
        new_role = attrs.get("role", instance.role if instance else Role.USER)

        if "department" in attrs:
            new_department = attrs["department"]
        elif new_role in (Role.USER, Role.ADMIN):
            new_department = None
        else:
            new_department = instance.department if instance else None

        _validate_role_department(new_role, new_department)
        return attrs


class UserRoleUpdateSerializer(serializers.Serializer):
    role = serializers.ChoiceField(choices=Role.choices)
    department_id = serializers.PrimaryKeyRelatedField(
        queryset=Department.objects.all(),
        source="department",
        required=False,
        allow_null=True,
    )

    def validate(self, attrs: dict) -> dict:
        instance: User | None = self.instance
        new_role = attrs["role"]

        if "department" in attrs:
            new_department = attrs["department"]
        elif new_role in (Role.USER, Role.ADMIN):
            new_department = None
        else:
            new_department = instance.department if instance else None

        _validate_role_department(new_role, new_department)
        attrs["department"] = new_department
        return attrs
