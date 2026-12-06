from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import CustomUser, InternshipRequest


@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    """Admin configuration for CustomUser displaying academic and RBAC details."""

    list_display = (
        'username',
        'email',
        'first_name',
        'last_name',
        'student_id',
        'faculty',
        'get_groups_display',
        'is_staff',
    )
    list_filter = ('is_staff', 'is_superuser', 'is_active', 'groups', 'faculty')
    search_fields = ('username', 'email', 'first_name', 'last_name', 'student_id', 'faculty')

    fieldsets = UserAdmin.fieldsets + (
        ('Academic Information', {'fields': ('student_id', 'faculty')}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Academic Information', {'fields': ('email', 'first_name', 'last_name', 'student_id', 'faculty')}),
    )

    @admin.display(description='Roles / Groups')
    def get_groups_display(self, obj):
        return obj.get_assigned_role()


@admin.register(InternshipRequest)
class InternshipRequestAdmin(admin.ModelAdmin):
    """Admin configuration for managing all student internship requests."""

    list_display = (
        'id',
        'student',
        'company_name',
        'position',
        'status',
        'reviewed_by',
        'created_at',
    )
    list_filter = ('status', 'created_at')
    search_fields = (
        'student__username',
        'student__student_id',
        'company_name',
        'position',
    )
    autocomplete_fields = ('student', 'reviewed_by')
