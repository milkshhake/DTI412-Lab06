from django.contrib.auth import get_user_model
from rest_framework import serializers

from .models import InternshipRequest

User = get_user_model()


class StudentSummarySerializer(serializers.ModelSerializer):
    """Nested read-only representation of a student user (Challenge A)."""

    role = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ['username', 'email', 'role']

    def get_role(self, obj):
        return obj.get_primary_role()


class InternshipRequestSerializer(serializers.ModelSerializer):
    """Serializer for InternshipRequest with nested student output and date validation."""

    student = StudentSummarySerializer(read_only=True)
    student_username = serializers.ReadOnlyField(source='student.username')

    class Meta:
        model = InternshipRequest
        fields = [
            'id',
            'student',
            'student_username',
            'company_name',
            'position',
            'start_date',
            'end_date',
            'status',
            'created_at',
        ]
        read_only_fields = ['id', 'student', 'status', 'created_at']

    def validate(self, attrs):
        """Ensure start_date is strictly earlier than end_date (Challenge C)."""
        start_date = attrs.get('start_date')
        end_date = attrs.get('end_date')

        if self.instance is not None:
            if start_date is None:
                start_date = self.instance.start_date
            if end_date is None:
                end_date = self.instance.end_date

        if start_date and end_date and start_date >= end_date:
            raise serializers.ValidationError({
                'end_date': 'End date must be strictly later than start date.'
            })

        return attrs
