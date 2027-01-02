from rest_framework import serializers

from apps.applications.choices import Priority
from apps.organization.models import Category, Department


class DepartmentSerializer(serializers.ModelSerializer):
    categories_count = serializers.IntegerField(read_only=True, default=0)

    class Meta:
        model = Department
        fields = (
            "id",
            "name",
            "code",
            "description",
            "is_active",
            "categories_count",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "categories_count", "created_at", "updated_at")


class DepartmentWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Department
        fields = ("name", "code", "description", "is_active")

    def validate_name(self, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise serializers.ValidationError("Bo'lim nomi bo'sh bo'lishi mumkin emas.")
        qs = Department.objects.filter(name__iexact=cleaned)
        if self.instance is not None:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise serializers.ValidationError("Bunday nomli bo'lim allaqachon mavjud.")
        return cleaned


class DepartmentNestedSerializer(serializers.ModelSerializer):
    class Meta:
        model = Department
        fields = ("id", "name", "code")
        read_only_fields = fields


class CategorySerializer(serializers.ModelSerializer):
    department = DepartmentNestedSerializer(read_only=True)

    class Meta:
        model = Category
        fields = (
            "id",
            "department",
            "name",
            "description",
            "default_priority",
            "is_active",
            "created_at",
            "updated_at",
        )
        read_only_fields = fields


class CategoryWriteSerializer(serializers.Serializer):
    department_id = serializers.PrimaryKeyRelatedField(
        queryset=Department.objects.all(),
        source="department",
    )
    name = serializers.CharField(max_length=150)
    description = serializers.CharField(required=False, allow_blank=True, default="")
    default_priority = serializers.ChoiceField(
        choices=Priority.choices,
        required=False,
        default=Priority.NORMAL,
    )
    is_active = serializers.BooleanField(required=False, default=True)

    def validate_name(self, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise serializers.ValidationError("Kategoriya nomi bo'sh bo'lishi mumkin emas.")
        return cleaned

    def validate(self, attrs: dict) -> dict:
        department = attrs.get("department") or getattr(self.instance, "department", None)
        name = attrs.get("name") or getattr(self.instance, "name", None)
        if department is not None and name is not None:
            qs = Category.objects.filter(department=department, name__iexact=name)
            if self.instance is not None:
                qs = qs.exclude(pk=self.instance.pk)
            if qs.exists():
                raise serializers.ValidationError(
                    {"name": "Bu bo'limda bunday nomli kategoriya allaqachon mavjud."}
                )
        return attrs
