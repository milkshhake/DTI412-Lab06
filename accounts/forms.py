from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import CustomUser, InternshipRequest


class CustomUserCreationForm(UserCreationForm):
    """Registration form extending UserCreationForm with student_id and faculty."""

    email = forms.EmailField(required=True)
    first_name = forms.CharField(max_length=150, required=False)
    last_name = forms.CharField(max_length=150, required=False)
    student_id = forms.CharField(
        max_length=10,
        required=True,
        help_text='Enter your 10-character student ID (e.g., 6601234567).',
    )
    faculty = forms.CharField(
        max_length=100,
        required=True,
        help_text='Enter your faculty or department (e.g., Information Technology).',
    )

    class Meta(UserCreationForm.Meta):
        model = CustomUser
        fields = (
            'username',
            'email',
            'first_name',
            'last_name',
            'student_id',
            'faculty',
            'password1',
            'password2',
        )


class ProfileUpdateForm(forms.ModelForm):
    """Form allowing authenticated users to update their personal profile details."""

    class Meta:
        model = CustomUser
        fields = ('email', 'first_name', 'last_name', 'student_id', 'faculty')


class InternshipRequestForm(forms.ModelForm):
    """Form for students to submit a new internship application request."""

    class Meta:
        model = InternshipRequest
        fields = ('company_name', 'position')
        widgets = {
            'company_name': forms.TextInput(attrs={'placeholder': 'e.g., Google Thailand'}),
            'position': forms.TextInput(attrs={'placeholder': 'e.g., Software Engineering Intern'}),
        }
