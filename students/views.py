from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.shortcuts import render, redirect
from .models import Student

from django.shortcuts import render, redirect
from django.contrib.auth.hashers import make_password, check_password
from .models import Student
# from flask import Flask, render_template, request, send_file  # Not needed for Django
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
import openai

def register_student(request):
    if request.method == "POST":
        username = request.POST["username"]
        email = request.POST["email"]
        password = request.POST["password"]

        # Check if username or email already exists
        if Student.objects.filter(username=username).exists():
            return render(request, "register.html", {"error": "Username already exists!"})
        if Student.objects.filter(email=email).exists():
            return render(request, "register.html", {"error": "Email already registered!"})

        # Create a new student with hashed password
        student = Student.objects.create(
            username=username,
            email=email,
            password=make_password(password)  # Hash password before storing
        )

        return redirect("students:login")
 # Redirect to login page after successful registration

    return render(request, "register.html")


def login_student(request):
    if request.method == "POST":
        username = request.POST["username"]
        password = request.POST["password"]

        try:
            student = Student.objects.get(username=username)
            print(student)
        except Student.DoesNotExist:
            return render(request, "login.html", {"error": "Invalid username "})
        print(check_password(password, student.password))
        # Check password using Django's hashing
        if check_password(password, student.password):
            # Store student ID in session (since we aren't using Django's auth system)
            request.session["student_id"] = student.id
            return redirect("students:home")  # Redirect to home page
        else:
            return render(request, "login.html", {"error": "Invalid password!"})

    return render(request, "login.html")


def logout_student(request):
    request.session.flush()  # Clear session data
    return redirect("students:login")  # Redirect to login page


from django.shortcuts import redirect

def student_login_required(view_func):
    def wrapper(request, *args, **kwargs):
        if not request.session.get("student_id"):
            return redirect("students:login")  # Redirect to login if not authenticated
        return view_func(request, *args, **kwargs)
    return wrapper



from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from recruiters.models import JobPosting


from django.shortcuts import render
from recruiters.models import JobPosting
from .models import Student  # Import Student model
import joblib
import sqlite3
import pandas as pd

# Connect to the SQLite database
conn = sqlite3.connect("db.sqlite3")

# Read the JobPosting table into a DataFrame
jobs_df = pd.read_sql_query("SELECT * FROM recruiters_jobposting", conn)

# Close the connection
conn.close()
# Load the saved models
vectorizer = joblib.load("tfidf_vectorizer.pkl")
nbrs = joblib.load("nearest_neighbors.pkl")

# Define the function to find closest matches
def find_closest_matches(input_skill_string):
    # Transform input skills using the loaded vectorizer
    input_vector = vectorizer.transform([input_skill_string])

    # Find nearest neighbors
    distances, indices = nbrs.kneighbors(input_vector)

    # Display results
    print(f"\nInput Skills: {input_skill_string}")
    print("Top Job Matches:")

    for i in range(len(indices[0])):
        try:
            job_title = jobs_df.loc[indices[0][i], 'job_title']
            distance = distances[0][i]
            print(f"{i+1}. {job_title} (Similarity Score: {1 - distance:.4f})")
            return jobs_df.loc[indices[0], :]
        except:
            pass
   
# Test with a sample skill string
#find_closest_matches("Python, Machine Learning, Communication, JavaScript, HTML, CSS, MongoDB, R, Matplotlib, Seaborn, Pandas, Numpy, Decision Trees, Scrum, Selenium, API Integration, Django, Flask, RESTful Web Services, MySQL, MongoDB")
import pandas as pd

@student_login_required
def student_home(request):
    student_id = request.session.get("student_id")
    student = Student.objects.get(id=student_id)

    # Ensure profile exists
    student_profile, _ = Student.objects.get_or_create(id=student_id)
    # Fetch recommended jobs as a DataFrame
    recommended_jobs_df = find_closest_matches(str(student_profile.skills))

    # Convert DataFrame to a list of dictionaries
    try:
        recommended_jobs = recommended_jobs_df.to_dict(orient="records")
    except:
        recommended_jobs=[]

    # Search jobs
    query = request.GET.get("q", "")
    jobs = JobPosting.objects.filter(job_title__icontains=query) if query else JobPosting.objects.all()

    return render(request, "home.html", {
        "student": student,
        "profile": student_profile,
        "jobs": jobs,
        "recommended_jobs": recommended_jobs,
        "query": query
    })



@student_login_required
def student_profile(request):
    # Get student from session
    student_id = request.session.get("student_id")
    if not student_id:
        return redirect("login")

    student = Student.objects.get(id=student_id)
    student_profile, created = Student.objects.get_or_create(username=student)

    if request.method == "POST":
        student_profile.education = request.POST.get("education", student_profile.education)
        student_profile.experience = request.POST.get("experience", student_profile.experience)
        student_profile.skills = request.POST.get("skills", student_profile.skills)

        if "resume" in request.FILES:
            student_profile.resume = request.FILES["resume"]

        student_profile.portfolio_link = request.POST.get("portfolio_link", student_profile.portfolio_link)
        student_profile.save()

        return redirect("students:home")  # Stay on profile page after updating

    return render(request, "profile.html", {"student": student, "profile": student_profile})



def logout_student(request):
    logout(request)
    return redirect("students:login")
import openai
import random
from django.shortcuts import render
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from .models import Student
import os

def generate_full_resume(name, email, skills, experience):
    """Generate a complete professional resume using OpenAI."""
    openai.api_key = os.environ.get("OPENAI_API_KEY")
    
    prompt = f"""
    Generate a professional resume for {name}. 
    Email: {email}
    Skills: {skills}
    Experience: {experience}
    
    The resume should include:
    - A strong professional objective
    - A well-structured skills section
    - A detailed experience section
    - A relevant education section
    - A projects and certifications section
    Format it professionally.
    Note:Please avoid this text(Additional details and references available upon request.*)
    """
    
    try:
        response = openai.ChatCompletion.create(
            model="gpt-3.5-turbo",  # Changed to gpt-3.5-turbo
            messages=[{"role": "user", "content": prompt}]
        )
        return response["choices"][0]["message"]["content"]
    except Exception as e:
        raise RuntimeError(f"OpenAI error: {str(e)}")
def create_pdf(name, full_resume):
    """Generate a professional PDF resume using ReportLab."""
    pdf_path = f"{name}_resume.pdf"
    c = canvas.Canvas(pdf_path, pagesize=letter)
    width, height = letter

    # Title
    c.setFont("Helvetica-Bold", 16)
    c.drawString(50, height - 50, f"Resume - {name}")

    # Resume Content
    c.setFont("Helvetica", 12)
    y_position = height - 80

    for line in full_resume.split("\n"):
        if y_position < 50:  # New page if text reaches the bottom
            c.showPage()
            c.setFont("Helvetica", 12)
            y_position = height - 50
        
        c.drawString(50, y_position, line)
        y_position -= 20

    c.save()
    return pdf_path


@student_login_required
def resume_generator(request):
    """
    Generates an AI-powered resume for the student based on the data provided in the form.
    """
    if request.method == "POST":
        # Retrieving form data using POST
        name = request.POST["name"]
        email = request.POST["email"]
        skills = request.POST["skills"]
        experience = request.POST["experience"]

        # Validate form data (optional, but recommended)
        if not all([name, email, skills, experience]):
            return render(request, "index.html", {"error": "All fields are required."})
        
        # Generate AI-based full resume
        try:
            full_resume = generate_full_resume(name, email, skills, experience)
        except Exception as exc:
            return render(request, "index.html", {"error": str(exc)})

        # Return the generated resume to be displayed
        return render(request, "resume.html", {"name": name, "full_resume": full_resume})

    # For GET requests, simply render the initial page with the form
    return render(request, "index.html")


from django.http import HttpResponse
from docx import Document
import os

from django.http import HttpResponse
from io import BytesIO
from docx import Document

def download_word(request):
    # Retrieve the name and resume content from the form data
    name = request.POST.get("name")  # Use .get() to avoid errors if the key is missing
    full_resume = request.POST.get("full_resume")

    # Check if both name and resume are provided
    if not name or not full_resume:
        return HttpResponse("Error: Missing data", status=400)

    # Create a Word document
    doc = Document()
    
    # Add a title and content to the Word document
    #doc.add_heading(f"Resume of {name}", 0)
    doc.add_paragraph(full_resume)

    # Save the document to a BytesIO object (in-memory file)
    doc_stream = BytesIO()
    doc.save(doc_stream)

    # Prepare the response to send the Word file as a download
    doc_stream.seek(0)  # Reset the pointer to the beginning of the in-memory file
    response = HttpResponse(doc_stream, content_type='application/vnd.openxmlformats-officedocument.wordprocessingml.document')
    response['Content-Disposition'] = f'attachment; filename={name}_Resume.docx'
    
    return response


import openai
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import SkillAssessments, Student



# View to generate questions based on student's skills
@student_login_required
def generate_assessment(request):
    student_id = request.session.get("student_id")
    if not student_id:
        return redirect("students:login")

    students = Student.objects.get(id=student_id)

    # Fetch the skills from the student's profile
    skills = students.skills.split(',')  # Assuming skills are a comma-separated string
    if request.method == "POST":
        openai.api_key = os.environ.get("OPENAI_API_KEY")
        
        # Loop over the student's skills and generate a question for each
        for skill in skills:
            try:
                # Call OpenAI with the new gpt-3.5-turbo model
                response = openai.ChatCompletion.create(
                    model="gpt-3.5-turbo",
                    messages=[
                        {"role": "system", "content": "You are a helpful assistant."},
                        {"role": "user", "content": f"Generate only the question to assess {skill} skill level without any extra text or explanations."}
                    ]
                )
                question_text = response.choices[0].message['content'].strip()

                # Generate the correct answer for the question (optional)
                correct_answer_response = openai.ChatCompletion.create(
                    model="gpt-3.5-turbo",
                    messages=[
                        {"role": "system", "content": "You are a helpful assistant."},
                        {"role": "user", "content": f"Provide only the correct answer for the question: {question_text}, without any additional text or explanations."}

                    ]
                )
                correct_answer = correct_answer_response.choices[0].message['content'].strip()

                # Save the question and correct answer to the SkillAssessment model
                SkillAssessments.objects.create(
                        student=str(students.username),  # Assign the student, not user
                        skill=skill.strip(),
                        question=question_text,
                        correct_answer=correct_answer
                    )
            except Exception as e:
                messages.error(request, f"Error generating assessment for {skill}: {str(e)}")
                continue

        messages.success(request, 'Assessment generated successfully.')
        return redirect('students:start_assessment')

    context = {
        'student': students,
    }
    return render(request, 'generate_assessment.html', context)

from fuzzywuzzy import fuzz
from django.contrib import messages

@student_login_required
def start_assessment(request):
    student_id = request.session.get("student_id")
    if not student_id:
        return redirect("students:login")

    students = Student.objects.get(id=student_id)
    print(students.username)
    assessments = SkillAssessments.objects.filter(student=students.username, user_answer__isnull=True)
    print(assessments)

    if request.method == 'POST':
        for assessment in assessments:
            user_answer = request.POST.get(f'question_{assessment.id}')
            assessment.user_answer = user_answer

            # Compare the user's answer with the correct answer using string similarity
            correct_answer = assessment.correct_answer
            similarity_score = fuzz.token_set_ratio(user_answer.lower(), correct_answer.lower())

            # Set a threshold for determining if the answer is correct (e.g., 70% similarity)
            is_correct = similarity_score >= 70
            assessment.is_correct = is_correct

            # Provide feedback based on similarity score
            if is_correct:
                feedback = "Correct! Your answer is similar to the correct answer."
            else:
                feedback = f"Your answer is incorrect. Here's the correct answer: {correct_answer}. " \
                           f"Focus on understanding the box model components."

            assessment.feedback = feedback

            # Save the assessment with the user's answer, correctness, and feedback
            assessment.save()

        messages.success(request, "Assessment submitted! Check your results.")
        return redirect('students:view_results')

    return render(request, 'assessment.html', {'assessments': assessments})


@student_login_required
def view_results(request):
    student_id = request.session.get("student_id")
    if not student_id:
        return redirect("students:login")

    students = Student.objects.get(id=student_id)
    
    # Correct filtering to use the student object
    
    assessments = SkillAssessments.objects.filter(student=students.username)
    print(assessments)
    
    return render(request, 'results.html', {'assessments': assessments})
