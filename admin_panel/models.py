from django.db import models

class AdminReport(models.Model):
    REPORT_TYPES = [
        ('User Engagement', 'User Engagement'),
        ('Job Applications', 'Job Applications'),
        ('Revenue', 'Revenue'),
        ('Diversity', 'Diversity'),
        ('Custom', 'Custom'),
    ]

    report_name = models.CharField(max_length=255)
    report_type = models.CharField(max_length=50, choices=REPORT_TYPES, default='Custom')
    filters = models.JSONField(blank=True, null=True)  # Store applied filters (e.g., date range)
    generated_at = models.DateTimeField(auto_now_add=True)
    data = models.JSONField()  # Store report data in JSON format

    def __str__(self):
        return f"{self.report_name} ({self.report_type}) - {self.generated_at.strftime('%Y-%m-%d')}"
