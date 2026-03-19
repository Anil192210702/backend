"""
URL configuration for myproject project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    # 1. Admin Panel (Only list this once!)
    path('admin/', admin.site.urls),
    
    # 2. House App (Login/Register/Home logic)
    path('api/', include('house.urls')), 
    
    # 3. Construction App (Location AI logic)
    path('api/construction/', include('construction.urls')),
    
    # 4. Interior App (Calculation & Grouping logic)
    path('api/interior/', include('interior.urls')), 
]