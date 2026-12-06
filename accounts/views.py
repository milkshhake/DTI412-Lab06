from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.models import Group
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.http import url_has_allowed_host_and_scheme

from .forms import CustomUserCreationForm, InternshipRequestForm, ProfileUpdateForm
from .models import CustomUser, InternshipRequest


def _safe_redirect(request, fallback):
    """Redirect to 'next' parameter only if it is a safe local URL."""
    next_url = request.POST.get('next') or request.GET.get('next')
    if next_url and url_has_allowed_host_and_scheme(next_url, allowed_hosts={request.get_host()}):
        return redirect(next_url)
    return redirect(fallback)


def home(request):
    """Redirect root requests to the dashboard or login page."""
    if request.user.is_authenticated:
        return redirect('dashboard')
    return redirect('login')


def user_login(request):
    """Authenticate user via Django's session-based AuthenticationForm."""
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f"Welcome back, {user.username}!")
            return _safe_redirect(request, 'dashboard')
        messages.error(request, "Invalid username or password.")
    else:
        form = AuthenticationForm()
    return render(request, 'accounts/login.html', {'form': form})


def user_logout(request):
    """Log out the current user and redirect to the login page."""
    logout(request)
    messages.info(request, "You have been logged out.")
    return redirect('login')


def register(request):
    """Register a new CustomUser account and assign the default Student role."""
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            student_group, _ = Group.objects.get_or_create(name='Student')
            user.groups.add(student_group)
            messages.success(request, "Account created successfully! Please log in.")
            return redirect('login')
        messages.error(request, "Please correct the errors below.")
    else:
        form = CustomUserCreationForm()
    return render(request, 'accounts/register.html', {'form': form})


@login_required
def dashboard(request):
    """Render dynamic role-specific dashboard widgets based on user's group/role."""
    primary_role = request.user.get_primary_role()
    context = {
        'user': request.user,
        'primary_role': primary_role,
        'assigned_role': request.user.get_assigned_role(),
    }

    if primary_role == 'Admin':
        all_requests = InternshipRequest.objects.select_related('student', 'reviewed_by').all()
        users_list = CustomUser.objects.prefetch_related('groups').order_by('username')
        context.update({
            'users_list': users_list,
            'all_requests': all_requests,
            'available_roles': ['Student', 'Lecturer', 'Admin'],
            'total_users': users_list.count(),
            'total_requests': all_requests.count(),
            'pending_count': all_requests.filter(status=InternshipRequest.Status.PENDING).count(),
            'approved_count': all_requests.filter(status=InternshipRequest.Status.APPROVED).count(),
        })
    elif primary_role == 'Lecturer':
        review_queue = InternshipRequest.objects.select_related('student', 'reviewed_by').all()
        context.update({
            'review_queue': review_queue,
            'pending_count': review_queue.filter(status=InternshipRequest.Status.PENDING).count(),
            'approved_count': review_queue.filter(status=InternshipRequest.Status.APPROVED).count(),
            'rejected_count': review_queue.filter(status=InternshipRequest.Status.REJECTED).count(),
        })
    elif primary_role == 'Student':
        my_requests = InternshipRequest.objects.select_related('reviewed_by').filter(student=request.user)
        context.update({
            'my_requests': my_requests,
            'request_form': InternshipRequestForm(),
            'pending_count': my_requests.filter(status=InternshipRequest.Status.PENDING).count(),
            'approved_count': my_requests.filter(status=InternshipRequest.Status.APPROVED).count(),
            'rejected_count': my_requests.filter(status=InternshipRequest.Status.REJECTED).count(),
        })

    return render(request, 'accounts/dashboard.html', context)


@login_required
def profile(request):
    """Display and optionally update the authenticated user's profile."""
    if request.method == 'POST':
        form = ProfileUpdateForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "Your profile has been updated.")
            return redirect('profile')
        messages.error(request, "Please correct the profile errors below.")
    else:
        form = ProfileUpdateForm(instance=request.user)

    return render(request, 'accounts/profile.html', {
        'user': request.user,
        'assigned_role': request.user.get_assigned_role(),
        'form': form,
    })


@login_required
def lecturer_dashboard(request):
    """Protected reviewer dashboard restricted to Lecturer group or superusers."""
    if not (request.user.groups.filter(name='Lecturer').exists() or request.user.is_superuser):
        raise PermissionDenied

    status_filter = request.GET.get('status', '')
    requests_qs = InternshipRequest.objects.select_related('student', 'reviewed_by').all()
    if status_filter in {
        InternshipRequest.Status.PENDING,
        InternshipRequest.Status.APPROVED,
        InternshipRequest.Status.REJECTED,
    }:
        requests_qs = requests_qs.filter(status=status_filter)

    return render(request, 'accounts/lecturer_dashboard.html', {
        'requests_list': requests_qs,
        'status_filter': status_filter,
        'pending_count': InternshipRequest.objects.filter(status=InternshipRequest.Status.PENDING).count(),
        'approved_count': InternshipRequest.objects.filter(status=InternshipRequest.Status.APPROVED).count(),
        'rejected_count': InternshipRequest.objects.filter(status=InternshipRequest.Status.REJECTED).count(),
    })


@login_required
def create_internship_request(request):
    """Allow Students (or superusers) to submit a new internship application request."""
    if not (request.user.groups.filter(name='Student').exists() or request.user.is_superuser):
        raise PermissionDenied

    if request.method == 'POST':
        form = InternshipRequestForm(request.POST)
        if form.is_valid():
            internship_req = form.save(commit=False)
            internship_req.student = request.user
            internship_req.status = InternshipRequest.Status.PENDING
            internship_req.save()
            messages.success(request, "Internship request submitted and pending lecturer review.")
            return redirect('dashboard')
        messages.error(request, "Please fill in all required internship request fields.")
    else:
        form = InternshipRequestForm()

    return render(request, 'accounts/request_form.html', {'form': form})


@login_required
def review_internship_request(request, pk):
    """Allow Lecturers (or superusers) to approve or reject an internship request."""
    if not (request.user.groups.filter(name='Lecturer').exists() or request.user.is_superuser):
        raise PermissionDenied

    internship_req = get_object_or_404(InternshipRequest, pk=pk)
    if request.method == 'POST':
        action = request.POST.get('action')
        remarks = request.POST.get('remarks', '').strip()
        if action == 'approve':
            internship_req.status = InternshipRequest.Status.APPROVED
            internship_req.remarks = remarks
            internship_req.reviewed_by = request.user
            internship_req.save()
            messages.success(
                request,
                f"Approved {internship_req.student.username}'s request for {internship_req.company_name}.",
            )
        elif action == 'reject':
            internship_req.status = InternshipRequest.Status.REJECTED
            internship_req.remarks = remarks
            internship_req.reviewed_by = request.user
            internship_req.save()
            messages.warning(
                request,
                f"Rejected {internship_req.student.username}'s request for {internship_req.company_name}.",
            )
        else:
            messages.error(request, "Invalid review action.")

    return _safe_redirect(request, 'lecturer_dashboard')


@login_required
def admin_assign_role(request, user_id):
    """Allow Admins (or superusers) to assign RBAC role groups from the dashboard."""
    if not (request.user.groups.filter(name='Admin').exists() or request.user.is_superuser):
        raise PermissionDenied

    target_user = get_object_or_404(CustomUser, pk=user_id)
    if request.method == 'POST':
        role_name = request.POST.get('role')
        if role_name in {'Student', 'Lecturer', 'Admin'}:
            role_group, _ = Group.objects.get_or_create(name=role_name)
            # Replace existing RBAC role groups with the newly selected role
            rbac_groups = Group.objects.filter(name__in=['Student', 'Lecturer', 'Admin'])
            target_user.groups.remove(*rbac_groups)
            target_user.groups.add(role_group)
            messages.success(request, f"Assigned role '{role_name}' to {target_user.username}.")
        else:
            messages.error(request, "Invalid role selection.")

    return redirect('dashboard')
