
from django import forms
from .models import StudentProfile


class StudentProfileForm(forms.ModelForm):
    class Meta:
        model = StudentProfile
        fields = [
            'full_name',
            'college',
            'course',
            'year',
            'skills',
            'interests',
            'preferred_domain',
            'career_goal',
        ]

        widgets = {
            'skills': forms.Textarea(attrs={
                'placeholder': 'Enter skills or upload your resume'
            }),
            'interests': forms.Textarea(attrs={
                'placeholder': 'Enter your interests (optional)'
            }),
            'career_goal': forms.Textarea(attrs={
                'placeholder': 'Enter your career goal (optional)'
            }),
        }
