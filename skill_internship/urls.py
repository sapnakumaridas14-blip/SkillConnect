
from django.contrib import admin
from django.urls import path, include

from users.views import (
    home,
    register,
    user_login,
    user_logout,
    dashboard,
    profile
)

from internships.views import recommendations

from django.conf import settings
from django.conf.urls.static import static


urlpatterns = [
    path('admin/', admin.site.urls),

    path('', home, name='home'),

    path('register/', register, name='register'),

    path('login/', user_login, name='login'),

    path('logout/', user_logout, name='logout'),

    path('dashboard/', dashboard, name='dashboard'),

    path('profile/', profile, name='profile'),

    # Internship URLs
    path('internships/', include('internships.urls')),

    # Recommendations
    path('recommendations/', recommendations, name='recommendations'),

    # AI Chatbot
    path('chatbot/', include('chatbot.urls')),
]


if settings.DEBUG:
    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT
    )
