from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required, permission_required
from django.contrib.auth import login
from django.contrib.auth.forms import AuthenticationForm
from students.models import Student
from recruiters.models import RecruiterProfile, JobPosting
import joblib
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.neighbors import NearestNeighbors
import re
import string
from nltk.tokenize import word_tokenize
from nltk.stem import WordNetLemmatizer

from django.contrib.auth.decorators import login_required, permission_required
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib.auth import update_session_auth_hash

from students.models import Student  # Assuming your models are in the current app
from recruiters.models import RecruiterProfile 

@login_required
@permission_required("app.can_manage_users", raise_exception=True)
def manage_users(request):
    students = Student.objects.all()
    recruiters = RecruiterProfile.objects.all()
    return render(request, "admin_panel/manage_users.html", {"students": students, "recruiters": recruiters})


@login_required
@permission_required("app.can_manage_users", raise_exception=True)
def delete_student(request, student_id):
    student = get_object_or_404(Student, id=student_id)
    student.delete()
    return redirect('admin_panel:manage_users')


@login_required
@permission_required("app.can_manage_users", raise_exception=True)
def delete_recruiter(request, recruiter_id):
    recruiter = get_object_or_404(RecruiterProfile, id=recruiter_id)
    recruiter.delete()
    return redirect('admin_panel:manage_users')

from django.contrib import messages
@login_required
@permission_required("app.can_moderate_content", raise_exception=True)
def moderate_content(request):
    job_posts = JobPosting.objects.all()
    return render(request, "admin_panel/moderate_content.html", {"job_posts": job_posts})

@login_required
@permission_required('app.can_manage_jobs', raise_exception=True)
def delete_job(request, id):
    job = get_object_or_404( JobPosting, id=id)
    job.delete()
    messages.success(request, "Job posting deleted successfully.")
    return redirect('admin_panel:moderate_content')


@login_required
@permission_required("app.can_generate_reports", raise_exception=True)
def generate_reports(request):
    student_count = Student.objects.count()
    recruiter_count = RecruiterProfile.objects.count()
    job_count = JobPosting.objects.count()
    
    return render(request, "admin_panel/reports.html", {
        "student_count": student_count,
        "recruiter_count": recruiter_count,
        "job_count": job_count,
    })

from django.contrib.auth import login
from django.contrib.auth.forms import AuthenticationForm
from django.shortcuts import render, redirect

def admin_login(request):
    if request.method == "POST":
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            if user.is_staff:  # Check if the user is an admin (staff)
                login(request, user)
                return redirect("admin_panel:admin_dashboard")
            else:
                return render(request, "admin_panel/login.html", {"form": form, "error": "Access denied! Only admins can log in."})
    else:
        form = AuthenticationForm()
    
    return render(request, "admin_panel/login.html", {"form": form})

@login_required
def admin_dashboard(request):
    student_count = Student.objects.count()
    recruiter_count = RecruiterProfile.objects.count()
    job_count = JobPosting.objects.count()

    return render(request, "admin_panel/dashboard.html",{
        "student_count":student_count,
        "recruiter_count":recruiter_count,
        "job_count":job_count
    }
                  )

@login_required
@permission_required("app.can_generate_reports", raise_exception=True)
def train_recommendation_model(request):
    jobs = JobPosting.objects.all().values("id", "job_title", "skills")
    jobs_df = pd.DataFrame(jobs)

    # Preprocess skills data
    def preprocess_text(text):
        text = text.lower()
        text = re.sub(r'http\s+', ' ', text)
        text = re.sub(r'<.*?>', ' ', text)
        text = text.translate(str.maketrans('', '', string.punctuation))
        text = ' '.join(text.split())
        text_tokens = word_tokenize(text)
        lemmatizer = WordNetLemmatizer()
        lemmatized_tokens = [lemmatizer.lemmatize(token) for token in text_tokens]
        return " ".join(lemmatized_tokens)

    jobs_df['skills'] = jobs_df['skills'].apply(preprocess_text)

    # Train TF-IDF model
    vectorizer = TfidfVectorizer()
    X = vectorizer.fit_transform(jobs_df["skills"])

    nbrs = NearestNeighbors(n_neighbors=10, metric="cosine")
    nbrs.fit(X)

    # Save models
    joblib.dump(vectorizer, "tfidf_vectorizer.pkl")
    joblib.dump(nbrs, "nearest_neighbors.pkl")

    return render(request, "admin_panel/training_success.html")


@login_required
@permission_required("app.can_generate_reports", raise_exception=True)
def train_recommendation_profiles_model(request):
    jobs = Student.objects.all().values("id", "skills")
    jobs_df = pd.DataFrame(jobs)
    print(jobs_df)

    

    # Train TF-IDF model
    vectorizer = TfidfVectorizer()
    X = vectorizer.fit_transform(jobs_df["skills"])

    nbrs = NearestNeighbors(n_neighbors=10, metric="cosine")
    nbrs.fit(X)

    # Save models
    joblib.dump(vectorizer, "student_tfidf_vectorizer.pkl")
    joblib.dump(nbrs, "student_nearest_neighbors.pkl")

    return render(request, "admin_panel/training_success.html")

from django.shortcuts import render

def homepage(request):
    return render(request, 'admin_panel/homepage.html')
