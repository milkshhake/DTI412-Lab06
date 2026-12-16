from datetime import date

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient, APIRequestFactory, APITestCase, force_authenticate

from .models import InternshipRequest
from .views_apiview import InternshipRequestListAPIView

User = get_user_model()


class Lab06InternshipAPITests(APITestCase):
    def setUp(self):
        self.student_group, _ = Group.objects.get_or_create(name='Student')
        self.student = User.objects.create_user(
            username='api_student',
            email='api_student@university.edu',
            password='StudentPass123!',
            student_id='6601000202',
            faculty='Computer Science',
        )
        self.student.groups.add(self.student_group)

        self.list_url = reverse('internship-list-create')
        self.api_client = APIClient()

    def test_get_empty_list_returns_200_and_empty_array(self):
        resp = self.api_client.get(self.list_url)
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertEqual(resp.json(), [])

    def test_unauthenticated_post_rejected_cleanly(self):
        payload = {
            'company_name': 'Acme Tech',
            'position': 'Backend Intern',
            'start_date': '2027-01-10',
            'end_date': '2027-04-10',
        }
        resp = self.api_client.post(self.list_url, payload, format='json')
        self.assertIn(resp.status_code, (status.HTTP_401_UNAUTHORIZED, status.HTTP_403_FORBIDDEN))

    def test_full_crud_lifecycle_and_challenge_a_nested_student(self):
        self.api_client.force_authenticate(user=self.student)

        # POST /api/v1/internships/ -> 201 Created
        create_payload = {
            'company_name': 'TechCorp Thailand',
            'position': 'Backend Developer Intern',
            'start_date': '2027-01-15',
            'end_date': '2027-05-15',
            'status': 'APPROVED',  # read-only, should be ignored and remain PENDING
        }
        create_resp = self.api_client.post(self.list_url, create_payload, format='json')
        self.assertEqual(create_resp.status_code, status.HTTP_201_CREATED)

        data = create_resp.json()
        self.assertEqual(data['status'], 'PENDING')
        self.assertEqual(data['company_name'], 'TechCorp Thailand')
        self.assertEqual(data['position'], 'Backend Developer Intern')
        # Challenge A: nested student fields (username, email, role)
        self.assertEqual(
            data['student'],
            {
                'username': 'api_student',
                'email': 'api_student@university.edu',
                'role': 'Student',
            },
        )
        self.assertEqual(data['student_username'], 'api_student')

        item_id = data['id']
        detail_url = reverse('internship-detail', args=[item_id])

        # GET /api/v1/internships/<id>/ -> 200 OK
        get_resp = self.api_client.get(detail_url)
        self.assertEqual(get_resp.status_code, status.HTTP_200_OK)
        self.assertEqual(get_resp.json()['id'], item_id)

        # PUT /api/v1/internships/<id>/ -> 200 OK
        put_payload = {
            'company_name': 'TechCorp Global',
            'position': 'Senior Backend Intern',
            'start_date': '2027-01-20',
            'end_date': '2027-06-20',
        }
        put_resp = self.api_client.put(detail_url, put_payload, format='json')
        self.assertEqual(put_resp.status_code, status.HTTP_200_OK)
        self.assertEqual(put_resp.json()['company_name'], 'TechCorp Global')
        self.assertEqual(put_resp.json()['position'], 'Senior Backend Intern')

        # PATCH /api/v1/internships/<id>/ -> 200 OK
        patch_resp = self.api_client.patch(
            detail_url,
            {'position': 'API Engineering Intern'},
            format='json',
        )
        self.assertEqual(patch_resp.status_code, status.HTTP_200_OK)
        self.assertEqual(patch_resp.json()['position'], 'API Engineering Intern')

        # DELETE /api/v1/internships/<id>/ -> 204 No Content
        del_resp = self.api_client.delete(detail_url)
        self.assertEqual(del_resp.status_code, status.HTTP_204_NO_CONTENT)

        # Subsequent GET -> 404 Not Found
        not_found_resp = self.api_client.get(detail_url)
        self.assertEqual(not_found_resp.status_code, status.HTTP_404_NOT_FOUND)

    def test_challenge_b_query_parameter_status_filtering(self):
        InternshipRequest.objects.create(
            student=self.student,
            company_name='Pending Co',
            position='Intern A',
            start_date=date(2027, 1, 1),
            end_date=date(2027, 4, 1),
            status='PENDING',
        )
        InternshipRequest.objects.create(
            student=self.student,
            company_name='Approved Co',
            position='Intern B',
            start_date=date(2027, 2, 1),
            end_date=date(2027, 5, 1),
            status='APPROVED',
        )

        resp_approved = self.api_client.get(f'{self.list_url}?status=APPROVED')
        self.assertEqual(resp_approved.status_code, status.HTTP_200_OK)
        approved_data = resp_approved.json()
        self.assertEqual(len(approved_data), 1)
        self.assertEqual(approved_data[0]['company_name'], 'Approved Co')

        resp_pending = self.api_client.get(f'{self.list_url}?status=PENDING')
        self.assertEqual(resp_pending.status_code, status.HTTP_200_OK)
        pending_data = resp_pending.json()
        self.assertEqual(len(pending_data), 1)
        self.assertEqual(pending_data[0]['company_name'], 'Pending Co')

    def test_challenge_c_date_validation_rejects_invalid_range(self):
        self.api_client.force_authenticate(user=self.student)

        # start_date > end_date on POST -> 400 Bad Request
        bad_post = self.api_client.post(
            self.list_url,
            {
                'company_name': 'Bad Dates Inc',
                'position': 'QA Intern',
                'start_date': '2027-06-01',
                'end_date': '2027-05-01',
            },
            format='json',
        )
        self.assertEqual(bad_post.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('end_date', bad_post.json())

        # start_date == end_date on POST -> 400 Bad Request (strictly earlier required)
        equal_post = self.api_client.post(
            self.list_url,
            {
                'company_name': 'Same Day Inc',
                'position': 'QA Intern',
                'start_date': '2027-06-01',
                'end_date': '2027-06-01',
            },
            format='json',
        )
        self.assertEqual(equal_post.status_code, status.HTTP_400_BAD_REQUEST)

        # Valid item created, then PATCH with invalid end_date -> 400 Bad Request
        item = InternshipRequest.objects.create(
            student=self.student,
            company_name='Valid Corp',
            position='Dev Intern',
            start_date=date(2027, 3, 1),
            end_date=date(2027, 6, 1),
        )
        detail_url = reverse('internship-detail', args=[item.pk])
        bad_patch = self.api_client.patch(
            detail_url,
            {'end_date': '2027-02-01'},
            format='json',
        )
        self.assertEqual(bad_patch.status_code, status.HTTP_400_BAD_REQUEST)

    def test_part3_explicit_apiview_get_and_post(self):
        factory = APIRequestFactory()
        view = InternshipRequestListAPIView.as_view()

        post_request = factory.post(
            '/api/v1/internships/',
            {
                'company_name': 'APIView Corp',
                'position': 'Data Intern',
                'start_date': '2027-01-01',
                'end_date': '2027-03-31',
            },
            format='json',
        )
        force_authenticate(post_request, user=self.student)
        post_response = view(post_request)
        self.assertEqual(post_response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(post_response.data['company_name'], 'APIView Corp')

        get_request = factory.get('/api/v1/internships/')
        get_response = view(get_request)
        self.assertEqual(get_response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(get_response.data), 1)
        self.assertEqual(str(InternshipRequest.objects.first()), 'APIView Corp - api_student')

    def test_browsable_api_interface_renders_html(self):
        resp = self.client.get(self.list_url, HTTP_ACCEPT='text/html')
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertContains(resp, 'Internship Request List')
