from django.db import models

class Student(models.Model):
    username = models.CharField(max_length=150, unique=True)
    email = models.EmailField(unique=True)
    password = models.CharField(max_length=128)  # Store hashed passwords, not plain text
    education = models.TextField()
    experience = models.TextField()
    skills = models.TextField()
    resume = models.FileField(upload_to="resumes/", null=True, blank=True)
    portfolio_link = models.URLField(blank=True)

    def __str__(self):
        return self.username
from django.db import models
from django.contrib.auth.models import User



class SkillAssessments(models.Model):
    student = models.CharField(max_length=150, null=True)
    skill = models.CharField(max_length=255)
    question = models.TextField()
    correct_answer = models.TextField()
    user_answer = models.TextField(blank=True, null=True)
    is_correct = models.BooleanField(default=False)
    feedback = models.TextField(blank=True, null=True)

