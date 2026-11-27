
import re

from django.shortcuts import render
from django.contrib.auth.decorators import login_required

from internships.models import Internship
from users.models import StudentProfile
from users.resume_utils import extract_resume_text


def normalize_text(text):
    """Convert text to lowercase and standardize spaces."""

    text = str(text).lower()

    # Preserve important characters used in technical skills:
    # C++, C#, .NET, Node.js
    text = re.sub(r'[^a-z0-9+#.]', ' ', text)

    return re.sub(r'\s+', ' ', text).strip()


def skill_found(skill, resume_text):
    """Check whether a complete skill exists in resume text."""

    normalized_skill = normalize_text(skill)

    if not normalized_skill:
        return False

    pattern = (
        r'(?<![a-z0-9+#])'
        + re.escape(normalized_skill)
        + r'(?![a-z0-9+#])'
    )

    return re.search(pattern, resume_text) is not None


@login_required(login_url='/login/')
def recommendations(request):

    # 1. Get student profile
    try:
        profile = StudentProfile.objects.get(user=request.user)

    except StudentProfile.DoesNotExist:
        return render(request, 'recommendations.html', {
            'message': 'Please create your student profile first.',
            'results': []
        })

    # 2. Check uploaded resume
    if not profile.resume:
        return render(request, 'recommendations.html', {
            'message': 'Please upload your resume from My Profile.',
            'results': []
        })

    # 3. Extract resume text
    try:
        extracted_text = extract_resume_text(profile.resume.path)

    except Exception as e:
        print("Resume extraction error:", e)

        return render(request, 'recommendations.html', {
            'message': 'Unable to read your resume. Please upload a valid PDF or DOCX file.',
            'results': []
        })

    # 4. Check extracted text
    if not extracted_text or not extracted_text.strip():
        return render(request, 'recommendations.html', {
            'message': 'No text found in your resume. Scanned PDFs may require OCR.',
            'results': []
        })

    # 5. Normalize resume text
    resume_text = normalize_text(extracted_text)

    # 6. Get internships from database
    internships = Internship.objects.all()

    results = []

    # 7. Compare resume with each internship
    for internship in internships:

        # Support commas, semicolons and line breaks
        required_skills = re.split(
            r'[,;\n\r]+',
            internship.required_skills or ''
        )

        # Remove empty and duplicate skills
        unique_skills = []
        seen_skills = set()

        for skill in required_skills:

            skill = skill.strip()
            normalized_skill = normalize_text(skill)

            if normalized_skill and normalized_skill not in seen_skills:
                unique_skills.append(skill)
                seen_skills.add(normalized_skill)

        matched_skills = []
        missing_skills = []

        # Compare each required skill with resume text
        for skill in unique_skills:

            if skill_found(skill, resume_text):
                matched_skills.append(skill)
            else:
                missing_skills.append(skill)

        # 8. Calculate match percentage
        total_skills = len(unique_skills)

        if total_skills:
            match_percentage = round(
                len(matched_skills) / total_skills * 100
            )
        else:
            match_percentage = 0

        # 9. Store results
        results.append({
            'internship': internship,
            'match_percentage': match_percentage,
            'matched_skills': matched_skills,
            'missing_skills': missing_skills,
        })

    # 10. Sort by highest match
    results.sort(
        key=lambda item: item['match_percentage'],
        reverse=True
    )

    # 11. Display results
    return render(request, 'recommendations.html', {
        'results': results,
        'message': None,
    })
