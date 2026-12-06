from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.db import models


class CustomUser(AbstractUser):
    """Custom user model with university student ID and faculty fields."""

    student_id = models.CharField(max_length=10, blank=True, null=True)
    faculty = models.CharField(max_length=100, blank=True, null=True)

    def __str__(self):
        return f"{self.username} ({self.get_full_name() or 'User'})"

    def get_assigned_role(self):
        """Return a human-readable summary of the user's assigned group(s) or role."""
        group_names = list(self.groups.values_list('name', flat=True))
        if group_names:
            return ', '.join(group_names)
        if self.is_superuser:
            return 'Admin (Superuser)'
        return 'Unassigned'

    def get_primary_role(self):
        """Return primary RBAC role key ('Admin', 'Lecturer', 'Student', or 'Unassigned')."""
        if self.is_superuser or self.groups.filter(name='Admin').exists():
            return 'Admin'
        if self.groups.filter(name='Lecturer').exists():
            return 'Lecturer'
        if self.groups.filter(name='Student').exists():
            return 'Student'
        return 'Unassigned'


class InternshipRequest(models.Model):
    """Internship application request submitted by a student and reviewed by a lecturer."""

    class Status(models.TextChoices):
        PENDING = 'Pending', 'Pending'
        APPROVED = 'Approved', 'Approved'
        REJECTED = 'Rejected', 'Rejected'

    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='internship_requests',
    )
    company_name = models.CharField(max_length=200)
    position = models.CharField(max_length=150)
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING,
    )
    remarks = models.TextField(blank=True)
    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='reviewed_internship_requests',
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.student.username} - {self.company_name} ({self.position}) [{self.status}]"
