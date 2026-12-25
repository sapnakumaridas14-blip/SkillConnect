
import os
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from groq import Groq


@login_required(login_url='/login/')
def chatbot_home(request):
    return render(request, 'chatbot/chat.html')


@login_required(login_url='/login/')
@require_POST
def chatbot_api(request):
    message = request.POST.get('message', '').strip()

    if not message:
        return JsonResponse({
            'success': False,
            'reply': 'Please enter a message.'
        }, status=400)

    api_key = os.getenv('GROQ_API_KEY')

    if not api_key:
        return JsonResponse({
            'success': False,
            'reply': 'Groq API key is not configured.'
        }, status=500)

    try:
        client = Groq(
    api_key=api_key,
    base_url="https://api.groq.com/openai/v1",
    timeout=60,
    max_retries=0
)

        response = client.chat.completions.create(
            model='openai/gpt-oss-120b',
            messages=[
                {
                    'role': 'system',
                    'content': (
                        'You are SkillConnect AI, a friendly career assistant. '
                        'Help students with internships, resumes, skills, '
                        'career guidance, interview preparation and learning. '
                        'Give clear, practical and beginner-friendly answers.'
                    )
                },
                {
                    'role': 'user',
                    'content': message
                }
            ],
            temperature=0.7,
            max_tokens=800
        )

        reply = response.choices[0].message.content

        return JsonResponse({
            'success': True,
            'reply': reply
        })

    except Exception as e:
        import traceback
        traceback.print_exc()

        return JsonResponse({
        'success': False,
        'reply': 'Groq Error: ' + str(e)
    }, status=500)
