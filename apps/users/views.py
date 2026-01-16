from django.shortcuts import render, redirect
from django.contrib.auth import login
from django.views.generic import View
from .forms import StudentRegisterForm, StudentLoginForm
from apps.learning.models import ExamSubmission
class LandingPageView(View):
    template_name = 'pages/landing.html'

    def get(self, request):
        if request.user.is_authenticated:
            return redirect('dashboard')
        
        return render(request, self.template_name, {
            'login_form': StudentLoginForm(),
            'register_form': StudentRegisterForm()
        })

    def post(self, request):
        if 'btn_register' in request.POST:
            reg_form = StudentRegisterForm(request.POST)
            if reg_form.is_valid():
                user = reg_form.save()
                login(request, user)
                return redirect('dashboard')
            
            return render(request, self.template_name, {
                'login_form': StudentLoginForm(),
                'register_form': reg_form,
                'show_register': True  
            })

        else:
            login_form = StudentLoginForm(data=request.POST)
            if login_form.is_valid():
                user = login_form.get_user()
                login(request, user)
                return redirect('dashboard')
            
            return render(request, self.template_name, {
                'login_form': login_form,
                'register_form': StudentRegisterForm(),
                'show_register': False 
            })

# --- CẬP NHẬT HÀM DASHBOARD ---
def dashboard_view(request):
    user = request.user
    
    # 1. Lấy thông tin bài thi gần nhất của user
    submission = ExamSubmission.objects.filter(user=user).last()
    
    # 2. Tính toán thống kê (cho sidebar)
    completed_count = 1 if (submission and submission.is_completed) else 0
    progress_count = 0 # Tạm thời để 0
    
    context = {
        'submission': submission,
        'completed_count': completed_count,
        'progress_count': progress_count
    }
    
    return render(request, 'pages/dashboard/home.html', context)