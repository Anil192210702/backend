from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Profile

class RegisterSerializer(serializers.ModelSerializer):
    full_name = serializers.CharField(required=True, write_only=True)
    phone_number = serializers.CharField(required=True, write_only=True)
    email = serializers.EmailField(required=True)
    password = serializers.CharField(write_only=True, required=True)

    class Meta:
        model = User
        fields = ['full_name', 'email', 'phone_number', 'password']

    def validate_email(self, value):
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError("This email is already registered.")
        return value

    def create(self, validated_data):
        # 1. Split the Full Name into First and Last Name
        full_name_input = validated_data['full_name']
        
        if " " in full_name_input:
            # Split only at the first space (e.g. "Naveen Kumar" -> "Naveen", "Kumar")
            first_name, last_name = full_name_input.split(" ", 1)
        else:
            # If no space (e.g. "Naveen"), put everything in first_name
            first_name = full_name_input
            last_name = ""

        # 2. Create the User with the split names
        user = User.objects.create_user(
            username=validated_data['email'],
            email=validated_data['email'],
            password=validated_data['password'],
            first_name=first_name,  # Saves "Naveen"
            last_name=last_name     # Saves "Kumar"
        )

        # 3. Create the Profile (Save original full name here too for backup)
        Profile.objects.create(
            user=user,
            full_name=full_name_input,
            phone_number=validated_data['phone_number']
        )

        return user