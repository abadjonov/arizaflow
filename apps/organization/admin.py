from django.contrib import admin
from django.db.models import Count

from apps.organization.models import Category, Department


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ("name", "code", "is_active", "categories_count", "staff_count")
    list_filter = ("is_active",)
    search_fields = ("name", "code")
    prepopulated_fields = {"code": ("name",)}

    def get_queryset(self, request):
        return (
            super()
            .get_queryset(request)
            .annotate(
                _categories_count=Count("categories", distinct=True),
                _staff_count=Count("staff", distinct=True),
            )
        )

    @admin.display(description="Kategoriyalar", ordering="_categories_count")
    def categories_count(self, obj: Department) -> int:
        return obj._categories_count

    @admin.display(description="Xodimlar", ordering="_staff_count")
    def staff_count(self, obj: Department) -> int:
        return obj._staff_count


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "department", "default_priority", "is_active")
    list_filter = ("department", "default_priority", "is_active")
    search_fields = ("name", "department__name")
    list_select_related = ("department",)
