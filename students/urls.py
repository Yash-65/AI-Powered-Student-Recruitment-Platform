from django.urls import path
from .views import register_student, login_student, student_home, logout_student, student_profile,resume_generator,download_word
from .views import *
app_name = 'students'
urlpatterns = [
    path("", register_student, name="register"),
    path("login/", login_student, name="login"),
    path("home/", student_home, name="home"),
    path("profile/", student_profile, name="profile"),
    path("resume_generator/", resume_generator, name="resume_generator"),
    path("resume_generator/download_word/", download_word, name="download_word"),
    # path("skills_assessment/", skills_assessment, name="skills_assessment"),
     path('generate_assessment/', generate_assessment, name='generate_assessment'),
    path('start-assessment/', start_assessment, name='start_assessment'),
    path('results/', view_results, name='view_results'),
    path("logout/", logout_student, name="logout"),
]
