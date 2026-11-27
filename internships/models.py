
from django.db import models
from django.contrib.auth.models import User


class Internship(models.Model):

    WORK_MODE_CHOICES = [
        ('Remote', 'Remote'),
        ('On-site', 'On-site'),
        ('Hybrid', 'Hybrid'),
    ]

    company = models.CharField(max_length=150)
    title = models.CharField(max_length=150)

    description = models.TextField()

    required_skills = models.TextField(
        help_text="Enter skills separated by commas"
    )

    domain = models.CharField(max_length=100)

    location = models.CharField(max_length=100)

    work_mode = models.CharField(
        max_length=20,
        choices=WORK_MODE_CHOICES
    )

    duration = models.CharField(max_length=50)

    stipend = models.CharField(max_length=100)

    eligibility = models.TextField()

    # Internship application URL
    application_link = models.URLField(
        blank=True,
        null=True,
        help_text="Paste the internship application URL"
    )

    def __str__(self):
        return f"{self.title} - {self.company}"


# Saved Internship Model
class SavedInternship(models.Model):

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE
    )

    internship = models.ForeignKey(
        Internship,
        on_delete=models.CASCADE
    )

    saved_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'internship')

    def __str__(self):
        return f"{self.user.username} - {self.internship.title}"
