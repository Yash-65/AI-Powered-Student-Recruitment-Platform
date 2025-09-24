from django.shortcuts import render, redirect
from django.contrib.auth.hashers import make_password, check_password
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from .models import RecruiterProfile, JobPosting

def register_recruiter(request):
    if request.method == "POST":
        username = request.POST["username"]
        email = request.POST["email"]
        password = request.POST["password"]
        company_name = request.POST["company_name"]
        contact_person = request.POST["contact_person"]

        # Check if username already exists
        if RecruiterProfile.objects.filter(username=username).exists():
            return render(request, "recruiter/register.html", {"error": "Username already exists!"})

        # Create Recruiter Profile with hashed password
        recruiter = RecruiterProfile.objects.create(
            username=username,
            email=email,
            password=make_password(password),  # Hash password before saving
            company_name=company_name,
            contact_person=contact_person,
        )

        return redirect("recruiters:recruiter_login")  # Redirect to login page after successful registration

    return render(request, "recruiter/register.html")

def login_recruiter(request):
    if request.method == "POST":
        username = request.POST["username"]
        password = request.POST["password"]

        try:
            recruiter = RecruiterProfile.objects.get(username=username)
            if check_password(password, recruiter.password):  # Check hashed password
                request.session["recruiter_id"] = recruiter.id  # Store recruiter ID in session
                return redirect("recruiters:recruiter_home")  # Redirect to recruiter home page
            else:
                return render(request, "recruiter/login.html", {"error": "Invalid credentials!"})
        except RecruiterProfile.DoesNotExist:
            return render(request, "recruiter/login.html", {"error": "Invalid credentials!"})

    return render(request, "recruiter/login.html")

from django.shortcuts import redirect

def recruiter_login_required(view_func):
    def wrapper(request, *args, **kwargs):
        if not request.session.get("recruiter_id"):
            return redirect("recruiters:recruiter_login")  # Added namespace
        return view_func(request, *args, **kwargs)
    return wrapper

@recruiter_login_required
def recruiter_home(request):
    recruiter_id = request.session.get("recruiter_id")
    if not recruiter_id:
        return redirect("recruiters:recruiter_login")  # Added namespace

    recruiter = RecruiterProfile.objects.get(id=recruiter_id)
    jobs = JobPosting.objects.filter(recruiter=recruiter)
    #print(jobs[0].id)

    return render(request, "recruiter/home.html", {"recruiter": recruiter, "jobs": jobs})

def logout_recruiter(request):
    request.session.flush()  # Clear session
    return redirect("recruiters:recruiter_login")  # Added namespace

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import RecruiterProfile, JobPosting
from .forms import JobPostingForm  # Assuming you created a JobPostingForm



@recruiter_login_required
def add_job(request):
    recruiter_id = request.session.get("recruiter_id")
    if not recruiter_id:
        return redirect("recruiter_login")

    recruiter = RecruiterProfile.objects.get(id=recruiter_id)
    if request.method == "POST":
        form = JobPostingForm(request.POST)
        if form.is_valid():
            job = form.save(commit=False)
            job.recruiter = RecruiterProfile.objects.get(id=recruiter_id)
            job.save()
            return redirect("recruiters:recruiter_home")
    else:
        form = JobPostingForm()
    
    return render(request, "recruiter/add_job.html", {"form": form})

from django.shortcuts import get_object_or_404, redirect, render
from .models import JobPosting, RecruiterProfile  # Ensure you have the Recruiter model imported

@recruiter_login_required
def edit_job(request, job_id):
    recruiter_id = request.session.get("recruiter_id")
    recruiter = get_object_or_404(RecruiterProfile, id=recruiter_id)  # Fetch recruiter from session ID
    job = get_object_or_404(JobPosting, job_id=job_id, recruiter=recruiter)
    
    if request.method == "POST":
        form = JobPostingForm(request.POST, instance=job)
        if form.is_valid():
            form.save()
            return redirect("recruiters:recruiter_home")
    else:
        form = JobPostingForm(instance=job)
    
    return render(request, "recruiter/edit_job.html", {"form": form})


@recruiter_login_required
def delete_job(request, job_id):
    recruiter_id = request.session.get("recruiter_id")
    recruiter = get_object_or_404(RecruiterProfile, id=recruiter_id) 
    job = get_object_or_404(JobPosting,  job_id=job_id, recruiter=recruiter)
    job.delete()
    return redirect("recruiters:recruiter_home")

from django.shortcuts import render, get_object_or_404
from .models import JobPosting, RecruiterProfile
from students.models import Student  # Import Student model
import joblib
import pandas as pd
import sqlite3
conn = sqlite3.connect("db.sqlite3")

# Read the JobPosting table into a DataFrame
jobs_df = pd.read_sql_query("SELECT * FROM students_student", conn)

# Close the connection
conn.close()
# Load the saved models

# Load the saved models (TF-IDF Vectorizer and Nearest Neighbors)
vectorizer = joblib.load("student_tfidf_vectorizer.pkl")
nbrs = joblib.load("student_nearest_neighbors.pkl")

# Function to find closest matches using skills
def find_closest_matches(input_skill_string):
    # Transform input skills using the loaded vectorizer
    input_vector = vectorizer.transform([input_skill_string])

    # Find nearest neighbors
    distances, indices = nbrs.kneighbors(input_vector)

   
    return jobs_df.loc[indices[0], :],distances
# Recommended profiles view
@recruiter_login_required
def recommended_profiles(request):
    recruiter_id = request.session.get("recruiter_id")
    recruiter = get_object_or_404(RecruiterProfile, id=recruiter_id)

    # Get all job postings for the current recruiter
    recruiter_jobs = JobPosting.objects.filter(recruiter=recruiter)

    print(recruiter_jobs[0].skills)

    # Collect skills from all job postings for the current recruiter
    job_skills = ", ".join(recruiter_jobs.values_list("skills", flat=True))
    
    #print(job_skills)
    # If the form is submitted (POST request), find matching profiles
    #if request.method == "POST":
    matched_profiles_df, distances = find_closest_matches(str(recruiter_jobs[0].skills))

    # Convert the DataFrame to a list of dictionaries
    matched_profiles = matched_profiles_df.to_dict(orient="records")


    # Check if any profiles are found
    if len(matched_profiles) > 0:
        context = {
            "input_skills": job_skills,
            "matched_profiles": zip(matched_profiles, distances[0]),  # Pair profiles with their distances
        }
    else:
        context = {
            "input_skills": job_skills,
            "error_message": "No matching profiles found for the given skills.",
        }

    return render(request, "recruiter/recommended_profiles.html", context)

    # Render the page with input skills if no form submission (GET request)
    #return render(request, "recruiter/recommended_profiles.html", {"input_skills": job_skills})

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import RecruiterProfile
from .forms import RecruiterProfileForm  # Assuming you have a form for this model

@recruiter_login_required
def view_profile(request):
    recruiter_id = request.session.get("recruiter_id")
    profile = get_object_or_404(RecruiterProfile, id=recruiter_id)
    print(profile.username)
    return render(request, 'recruiter/recruiter_profile.html', {'profile': profile})

@recruiter_login_required
def edit_profile(request):
    recruiter_id = request.session.get("recruiter_id")
    profile = get_object_or_404(RecruiterProfile, id=recruiter_id)
    if request.method == 'POST':
        form = RecruiterProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            return redirect('recruiters:view_profile')  # Added namespace
    else:
        form = RecruiterProfileForm(instance=profile)
    
    return render(request, 'recruiter/edit_profile.html', {'form': form})
