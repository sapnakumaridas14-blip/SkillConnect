
import re

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.db import models

from .models import Internship, SavedInternship
from users.models import StudentProfile
from users.resume_utils import extract_resume_text


# --------------------------------------------------
# 1. INTERNSHIP LIST
# --------------------------------------------------

def internship_list(request):

    internships = Internship.objects.all()

    search_query = request.GET.get('search', '').strip()
    selected_domain = request.GET.get('domain', '').strip()
    selected_location = request.GET.get('location', '').strip()
    selected_work_mode = request.GET.get('work_mode', '').strip()

    # Search by internship title or company
    if search_query:
        internships = internships.filter(
            models.Q(title__icontains=search_query) |
            models.Q(company__icontains=search_query)
        )

    # Filter by domain
    if selected_domain:
        internships = internships.filter(domain=selected_domain)

    # Filter by location
    if selected_location:
        internships = internships.filter(
            location__icontains=selected_location
        )

    # Filter by work mode
    if selected_work_mode:
        internships = internships.filter(work_mode=selected_work_mode)

    # Get available domains and locations
    domains = Internship.objects.values_list(
        'domain', flat=True
    ).distinct()

    locations = Internship.objects.values_list(
        'location', flat=True
    ).distinct()

    # Get saved internship IDs for logged-in user
    if request.user.is_authenticated:
        saved_internship_ids = SavedInternship.objects.filter(
            user=request.user
        ).values_list('internship_id', flat=True)
    else:
        saved_internship_ids = []

    return render(request, 'internship_list.html', {
        'internships': internships,
        'domains': domains,
        'locations': locations,
        'search_query': search_query,
        'selected_domain': selected_domain,
        'selected_location': selected_location,
        'selected_work_mode': selected_work_mode,
        'saved_internship_ids': saved_internship_ids,
    })


# --------------------------------------------------
# 2. SAVE / REMOVE SAVED INTERNSHIP
# --------------------------------------------------

@login_required(login_url='/login/')
def toggle_saved_internship(request, internship_id):

    if request.method == 'POST':

        internship = get_object_or_404(
            Internship,
            id=internship_id
        )

        saved, created = SavedInternship.objects.get_or_create(
            user=request.user,
            internship=internship
        )

        # If already saved, remove it
        if not created:
            saved.delete()

    return redirect('/internships/')


# --------------------------------------------------
# 3. VIEW SAVED INTERNSHIPS
# --------------------------------------------------

@login_required(login_url='/login/')
def saved_internships(request):

    saved_items = SavedInternship.objects.filter(
        user=request.user
    ).select_related('internship')

    return render(request, 'saved_internships.html', {
        'saved_items': saved_items
    })


# --------------------------------------------------
# 4. RESUME-BASED INTERNSHIP RECOMMENDATIONS
# --------------------------------------------------

def recommendations(request):

    # Check login
    if not request.user.is_authenticated:
        return render(request, 'recommendations.html', {
            'message': 'Please login to get recommendations.'
        })

    # Get student profile
    try:
        profile = request.user.studentprofile

    except StudentProfile.DoesNotExist:
        return render(request, 'recommendations.html', {
            'message': 'Please complete your profile first.'
        })

    # Check uploaded resume
    if not profile.resume:
        return render(request, 'recommendations.html', {
            'message': 'Please upload your resume to get recommendations.'
        })

    # Extract resume text
    try:
        resume_text = extract_resume_text(profile.resume.path)

    except Exception:
        return render(request, 'recommendations.html', {
            'message': 'Unable to read your resume. Please upload another PDF or DOCX file.'
        })

    if not resume_text or not resume_text.strip():
        return render(request, 'recommendations.html', {
            'message': 'No text could be extracted from your resume. Please upload a readable PDF or DOCX file.'
        })

    # Convert extracted text to lowercase
    resume_text = resume_text.lower()

    results = []

    # Compare resume with every internship
    internships = Internship.objects.all()

    for internship in internships:

        # Get required skills
        required_skills = [
            skill.strip().lower()
            for skill in internship.required_skills.split(',')
            if skill.strip()
        ]

        matched_skills = []
        missing_skills = []

        # Check each required skill in resume
        for skill in required_skills:

            pattern = r'(?<!\w)' + re.escape(skill) + r'(?!\w)'

            if re.search(pattern, resume_text):
                matched_skills.append(skill)
            else:
                missing_skills.append(skill)

        # Calculate match percentage
        if required_skills:

            match_percentage = (
                len(matched_skills) / len(required_skills)
            ) * 100

        else:
            match_percentage = 0

        # Store recommendation result
        results.append({
            'internship': internship,
            'matched_skills': matched_skills,
            'missing_skills': missing_skills,
            'match_percentage': round(match_percentage),
        })

    # Sort by highest match percentage
    results.sort(
        key=lambda x: x['match_percentage'],
        reverse=True
    )

    return render(request, 'recommendations.html', {
        'results': results
    })
