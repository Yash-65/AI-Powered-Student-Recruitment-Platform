from django.core.management.base import BaseCommand
from admin_panel.models import AdminReport
from students.models import StudentProfile
from recruiters.models import RecruiterProfile
from jobs.models import JobPost
from django.utils.timezone import now
import json

class Command(BaseCommand):
    help = "Generate an admin report"

    def handle(self, *args, **kwargs):
        report_data = {
            "total_students": StudentProfile.objects.count(),
            "total_recruiters": RecruiterProfile.objects.count(),
            "total_jobs": JobPost.objects.count(),
        }

        AdminReport.objects.create(
            report_name="Platform Overview",
            report_type="User Engagement",
            generated_at=now(),
            data=report_data
        )

        self.stdout.write(self.style.SUCCESS("Successfully generated the report!"))
