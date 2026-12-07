import base64
import hashlib
import hmac
import os
import struct
import time
from datetime import timedelta
from django.conf import settings
from django.core.mail import send_mail
from django.db import transaction
from django.utils import timezone
from django.utils.text import slugify
from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.authentication import decode_jwt, generate_token_pair
from apps.accounts.models import (
    EmailVerificationToken,
    PasswordResetToken,
    RefreshTokenSession,
    User,
    UserRole,
)
from apps.accounts.serializers import (
    LoginSerializer,
    RegisterSerializer,
    SessionSerializer,
    UserSerializer,
)
from apps.audit.models import record_audit_event
from apps.workspaces.models import Workspace, WorkspaceMembership
from common.encryption import decrypt_value, encrypt_value


def _verify_totp(secret_b32: str, code: str, window: int = 1) -> bool:
    if not secret_b32 or not code or not code.isdigit():
        return False
    key = base64.b32decode(secret_b32.upper())
    counter = int(time.time()) // 30
    for offset in range(-window, window + 1):
        msg = struct.pack(">Q", counter + offset)
        digest = hmac.new(key, msg, hashlib.sha1).digest()
        pos = digest[-1] & 0x0F
        truncated = struct.unpack(">I", digest[pos : pos + 4])[0] & 0x7FFFFFFF
        otp = f"{truncated % 1000000:06d}"
        if hmac.compare_digest(otp, code):
            return True
    return False


def _serialize_user_workspaces(user: User):
    memberships = (
        WorkspaceMembership.objects.select_related("workspace")
        .filter(user=user, is_active=True)
        .order_by("created_at")
    )
    return [
        {
            "id": str(m.workspace.id),
            "name": m.workspace.name,
            "slug": m.workspace.slug,
            "workspace_type": m.workspace.workspace_type,
            "currency": m.workspace.currency,
            "industry": m.workspace.industry,
            "role": m.role,
        }
        for m in memberships
    ]


class RegisterView(APIView):
    permission_classes = [permissions.AllowAny]
    throttle_scope = "auth_sensitive"

    @transaction.atomic
    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        # Prevent self-assigning platform_admin on public signup
        role = data["role"]
        if role == UserRole.PLATFORM_ADMIN:
            role = UserRole.CREATOR

        user = User.objects.create_user(
            email=data["email"],
            password=data["password"],
            full_name=data["full_name"],
            role=role,
        )

        ws_name = data.get("workspace_name") or f"{user.full_name}'s Studio"
        ws_type = "agency" if role in (UserRole.AGENCY_OWNER, UserRole.AGENCY_MANAGER) else "creator"
        base_slug = slugify(ws_name)[:40] or "studio"
        slug = f"{base_slug}-{str(user.id)[:8]}"

        workspace = Workspace.objects.create(
            name=ws_name,
            slug=slug,
            workspace_type=ws_type,
            owner=user,
        )
        WorkspaceMembership.objects.create(workspace=workspace, user=user, role=role)

        ver_token = EmailVerificationToken.create_for_user(user)
        send_mail(
            subject="Verify your MusePilot email",
            message=f"Your MusePilot verification token is: {ver_token.token}",
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user.email],
            fail_silently=True,
        )

        tokens = generate_token_pair(user, request=request)
        record_audit_event("auth.register", "User", user.id, actor=user, workspace=workspace, request=request)

        payload = {
            "user": UserSerializer(user).data,
            "workspaces": _serialize_user_workspaces(user),
            "tokens": tokens,
        }
        if settings.DEBUG:
            payload["verification_token"] = ver_token.token
        return Response(payload, status=status.HTTP_201_CREATED)


class LoginView(APIView):
    permission_classes = [permissions.AllowAny]
    throttle_scope = "login"

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        email = serializer.validated_data["email"].strip().lower()
        password = serializer.validated_data["password"]
        device_name = serializer.validated_data.get("device_name", "Web Browser")
        otp_code = serializer.validated_data.get("otp_code", "")

        user = User.objects.filter(email=email).first()
        if not user:
            return Response({"detail": "Invalid email or password."}, status=status.HTTP_401_UNAUTHORIZED)

        if user.is_locked():
            return Response(
                {"detail": "Account temporarily locked due to repeated failed attempts. Try again later."},
                status=status.HTTP_429_TOO_MANY_REQUESTS,
            )

        if not user.check_password(password) or not user.is_active:
            user.failed_login_attempts += 1
            if user.failed_login_attempts >= 5:
                user.locked_until = timezone.now() + timedelta(minutes=15)
            user.save(update_fields=["failed_login_attempts", "locked_until"])
            return Response({"detail": "Invalid email or password."}, status=status.HTTP_401_UNAUTHORIZED)

        if user.mfa_enabled:
            secret = decrypt_value(user.mfa_secret_encrypted)
            if not otp_code:
                return Response({"detail": "MFA code required.", "mfa_required": True}, status=status.HTTP_403_FORBIDDEN)
            if not _verify_totp(secret, otp_code):
                return Response({"detail": "Invalid MFA code."}, status=status.HTTP_401_UNAUTHORIZED)

        user.failed_login_attempts = 0
        user.locked_until = None
        user.last_login = timezone.now()
        user.save(update_fields=["failed_login_attempts", "locked_until", "last_login"])

        tokens = generate_token_pair(user, request=request, device_name=device_name)
        record_audit_event("auth.login", "User", user.id, actor=user, request=request)
        return Response(
            {
                "user": UserSerializer(user).data,
                "workspaces": _serialize_user_workspaces(user),
                "tokens": tokens,
            }
        )


class RefreshTokenView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        raw_refresh = request.data.get("refresh")
        if not raw_refresh:
            return Response({"detail": "Refresh token is required."}, status=status.HTTP_400_BAD_REQUEST)

        payload = decode_jwt(raw_refresh, expected_type="refresh")
        session = RefreshTokenSession.objects.select_related("user").filter(jti=payload["jti"]).first()
        if not session or session.is_revoked or session.expires_at <= timezone.now():
            return Response({"detail": "Refresh token is revoked or expired."}, status=status.HTTP_401_UNAUTHORIZED)

        # Rotate refresh token: revoke old session and issue a new pair
        session.is_revoked = True
        session.save(update_fields=["is_revoked"])

        tokens = generate_token_pair(session.user, request=request, device_name=session.device_name)
        return Response({"tokens": tokens})


class LogoutView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        raw_refresh = request.data.get("refresh")
        if raw_refresh:
            try:
                payload = decode_jwt(raw_refresh, expected_type="refresh")
                RefreshTokenSession.objects.filter(jti=payload["jti"], user=request.user).update(is_revoked=True)
            except Exception:
                pass
        else:
            RefreshTokenSession.objects.filter(user=request.user, is_revoked=False).update(is_revoked=True)
        record_audit_event("auth.logout", "User", request.user.id, actor=request.user, request=request)
        return Response({"detail": "Logged out successfully."})


class VerifyEmailView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        token_str = request.data.get("token", "")
        token_obj = EmailVerificationToken.objects.select_related("user").filter(
            token=token_str, used_at__isnull=True
        ).first()
        if not token_obj or token_obj.expires_at <= timezone.now():
            return Response({"detail": "Invalid or expired verification token."}, status=status.HTTP_400_BAD_REQUEST)

        token_obj.used_at = timezone.now()
        token_obj.save(update_fields=["used_at"])
        token_obj.user.is_email_verified = True
        token_obj.user.save(update_fields=["is_email_verified"])
        return Response({"detail": "Email verified successfully."})


class ForgotPasswordView(APIView):
    permission_classes = [permissions.AllowAny]
    throttle_scope = "auth_sensitive"

    def post(self, request):
        email = (request.data.get("email") or "").strip().lower()
        user = User.objects.filter(email=email, is_active=True).first()
        resp = {"detail": "If an account exists for that email, a password reset link has been sent."}
        if user:
            reset_token = PasswordResetToken.create_for_user(user)
            send_mail(
                subject="Reset your MusePilot password",
                message=f"Use this token to reset your password (valid 1 hour): {reset_token.token}",
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[user.email],
                fail_silently=True,
            )
            if settings.DEBUG:
                resp["reset_token"] = reset_token.token
        return Response(resp)


class ResetPasswordView(APIView):
    permission_classes = [permissions.AllowAny]
    throttle_scope = "auth_sensitive"

    def post(self, request):
        token_str = request.data.get("token", "")
        new_password = request.data.get("password", "")
        if len(new_password) < 8:
            return Response({"detail": "Password must be at least 8 characters."}, status=status.HTTP_400_BAD_REQUEST)

        token_obj = PasswordResetToken.objects.select_related("user").filter(
            token=token_str, used_at__isnull=True
        ).first()
        if not token_obj or token_obj.expires_at <= timezone.now():
            return Response({"detail": "Invalid or expired reset token."}, status=status.HTTP_400_BAD_REQUEST)

        user = token_obj.user
        user.set_password(new_password)
        user.failed_login_attempts = 0
        user.locked_until = None
        user.save(update_fields=["password", "failed_login_attempts", "locked_until"])

        token_obj.used_at = timezone.now()
        token_obj.save(update_fields=["used_at"])
        RefreshTokenSession.objects.filter(user=user, is_revoked=False).update(is_revoked=True)
        return Response({"detail": "Password reset successfully. Please log in."})


class ProfileView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        return Response(
            {
                "user": UserSerializer(request.user).data,
                "workspaces": _serialize_user_workspaces(request.user),
            }
        )

    def patch(self, request):
        serializer = UserSerializer(request.user, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response({"user": serializer.data})


class MFASetupView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        action = request.data.get("action", "setup")
        if action == "setup":
            secret = base64.b32encode(os.urandom(20)).decode("utf-8").rstrip("=")
            request.user.mfa_secret_encrypted = encrypt_value(secret)
            request.user.save(update_fields=["mfa_secret_encrypted"])
            otpauth = f"otpauth://totp/MusePilot:{request.user.email}?secret={secret}&issuer=MusePilot"
            return Response({"secret": secret, "otpauth_url": otpauth})
        elif action == "enable":
            code = request.data.get("code", "")
            secret = decrypt_value(request.user.mfa_secret_encrypted)
            if not _verify_totp(secret, code):
                return Response({"detail": "Invalid verification code."}, status=status.HTTP_400_BAD_REQUEST)
            request.user.mfa_enabled = True
            request.user.save(update_fields=["mfa_enabled"])
            return Response({"mfa_enabled": True})
        elif action == "disable":
            request.user.mfa_enabled = False
            request.user.mfa_secret_encrypted = ""
            request.user.save(update_fields=["mfa_enabled", "mfa_secret_encrypted"])
            return Response({"mfa_enabled": False})
        return Response({"detail": "Unsupported action."}, status=status.HTTP_400_BAD_REQUEST)


class SessionListView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        sessions = RefreshTokenSession.objects.filter(user=request.user).order_by("-last_used_at")[:20]
        return Response({"results": SessionSerializer(sessions, many=True).data})


class SessionRevokeView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, session_id):
        updated = RefreshTokenSession.objects.filter(id=session_id, user=request.user).update(is_revoked=True)
        if not updated:
            return Response({"detail": "Session not found."}, status=status.HTTP_404_NOT_FOUND)
        return Response({"detail": "Session revoked."})
