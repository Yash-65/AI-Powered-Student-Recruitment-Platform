from django import forms
from django.utils.safestring import mark_safe
from .models import JobPosting

class JobPostingForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super(JobPostingForm, self).__init__(*args, **kwargs)
        required_fields = [
            'job_id', 'job_title', 'role', 'location', 'country',
            'work_type', 'job_description', 'skills', 'company'
        ]
        for field_name in required_fields:
            if field_name in self.fields:
                field = self.fields[field_name]
                field.label = mark_safe(f'{field.label} <span style="color: red;">*</span>')

    class Meta:
        model = JobPosting
        fields = [
            "job_id","job_title", "role", "experience", "qualifications", "salary_range",
            "location", "country", "work_type", "company_size", "preference",
            "contact_person", "contact", "job_portal", "job_description",
            "benefits", "skills", "responsibilities", "company", "company_profile"
        ]
from django import forms
from .models import RecruiterProfile

class RecruiterProfileForm(forms.ModelForm):
    class Meta:
        model = RecruiterProfile
        fields = [
            'username', 'email', 'company_name', 'company_website',
            'contact_person', 'contact_phone', 'company_size', 
            'industry', 'location', 'bio', 'logo'
        ]
        # Add widgets if you need custom input types or placeholders
        widgets = {
            'bio': forms.Textarea(attrs={'rows': 4, 'cols': 40}),
            'company_website': forms.URLInput(attrs={'placeholder': 'https://'}),
        }
