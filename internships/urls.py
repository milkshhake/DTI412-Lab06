from django.urls import path

from .views import InternshipRequestDetailView, InternshipRequestListCreateView

urlpatterns = [
    path(
        'api/v1/internships/',
        InternshipRequestListCreateView.as_view(),
        name='internship-list-create',
    ),
    path(
        'api/v1/internships/<int:pk>/',
        InternshipRequestDetailView.as_view(),
        name='internship-detail',
    ),
]
