from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers
from apps.accounts.models import RefreshTokenSession, User, UserRole


class RegisterSerializer(serializers.Serializer):
    email = serializers.EmailField()
    full_name = serializers.CharField(max_length=150)
    password = serializers.CharField(write_only=True, min_length=8)
    role = serializers.ChoiceField(choices=UserRole.choices, default=UserRole.CREATOR)
    workspace_name = serializers.CharField(max_length=150, required=False, allow_blank=True)

    def validate_email(self, value):
        email = value.strip().lower()
        if User.objects.filter(email=email).exists():
            raise serializers.ValidationError("An account with this email already exists.")
        return email

    def validate_password(self, value):
        validate_password(value)
        return value


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)
    device_name = serializers.CharField(max_length=120, required=False, default="Web Browser")
    otp_code = serializers.CharField(max_length=10, required=False, allow_blank=True)


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = [
            "id",
            "email",
            "full_name",
            "role",
            "phone",
            "avatar_url",
            "bio",
            "is_email_verified",
            "mfa_enabled",
            "created_at",
        ]
        read_only_fields = ["id", "email", "is_email_verified", "created_at"]


class SessionSerializer(serializers.ModelSerializer):
    class Meta:
        model = RefreshTokenSession
        fields = ["id", "device_name", "ip_address", "is_revoked", "expires_at", "created_at", "last_used_at"]
