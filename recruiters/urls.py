from django.urls import path
from . import views
app_name = 'recruiters'
urlpatterns = [
    path("", views.register_recruiter, name="recruiter_register"),
    path("login/", views.login_recruiter, name="recruiter_login"),
    path("home/", views.recruiter_home, name="recruiter_home"),
    path("job_posting/", views.recruiter_home, name="job_posting"),  # Uses the same recruiter_home view
    path("add_job/", views.add_job, name="add_job"),
    path("edit_job/<job_id>/", views.edit_job, name="edit_job"),
    path("delete_job/<str:job_id>/", views.delete_job, name="delete_job"),
    path("logout/", views.logout_recruiter, name="recruiter_logout"),
    path('recommended-profiles/', views.recommended_profiles, name='recommended_profiles'),
    path('profile/', views.view_profile, name='view_profile'),
    path('profile/edit/', views.edit_profile, name='edit_profile'),
    
]

