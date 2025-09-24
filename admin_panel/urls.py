from django.urls import path
from django.contrib.auth import views as auth_views
from .views import (
    admin_login,
    manage_users,
    moderate_content,
    generate_reports,
    admin_dashboard,
    train_recommendation_model,
    train_recommendation_profiles_model,
)
from .views import *

app_name = 'admin_panel'

urlpatterns = [
    path("", admin_login, name="admin_login"),
    path("admin/dashboard/", admin_dashboard, name="admin_dashboard"),
    path("admin/moderate-content/", moderate_content, name="moderate_content"),
    path("admin/reports/", generate_reports, name="generate_reports"),
    path("admin/train-recommendation/", train_recommendation_model, name="train_recommendation"),
    path("admin/train-recommendation-profiles/",  train_recommendation_profiles_model, name="train_recommendation_profiles_model"),
    path('manage_users/', manage_users, name='manage_users'),
    path('delete_student/<int:student_id>/', delete_student, name='delete_student'),
    path('delete_recruiter/<int:recruiter_id>/', delete_recruiter, name='delete_recruiter'),
    path('delete_job/<int:id>/', delete_job, name='delete_job'),
    path('logout/', auth_views.LogoutView.as_view(next_page='admin_panel:admin_login'), name='logout'),  # Redirect to admin_login
]
