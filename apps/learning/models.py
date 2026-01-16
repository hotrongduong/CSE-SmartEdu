from django.db import models
from django.conf import settings
import json

class Question(models.Model):
    FIELD_CHOICES = [
        ('GEN', 'Kiến thức máy tính (Hard)'),
        ('NET', 'Mạng máy tính (Hard)'),
        ('DB', 'Cơ sở dữ liệu (Hard)'),
        ('CODE', 'Lập trình & Thuật toán'),
    ]
    TYPE_CHOICES = [('MCQ', 'Trắc nghiệm'), ('CODE', 'Viết Code')]

    field = models.CharField(max_length=10, choices=FIELD_CHOICES, verbose_name="Lĩnh vực")
    q_type = models.CharField(max_length=10, choices=TYPE_CHOICES, default='MCQ')
    content = models.TextField(verbose_name="Đề bài")
    
    # --- TRẮC NGHIỆM (MCQ) ---
    option_a = models.TextField(blank=True, null=True)
    option_b = models.TextField(blank=True, null=True)
    option_c = models.TextField(blank=True, null=True)
    option_d = models.TextField(blank=True, null=True)
    correct_option = models.CharField(
        max_length=1, 
        choices=[('A','A'), ('B','B'), ('C','C'), ('D','D')], 
        blank=True, null=True
    )

    # --- CODE (ADVANCED) ---
    # Lưu danh sách test case dạng JSON string
    # Cấu trúc: [{"input": "5", "output": "25"}, {"input": "10", "output": "100"}]
    test_cases = models.TextField(blank=True, null=True, help_text="JSON list các test case")
    
    # Gợi ý thư viện cần dùng (VD: math, re, datetime)
    allowed_libs = models.CharField(max_length=200, blank=True, null=True, help_text="Thư viện cho phép (phân cách dấu phẩy)")

    def get_test_cases(self):
        if self.test_cases:
            return json.loads(self.test_cases)
        return []

    def __str__(self):
        return f"[{self.field}] {self.content[:50]}"

class ExamSubmission(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    start_time = models.DateTimeField(auto_now_add=True)
    score = models.FloatField(default=0.0)      # Điểm tổng (hệ 10)
    is_completed = models.BooleanField(default=False)
    
    score_gen = models.FloatField(default=0.0) 
    score_net = models.FloatField(default=0.0)  
    score_db = models.FloatField(default=0.0)  
    score_code = models.FloatField(default=0.0) 

class ProctoringLog(models.Model):
    submission = models.ForeignKey(ExamSubmission, on_delete=models.CASCADE)
    timestamp = models.DateTimeField(auto_now_add=True)
    violation_type = models.CharField(max_length=50)
    image_evidence = models.TextField()