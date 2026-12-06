from django.urls import path

from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    path('register/', views.register, name='register'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('profile/', views.profile, name='profile'),
    path('lecturer/', views.lecturer_dashboard, name='lecturer_dashboard'),
    path('requests/create/', views.create_internship_request, name='create_internship_request'),
    path('requests/<int:pk>/review/', views.review_internship_request, name='review_internship_request'),
    path('admin-controls/users/<int:user_id>/role/', views.admin_assign_role, name='admin_assign_role'),
]
