
from django.db import models
from django.contrib.auth.models import User


class StudentProfile(models.Model):

    YEAR_CHOICES = [
        ('1', '1st Year'),
        ('2', '2nd Year'),
        ('3', '3rd Year'),
        ('4', '4th Year'),
    ]

    DOMAIN_CHOICES = [
        ('Web Development', 'Web Development'),
        ('Data Science', 'Data Science'),
        ('Artificial Intelligence', 'Artificial Intelligence'),
        ('Machine Learning', 'Machine Learning'),
        ('Cyber Security', 'Cyber Security'),
        ('Cloud Computing', 'Cloud Computing'),
        ('Mobile Development', 'Mobile Development'),
        ('Other', 'Other'),
    ]

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE
    )

    resume = models.FileField(
        upload_to='resumes/',
        blank=True,
        null=True
    )

    full_name = models.CharField(
        max_length=100, blank=True, default=''
    )
    college = models.CharField(
        max_length=150, blank=True, default=''
    )
    course = models.CharField(
        max_length=100, blank=True, default=''
    )
    year = models.CharField(
        max_length=1,
        choices=YEAR_CHOICES,
        blank=True,
        default=''
    )

    skills = models.TextField(blank=True, default='')
    interests = models.TextField(blank=True, default='')

    preferred_domain = models.CharField(
        max_length=100,
        choices=DOMAIN_CHOICES,
        blank=True,
        default=''
    )

    career_goal = models.TextField(blank=True, default='')

    def __str__(self):
        return self.full_name or self.user.username
