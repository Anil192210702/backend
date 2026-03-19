import os
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'myproject.settings')
django.setup()

from django.contrib.auth.models import User
from construction.models import Project

try:
    user = User.objects.get(email='wizard22@gmail.com')
    print(f"User Found: ID={user.id}, Username={user.username}")
    
    projects = Project.objects.filter(user_id=user.id)
    print(f"Construction Projects count: {projects.count()}")
    for p in projects:
        print(f"  - ID: {p.id}, City: {p.city}, Cost: {p.optimized_total_cost}")

    # Check for interior estimates
    from interior.models import CeilingEstimate
    estimates = CeilingEstimate.objects.filter(user_id=user.id)
    print(f"Interior Estimates count: {estimates.count()}")
    for e in estimates:
        print(f"  - ID: {e.id}, Type: {e.work_type}, Cost: {e.total_cost}")
    
except User.DoesNotExist:
    print("User wizard22@gmail.com not found")
except Exception as e:
    print(f"Error: {e}")
