from django.urls import path
from . import views

urlpatterns = [
    path('', views.internship_list, name='internship_list'),

    path(
        'save/<int:internship_id>/',
        views.toggle_saved_internship,
        name='toggle_saved_internship'
    ),

    path(
        'saved/',
        views.saved_internships,
        name='saved_internships'
    ),
]