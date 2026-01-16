from django.contrib import admin
from django.urls import path, include
from apps.users.views import LandingPageView

urlpatterns = [
    path('admin/', admin.site.urls),
    
    path('', LandingPageView.as_view(), name='landing'),
    path('', include('apps.users.urls')),
    
    path('exam/', include('apps.learning.urls')), 
]