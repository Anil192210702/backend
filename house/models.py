from django.db import models
from django.contrib.auth.models import User

# --- Table 1: User Profile ---
class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    full_name = models.CharField(max_length=200)
    phone_number = models.CharField(max_length=15)
    profile_image = models.TextField(null=True, blank=True) # Stores Base64 string

    def __str__(self):
        return self.full_name

# --- Table 2: OTP Codes ---
class PasswordResetOTP(models.Model):
    email = models.EmailField(unique=True)
    otp_code = models.CharField(max_length=6)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.email} - {self.otp_code}"