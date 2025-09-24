# from django.contrib import admin
# from django.urls import path
# from django.shortcuts import render, redirect
# from django.contrib import messages
# import joblib
# import pandas as pd
# import re
# import string
# from nltk.tokenize import word_tokenize
# from nltk.stem import WordNetLemmatizer
# from sklearn.feature_extraction.text import TfidfVectorizer
# from sklearn.neighbors import NearestNeighbors
# from students.models import StudentProfile
# from recruiters.models import RecruiterProfile, JobPosting


# ### ✅ 1️⃣ Standard Django Models ###
# class StudentProfileAdmin(admin.ModelAdmin):
#     list_display = ("user",)
#     search_fields = ("user__username", "user__email", "skills")


# class RecruiterProfileAdmin(admin.ModelAdmin):
#     list_display = ("user",)
#     search_fields = ("user__username", "user__email", "company_name")


# class JobPostingAdmin(admin.ModelAdmin):
#     list_display = ("job_title",)
#     search_fields = ("job_title",)


# admin.site.register(StudentProfile, StudentProfileAdmin)
# admin.site.register(RecruiterProfile, RecruiterProfileAdmin)
# admin.site.register(JobPosting, JobPostingAdmin)


# ### ✅ 2️⃣ Create a Separate Admin Tab ###
# class CustomAdminSite(admin.AdminSite):
#     """Custom Django Admin Site with a separate 'Train Recommendation Model' tab."""
    
#     site_header = "AI Student Recruiting Admin"
#     site_title = "Admin Panel"
#     index_title = "Welcome to the Admin Dashboard"

#     def get_urls(self):
#         """Add a new admin page."""
#         urls = super().get_urls()
#         custom_urls = [
#             path("train-recommendation-model/", self.admin_view(self.train_model_view), name="train_model"),
#         ]
#         return custom_urls + urls

#     def train_model_view(self, request):
#         """Train job recommendation model when admin clicks the button."""
#         if request.method == "POST":
#             jobs = JobPosting.objects.all().values("id", "job_title", "skills")
#             jobs_df = pd.DataFrame(jobs)

#             if jobs_df.empty:
#                 messages.error(request, "No job postings found to train the model.")
#                 return redirect(request.path)

#             # Preprocess skills text
#             def preprocess_text(text):
#                 if not text:
#                     return ""
#                 text = text.lower()
#                 text = re.sub(r"http\s+", " ", text)
#                 text = re.sub(r"<.*?>", " ", text)
#                 text = text.translate(str.maketrans("", "", string.punctuation))
#                 text = " ".join(text.split())
#                 text_tokens = word_tokenize(text)
#                 lemmatizer = WordNetLemmatizer()
#                 lemmatized_tokens = [lemmatizer.lemmatize(token) for token in text_tokens]
#                 return " ".join(lemmatized_tokens)

#             jobs_df["skills"] = jobs_df["skills"].apply(preprocess_text)

#             # Train TF-IDF model
#             vectorizer = TfidfVectorizer()
#             X = vectorizer.fit_transform(jobs_df["skills"])

#             nbrs = NearestNeighbors(n_neighbors=10, metric="cosine")
#             nbrs.fit(X)

#             # Save models
#             joblib.dump(vectorizer, "tfidf_vectorizer.pkl")
#             joblib.dump(nbrs, "nearest_neighbors.pkl")

#             messages.success(request, "Recommendation model trained and saved successfully!")
#             return redirect(request.path)

#         return render(request, "admin/train_recommendation_model.html")

# # Create an instance of the custom admin site
# custom_admin_site = CustomAdminSite(name="custom_admin")
