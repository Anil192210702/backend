from django.urls import path
from . import views

urlpatterns = [
    # Auth Links
    path('register/', views.RegisterView.as_view(), name='register'),
    path('login/', views.login_user, name='login'),

    # Password Reset Links
    path('request-otp/', views.request_otp, name='request-otp'),
    path('verify-otp/', views.verify_otp, name='verify-otp'),
    path('reset-password/', views.reset_password, name='reset-password'),
    path('update-profile/', views.update_profile, name='update-profile'),
    path('get-profile/<int:user_id>/', views.get_profile, name='get-profile'),
]