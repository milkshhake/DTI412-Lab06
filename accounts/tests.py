from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.test import TestCase
from django.urls import reverse

from .models import InternshipRequest

User = get_user_model()


class Lab05CoreAndChallengesTests(TestCase):
    def setUp(self):
        self.student_group, _ = Group.objects.get_or_create(name='Student')
        self.lecturer_group, _ = Group.objects.get_or_create(name='Lecturer')
        self.admin_group, _ = Group.objects.get_or_create(name='Admin')

        self.student = User.objects.create_user(
            username='stud_test',
            email='stud@university.edu',
            password='Password123!',
            student_id='6601112233',
            faculty='Computer Science',
        )
        self.student.groups.add(self.student_group)

        self.lecturer = User.objects.create_user(
            username='lect_test',
            email='lect@university.edu',
            password='Password123!',
            faculty='Computer Science',
        )
        self.lecturer.groups.add(self.lecturer_group)

        self.admin = User.objects.create_superuser(
            username='admin_test',
            email='admin@university.edu',
            password='Password123!',
        )
        self.admin.groups.add(self.admin_group)

    def test_custom_user_model_and_env_settings(self):
        self.assertEqual(settings.AUTH_USER_MODEL, 'accounts.CustomUser')
        self.assertTrue(bool(settings.SECRET_KEY))
        self.assertEqual(str(self.student), 'stud_test (User)')
        self.assertEqual(self.student.student_id, '6601112233')
        self.assertEqual(self.student.faculty, 'Computer Science')

    def test_login_logout_and_protected_dashboard(self):
        # Unauthenticated dashboard redirects to login
        resp = self.client.get(reverse('dashboard'))
        self.assertRedirects(resp, f"{reverse('login')}?next={reverse('dashboard')}")

        # Login succeeds
        login_resp = self.client.post(
            reverse('login'),
            {'username': 'stud_test', 'password': 'Password123!'},
            follow=True,
        )
        self.assertEqual(login_resp.status_code, 200)
        self.assertContains(login_resp, 'Welcome back, stud_test!')

        # Logout redirects to login
        logout_resp = self.client.get(reverse('logout'), follow=True)
        self.assertEqual(logout_resp.status_code, 200)
        self.assertContains(logout_resp, 'You have been logged out.')

    def test_rbac_lecturer_dashboard(self):
        # Student receives 403 Forbidden
        self.client.login(username='stud_test', password='Password123!')
        student_resp = self.client.get(reverse('lecturer_dashboard'))
        self.assertEqual(student_resp.status_code, 403)

        # Lecturer receives 200 OK
        self.client.login(username='lect_test', password='Password123!')
        lecturer_resp = self.client.get(reverse('lecturer_dashboard'))
        self.assertEqual(lecturer_resp.status_code, 200)

        # Superuser receives 200 OK
        self.client.login(username='admin_test', password='Password123!')
        admin_resp = self.client.get(reverse('lecturer_dashboard'))
        self.assertEqual(admin_resp.status_code, 200)

    def test_challenge_a_profile_page(self):
        unauth_resp = self.client.get(reverse('profile'))
        self.assertRedirects(unauth_resp, f"{reverse('login')}?next={reverse('profile')}")

        self.client.login(username='stud_test', password='Password123!')
        auth_resp = self.client.get(reverse('profile'))
        self.assertEqual(auth_resp.status_code, 200)
        self.assertContains(auth_resp, 'stud_test')
        self.assertContains(auth_resp, 'stud@university.edu')
        self.assertContains(auth_resp, '6601112233')
        self.assertContains(auth_resp, 'Computer Science')
        self.assertContains(auth_resp, 'Student')

    def test_challenge_b_registration_and_login(self):
        reg_resp = self.client.post(
            reverse('register'),
            {
                'username': 'new_student',
                'email': 'new@university.edu',
                'first_name': 'Alice',
                'last_name': 'Walker',
                'student_id': '6609998877',
                'faculty': 'Engineering',
                'password1': 'StrongPass999!',
                'password2': 'StrongPass999!',
            },
            follow=True,
        )
        self.assertEqual(reg_resp.status_code, 200)
        new_user = User.objects.get(username='new_student')
        self.assertEqual(new_user.student_id, '6609998877')
        self.assertEqual(new_user.faculty, 'Engineering')
        self.assertTrue(new_user.groups.filter(name='Student').exists())

        login_resp = self.client.post(
            reverse('login'),
            {'username': 'new_student', 'password': 'StrongPass999!'},
            follow=True,
        )
        self.assertEqual(login_resp.status_code, 200)
        self.assertContains(login_resp, 'My Requests')

    def test_challenge_c_dynamic_dashboard_widgets(self):
        self.client.login(username='stud_test', password='Password123!')
        stud_dash = self.client.get(reverse('dashboard'))
        self.assertContains(stud_dash, 'My Requests')
        self.assertNotContains(stud_dash, 'Review Queue')
        self.assertNotContains(stud_dash, 'User Controls')

        self.client.login(username='lect_test', password='Password123!')
        lect_dash = self.client.get(reverse('dashboard'))
        self.assertContains(lect_dash, 'Review Queue')
        self.assertNotContains(lect_dash, 'User Controls')

        self.client.login(username='admin_test', password='Password123!')
        admin_dash = self.client.get(reverse('dashboard'))
        self.assertContains(admin_dash, 'User Controls')

    def test_challenge_d_internship_request_lifecycle(self):
        # Student creates request
        self.client.login(username='stud_test', password='Password123!')
        create_resp = self.client.post(
            reverse('create_internship_request'),
            {'company_name': 'OpenAI Lab', 'position': 'AI Intern'},
            follow=True,
        )
        self.assertEqual(create_resp.status_code, 200)
        req = InternshipRequest.objects.get(student=self.student, company_name='OpenAI Lab')
        self.assertEqual(req.status, InternshipRequest.Status.PENDING)

        # Student cannot approve own request (403)
        forbid_resp = self.client.post(
            reverse('review_internship_request', args=[req.pk]),
            {'action': 'approve'},
        )
        self.assertEqual(forbid_resp.status_code, 403)

        # Lecturer approves request
        self.client.login(username='lect_test', password='Password123!')
        approve_resp = self.client.post(
            reverse('review_internship_request', args=[req.pk]),
            {'action': 'approve', 'remarks': 'Looks great'},
            follow=True,
        )
        self.assertEqual(approve_resp.status_code, 200)
        req.refresh_from_db()
        self.assertEqual(req.status, InternshipRequest.Status.APPROVED)
        self.assertEqual(req.reviewed_by, self.lecturer)
        self.assertEqual(req.remarks, 'Looks great')
