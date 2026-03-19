from rest_framework import generics, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from django.contrib.auth.models import User
from django.contrib.auth import authenticate
from django.core.mail import send_mail
from django.conf import settings
import random
from .serializers import RegisterSerializer
from .models import PasswordResetOTP, Profile

# --- Registration View ---
class RegisterView(generics.CreateAPIView):
    queryset = User.objects.all()
    permission_classes = [AllowAny]
    serializer_class = RegisterSerializer

# --- Login View ---
@api_view(['POST'])
@permission_classes([AllowAny])
def login_user(request):
    # 1. Get the exact email and password sent from Android
    
    email = request.data.get('email')
    password = request.data.get('password')

    try:
        # 2. Look up the user explicitly by their EMAIL, ignoring the username field entirely
        user = User.objects.get(email__iexact=email)
        
        # 3. Check if the hashed password matches what they typed
        if user.check_password(password):
            # Get additional info from Profile safely
            profile = getattr(user, 'profile', None)
            phone_number = profile.phone_number if profile else ""
            profile_image = profile.profile_image if profile else None

            return Response({
                "message": "Login Successful",
                "user_id": user.id,
                "email": user.email,
                "full_name": f"{user.first_name} {user.last_name}".strip(),
                "phone_number": phone_number,
                "profile_image": profile_image
            }, status=status.HTTP_200_OK)
        else:
            # Password didn't match
            return Response({
                "error": "Invalid Email or Password"
            }, status=status.HTTP_400_BAD_REQUEST)
            
    except User.DoesNotExist:
        # Email wasn't found in the database
        return Response({
            "error": "Invalid Email or Password"
        }, status=status.HTTP_400_BAD_REQUEST)

# --- Forgot Password: Step 1 (Request OTP) ---
@api_view(['POST'])
@permission_classes([AllowAny])
def request_otp(request):
    email = request.data.get('email')
    
    # Check if user exists
    if not User.objects.filter(email=email).exists():
        return Response({"error": "User with this email does not exist"}, status=status.HTTP_404_NOT_FOUND)

    # Generate 6-digit OTP
    otp = str(random.randint(100000, 999999))
    
    # Save OTP to database (Create new or Update existing)
    PasswordResetOTP.objects.update_or_create(
        email=email, 
        defaults={'otp_code': otp}
    )

    # Send Email
    send_mail(
        'HomeBuild Planner - Password Reset OTP',
        f'Your verification code is: {otp}',
        settings.EMAIL_HOST_USER, 
        [email],
        fail_silently=False,
    )
    return Response({"message": "OTP sent to your email"})

# --- Forgot Password: Step 2 (Verify OTP) ---
@api_view(['POST'])
@permission_classes([AllowAny])
def verify_otp(request):
    email = request.data.get('email')
    otp_sent = request.data.get('otp_code')
    
    # Check if OTP matches
    otp_record = PasswordResetOTP.objects.filter(email=email, otp_code=otp_sent).first()
    
    if otp_record:
        return Response({"message": "OTP verified successfully"}, status=status.HTTP_200_OK)
    
    return Response({"error": "Invalid OTP code"}, status=status.HTTP_400_BAD_REQUEST)

# --- Forgot Password: Step 3 (Reset Password) ---
@api_view(['POST'])
@permission_classes([AllowAny])
def reset_password(request):
    email = request.data.get('email')
    new_password = request.data.get('new_password')
    confirm_password = request.data.get('confirm_password') # <--- Get the second password

    # 1. Check if passwords match
    if new_password != confirm_password:
        return Response({"error": "Passwords do not match"}, status=status.HTTP_400_BAD_REQUEST)

    try:
        user = User.objects.get(email=email)
        
        # 2. Update Password
        user.set_password(new_password)
        user.save()
        
        # 3. Clear OTP
        PasswordResetOTP.objects.filter(email=email).delete()
        
        return Response({"message": "Password updated successfully"}, status=status.HTTP_200_OK)
        
    except User.DoesNotExist:
        return Response({"error": "User not found"}, status=status.HTTP_404_NOT_FOUND)

@api_view(['GET'])
def get_profile(request, user_id):
    try:
        user = User.objects.get(id=user_id)
        profile = getattr(user, 'profile', None)
        return Response({
            "full_name": profile.full_name if profile else f"{user.first_name} {user.last_name}".strip(),
            "email": user.email,
            "phone_number": profile.phone_number if profile else "",
            "profile_image": profile.profile_image if profile else None
        }, status=status.HTTP_200_OK)
    except User.DoesNotExist:
        return Response({"error": "User not found"}, status=status.HTTP_404_NOT_FOUND)

@api_view(['POST'])
def update_profile(request):
    user_id = request.data.get('user_id')
    name = request.data.get('full_name')
    email = request.data.get('email')
    phone = request.data.get('phone_number')
    profile_image = request.data.get('profile_image') # Base64 string

    if not user_id:
        return Response({"error": "User ID is required"}, status=status.HTTP_400_BAD_REQUEST)

    try:
        user = User.objects.get(id=user_id)
        
        # 1. Update User model (email, first_name, last_name)
        if email:
            user.email = email
            user.username = email
        if name:
            if " " in name:
                parts = name.split(" ", 1)
                user.first_name = parts[0]
                user.last_name = parts[1]
            else:
                user.first_name = name
                user.last_name = ""
        user.save()

        # 2. Update Profile model
        profile, created = Profile.objects.get_or_create(user=user)
        if name:
            profile.full_name = name
        if phone:
            profile.phone_number = phone
        if profile_image:
            profile.profile_image = profile_image
        profile.save()

        return Response({
            "message": "Profile updated successfully",
            "full_name": profile.full_name,
            "email": user.email,
            "phone_number": profile.phone_number,
            "profile_image": profile.profile_image
        }, status=status.HTTP_200_OK)

    except User.DoesNotExist:
        return Response({"error": "User not found"}, status=status.HTTP_404_NOT_FOUND)