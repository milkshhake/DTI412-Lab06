from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.management.base import BaseCommand

from accounts.models import InternshipRequest

User = get_user_model()


class Command(BaseCommand):
    help = 'Initialize RBAC groups (Student, Lecturer, Admin) and demo accounts.'

    def handle(self, *args, **options):
        student_group, _ = Group.objects.get_or_create(name='Student')
        lecturer_group, _ = Group.objects.get_or_create(name='Lecturer')
        admin_group, _ = Group.objects.get_or_create(name='Admin')

        self.stdout.write(self.style.SUCCESS('Verified groups: Student, Lecturer, Admin'))

        admin_user, created = User.objects.get_or_create(
            username='admin',
            defaults={
                'email': 'admin@university.edu',
                'first_name': 'System',
                'last_name': 'Admin',
                'faculty': 'Administration',
                'is_staff': True,
                'is_superuser': True,
            },
        )
        if created:
            admin_user.set_password('AdminPass123!')
            admin_user.save()
        admin_user.groups.add(admin_group)

        lecturer_user, created = User.objects.get_or_create(
            username='lecturer1',
            defaults={
                'email': 'lecturer1@university.edu',
                'first_name': 'Dr. Somchai',
                'last_name': 'Advisor',
                'faculty': 'Information Technology',
            },
        )
        if created:
            lecturer_user.set_password('LecturerPass123!')
            lecturer_user.save()
        lecturer_user.groups.add(lecturer_group)

        student_user, created = User.objects.get_or_create(
            username='student1',
            defaults={
                'email': 'student1@university.edu',
                'first_name': 'Nattapong',
                'last_name': 'Student',
                'student_id': '6601000101',
                'faculty': 'Information Technology',
            },
        )
        if created:
            student_user.set_password('StudentPass123!')
            student_user.save()
        student_user.groups.add(student_group)

        if not InternshipRequest.objects.filter(student=student_user).exists():
            InternshipRequest.objects.create(
                student=student_user,
                company_name='TechCorp Thailand',
                position='Backend Developer Intern',
                status=InternshipRequest.Status.PENDING,
            )

        self.stdout.write(
            self.style.SUCCESS(
                'Demo users ready -> admin (AdminPass123!), lecturer1 (LecturerPass123!), student1 (StudentPass123!)'
            )
        )
