from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .models import CustomUser

class StudentRegisterForm(UserCreationForm):
    class Meta:
        model = CustomUser
        fields = ('student_id', 'full_name', 'email')
        widgets = {
            'student_id': forms.TextInput(attrs={
                'class': 'form-control', 
                'placeholder': 'VD: 2051061234'
            }),
            'full_name': forms.TextInput(attrs={
                'class': 'form-control', 
                'placeholder': 'Họ và tên đầy đủ'
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-control', 
                'placeholder': 'Email liên hệ'
            }),
        }

class StudentLoginForm(AuthenticationForm):
    username = forms.CharField(widget=forms.TextInput(attrs={
        'class': 'form-control',
        'placeholder': 'Nhập mã số sinh viên'
    }))
    password = forms.CharField(widget=forms.PasswordInput(attrs={
        'class': 'form-control',
        'placeholder': 'Nhập mật khẩu'
    }))