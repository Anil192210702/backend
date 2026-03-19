import os
import django
import sys

# Set up Django environment
sys.path.append(r'c:\Users\User\AndroidStudioProjects\homeapplication1')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'myproject.settings')
django.setup()

from django.contrib.auth.models import User

email = 'crazyanil118@gmail.com'
password_to_check = 'Anil@123'
user = User.objects.filter(email=email).first()

if user:
    print(f"USER_FOUND: {user.username}")
    match = user.check_password(password_to_check)
    print(f"PASSWORD_MATCH: {match}")
else:
    print("USER_NOT_FOUND")
