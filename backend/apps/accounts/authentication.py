import uuid
from datetime import datetime, timezone as dt_timezone
import jwt
from django.conf import settings
from django.utils import timezone
from rest_framework import authentication, exceptions
from apps.accounts.models import RefreshTokenSession, User


def generate_token_pair(user: User, request=None, device_name: str = "Web Browser"):
    now = timezone.now()
    access_exp = now + settings.JWT_ACCESS_LIFETIME
    refresh_exp = now + settings.JWT_REFRESH_LIFETIME
    refresh_jti = uuid.uuid4().hex

    access_payload = {
        "sub": str(user.id),
        "email": user.email,
        "role": user.role,
        "type": "access",
        "jti": uuid.uuid4().hex,
        "iat": int(now.timestamp()),
        "exp": int(access_exp.timestamp()),
    }
    refresh_payload = {
        "sub": str(user.id),
        "type": "refresh",
        "jti": refresh_jti,
        "iat": int(now.timestamp()),
        "exp": int(refresh_exp.timestamp()),
    }

    access_token = jwt.encode(access_payload, settings.SECRET_KEY, algorithm=settings.JWT_ALGORITHM)
    refresh_token = jwt.encode(refresh_payload, settings.SECRET_KEY, algorithm=settings.JWT_ALGORITHM)

    ip = None
    ua = ""
    if request is not None:
        xff = request.META.get("HTTP_X_FORWARDED_FOR")
        ip = xff.split(",")[0].strip() if xff else request.META.get("REMOTE_ADDR")
        ua = (request.META.get("HTTP_USER_AGENT") or "")[:255]

    RefreshTokenSession.objects.create(
        user=user,
        jti=refresh_jti,
        device_name=device_name[:120],
        ip_address=ip,
        user_agent=ua,
        expires_at=refresh_exp,
    )

    return {
        "access": access_token,
        "refresh": refresh_token,
        "expires_in": int(settings.JWT_ACCESS_LIFETIME.total_seconds()),
    }


def decode_jwt(token: str, expected_type: str = "access"):
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.JWT_ALGORITHM])
    except jwt.ExpiredSignatureError:
        raise exceptions.AuthenticationFailed("Token has expired.")
    except jwt.InvalidTokenError:
        raise exceptions.AuthenticationFailed("Invalid authentication token.")

    if payload.get("type") != expected_type:
        raise exceptions.AuthenticationFailed(f"Invalid token type; expected {expected_type}.")
    return payload


class JWTAuthentication(authentication.BaseAuthentication):
    keyword = "Bearer"

    def authenticate(self, request):
        auth_header = authentication.get_authorization_header(request).decode("utf-8")
        if not auth_header:
            return None

        parts = auth_header.split()
        if len(parts) != 2 or parts[0] != self.keyword:
            return None

        payload = decode_jwt(parts[1], expected_type="access")
        try:
            user = User.objects.get(id=payload["sub"], is_active=True)
        except User.DoesNotExist:
            raise exceptions.AuthenticationFailed("User not found or inactive.")

        return (user, payload)
