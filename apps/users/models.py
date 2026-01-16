from django.db import models
from django.contrib.auth.models import AbstractUser

class CustomUser(AbstractUser):
    username = None
    student_id = models.CharField(max_length=20, unique=True, verbose_name="Student ID")
    full_name = models.CharField(max_length=100, verbose_name="Full Name")
    email = models.EmailField(unique=True, blank=True, verbose_name="Email Address")

    has_completed_entry_test = models.BooleanField(default=False, verbose_name="Has Completed Entry Test")

    USERNAME_FIELD = 'student_id'
    REQUIRED_FIELDS = ['full_name']

    def __str__(self):
        return f"{self.full_name} ({self.student_id})"