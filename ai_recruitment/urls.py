from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('students/', include('students.urls')),
    path('recruiters/', include('recruiters.urls')),
    path('admin_panel/', include('admin_panel.urls')),
    path('', include('homepage.urls')),  # Set the homepage app as root
]
