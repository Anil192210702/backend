import os
import django
import sys

# Set up Django environment
sys.path.append(r'c:\Users\User\AndroidStudioProjects\homeapplication1')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'myproject.settings')
django.setup()

from django.contrib.auth.models import User

email = 'crazyanil118@gmail.com'
user = User.objects.filter(email=email).first()

if user:
    print(f"USER_FOUND: '{user.username}'")
    print(f"EMAIL_HEX: {user.email.encode('utf-8').hex()}")
    print(f"EMAIL_LEN: {len(user.email)}")
else:
    # Try case-insensitive search or contains
    user_any = User.objects.filter(email__icontains='crazyanil118').first()
    if user_any:
        print(f"USER_SIMILAR_FOUND: '{user_any.username}'")
        print(f"EMAIL_SIMILAR: '{user_any.email}'")
    else:
        print("USER_NOT_FOUND_AT_ALL")
