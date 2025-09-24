from django.db import models

class RecruiterProfile(models.Model):
    username = models.CharField(max_length=150, unique=True,default="", blank=True)
    email = models.EmailField(unique=True, default="", blank=True)  #
    password = models.CharField(max_length=255,default="", blank=True)  # Store hashed password using Django's authentication system
    company_name = models.CharField(max_length=255)
    company_website = models.URLField(blank=True, null=True)
    contact_person = models.CharField(max_length=255)
    contact_phone = models.CharField(max_length=20, blank=True, null=True)
    company_size = models.CharField(max_length=50, blank=True, null=True)
    industry = models.CharField(max_length=255, blank=True, null=True)
    location = models.CharField(max_length=255, blank=True, null=True)
    bio = models.TextField(blank=True, null=True)  # About the recruiter
    logo = models.ImageField(upload_to="company_logos/", blank=True, null=True)

    def __str__(self):
        return self.company_name

class JobPosting(models.Model):
    job_id = models.CharField(max_length=50, unique=True)
    recruiter = models.ForeignKey(RecruiterProfile, on_delete=models.CASCADE)  # Updated to link to recruiter profile
    job_title = models.CharField(max_length=255)
    role = models.CharField(max_length=255)
    experience = models.CharField(max_length=50, blank=True, null=True)
    qualifications = models.TextField(blank=True, null=True)
    salary_range = models.CharField(max_length=100, blank=True, null=True)
    location = models.CharField(max_length=255)
    country = models.CharField(max_length=100)
    latitude = models.FloatField(blank=True, null=True)
    longitude = models.FloatField(blank=True, null=True)
    work_type = models.CharField(max_length=50, choices=[("Remote", "Remote"), ("On-site", "On-site"), ("Hybrid", "Hybrid")])
    company_size = models.CharField(max_length=50, blank=True, null=True)
    job_posting_date = models.DateTimeField(auto_now_add=True)
    preference = models.TextField(blank=True, null=True)
    contact_person = models.CharField(max_length=255, blank=True, null=True)
    contact = models.CharField(max_length=100, blank=True, null=True)
    job_portal = models.CharField(max_length=255, blank=True, null=True)
    job_description = models.TextField()
    benefits = models.TextField(blank=True, null=True)
    skills = models.TextField()  # Store skills as comma-separated values
    responsibilities = models.TextField(blank=True, null=True)
    company = models.CharField(max_length=255)
    company_profile = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"{self.job_title} at {self.company}"
