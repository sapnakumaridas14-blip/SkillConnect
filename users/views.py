from django.shortcuts import render, redirect
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth import login, logout
from .forms import StudentProfileForm
from .models import StudentProfile
from .resume_utils import extract_resume_text

def home(request):
    return render(request, 'home.html')


def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)

        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('/dashboard/')

    else:
        form = UserCreationForm()

    return render(request, 'register.html', {'form': form})

def user_login(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)

        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('/dashboard/')

    else:
        form = AuthenticationForm()

    return render(request, 'login.html', {'form': form})


def user_logout(request):
    logout(request)
    return redirect('/')


def dashboard(request):
    if not request.user.is_authenticated:
        return redirect('/login/')

    return render(request, 'dashboard.html')

def profile(request):
    if not request.user.is_authenticated:
        return redirect('/login/')

    try:
        student_profile = request.user.studentprofile
    except StudentProfile.DoesNotExist:
        student_profile = None

    if request.method == 'POST':
        if student_profile:
            form = StudentProfileForm(
                request.POST,
                instance=student_profile
            )
        else:
            form = StudentProfileForm(request.POST)

        if form.is_valid():
              profile = form.save(commit=False)
              profile.user = request.user

              if request.FILES.get('resume'):
                 profile.resume = request.FILES['resume']
                 profile.save()

                 try:
                     extracted_text = extract_resume_text(
                     profile.resume.path
                    )
                 except Exception:
                     extracted_text = ''

                 return render(request, 'profile.html', {
                     'form': StudentProfileForm(instance=profile),
                      'extracted_text': extracted_text,
                     'resume_uploaded': True,
                })

        profile.save()
        return redirect('/dashboard/')
    else:
        if student_profile:
            form = StudentProfileForm(instance=student_profile)
        else:
            form = StudentProfileForm()

    return render(
        request,
        'profile.html',
        {'form': form}
    )