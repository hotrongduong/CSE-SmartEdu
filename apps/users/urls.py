from django.urls import path
from django.contrib.auth.views import LogoutView
from .views import LandingPageView, dashboard_view

urlpatterns = [
    path('dashboard/', dashboard_view, name='dashboard'),
    
    path('register/', LandingPageView.as_view(), name='register'),
    
    path('login/', LandingPageView.as_view(), name='login'),
    
    path('logout/', LogoutView.as_view(next_page='landing'), name='logout'),
]