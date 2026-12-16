# Smart Internship Management System (Lab 05 & Lab 06)

DTI412 Special Topic in Application Development — Django Authentication, RBAC & RESTful API Development with DRF.

## Features Implemented

### Core Lab (Parts 1–7)
- **Virtual Environment & Dependencies**: Isolated Python `venv` with `django` and `python-dotenv` tracked in `requirements.txt`.
- **Custom User Model (`accounts.CustomUser`)**: Extends `AbstractUser` with `student_id` and `faculty` configured via `AUTH_USER_MODEL` before initial migrations.
- **Session Authentication**: Login (`/login/`), Logout (`/logout/`), and protected routes (`@login_required`).
- **Role-Based Access Control (RBAC)**: Django Groups (`Student`, `Lecturer`, `Admin`) and protected `/lecturer/` portal returning HTTP `403 Forbidden` for unauthorized users.
- **Environment Variable Secret Protection**: `SECRET_KEY` and `DEBUG` loaded from `.env` using `python-dotenv`.
- **Git Hygiene**: `.gitignore` strictly excludes `venv/`, `.env`, `db.sqlite3`, and `__pycache__/`.

### Practical Challenges (A–D)
- **Challenge A — Profile Page (`/profile/`)**: Displays `username`, `email`, `student_id`, `faculty`, and assigned role; allows authenticated profile updates; redirects unauthenticated users to `/login/`.
- **Challenge B — Registration Page (`/register/`)**: `CustomUserCreationForm` (`UserCreationForm` subclass) capturing `student_id` and `faculty`, automatically assigning newly registered accounts to the `Student` group.
- **Challenge C — Dynamic Dashboard (`/dashboard/`)**: Role-specific dashboard widgets switching dynamically between **Student** (*My Requests*), **Lecturer** (*Review Queue*), and **Admin** (*User Controls*).
- **Challenge D — Internship Request Module (`InternshipRequest`)**: Students submit requests (`/requests/create/`), Lecturers evaluate/approve/reject (`/lecturer/` & `/requests/<id>/review/`), and Admins manage all users and records (`/dashboard/` & `/admin/`).

## Quick Setup

```bash
python -m venv venv
# Windows:
venv\Scripts\activate
# macOS / Linux:
# source venv/bin/activate

pip install -r requirements.txt
```

Create a `.env` file in the project root (see `.env.example`):

```env
SECRET_KEY=your-secret-key
DEBUG=True
```

Run migrations, seed RBAC groups and demo accounts, and start the server:

```bash
python manage.py migrate
python manage.py setup_rbac
python manage.py runserver
```

### Demo Accounts (from `setup_rbac`)
| Role | Username | Password |
| --- | --- | --- |
| Admin / Superuser | `admin` | `AdminPass123!` |
| Lecturer | `lecturer1` | `LecturerPass123!` |
| Student | `student1` | `StudentPass123!` |

## Running Tests

```bash
python manage.py test -v 2
```

## Lab 06: RESTful API (Django REST Framework)

### Endpoints
- `GET /api/v1/internships/` — List all internship requests (supports `?status=PENDING|APPROVED|REJECTED`)
- `POST /api/v1/internships/` — Create a new internship request (authenticated; `start_date` must be strictly earlier than `end_date`)
- `GET /api/v1/internships/<id>/` — Retrieve a single internship request
- `PUT /api/v1/internships/<id>/` — Full update of an internship request
- `PATCH /api/v1/internships/<id>/` — Partial update of an internship request
- `DELETE /api/v1/internships/<id>/` — Delete an internship request
- `/api-auth/` — DRF Browsable API login/logout

### Advanced Challenges Implemented
- **Challenge A**: Nested `student` serializer output (`username`, `email`, `role`) via `StudentSummarySerializer`.
- **Challenge B**: Query parameter status filtering (`?status=APPROVED`) in `InternshipRequestListCreateView.get_queryset()`.
- **Challenge C**: `validate()` in `InternshipRequestSerializer` ensuring `start_date < end_date`.

### Postman Collection
Import `postman/Smart_Internship_API_Lab06.postman_collection.json` into Postman (pre-configured with Basic Auth for `student1` / `StudentPass123!`).
