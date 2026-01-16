from django.urls import path
from . import views

urlpatterns = [
    path('start/', views.start_exam, name='start_exam'),
    path('api/proctor/', views.api_proctoring, name='api_proctor'),
    path('submit/', views.submit_exam, name='submit_exam'),
]