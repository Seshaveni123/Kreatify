from django.urls import path
from apps.accounts.views import (
    ForgotPasswordView,
    LoginView,
    LogoutView,
    MFASetupView,
    ProfileView,
    RefreshTokenView,
    RegisterView,
    ResetPasswordView,
    SessionListView,
    SessionRevokeView,
    VerifyEmailView,
)

urlpatterns = [
    path("register/", RegisterView.as_view(), name="auth-register"),
    path("login/", LoginView.as_view(), name="auth-login"),
    path("refresh/", RefreshTokenView.as_view(), name="auth-refresh"),
    path("logout/", LogoutView.as_view(), name="auth-logout"),
    path("verify-email/", VerifyEmailView.as_view(), name="auth-verify-email"),
    path("forgot-password/", ForgotPasswordView.as_view(), name="auth-forgot-password"),
    path("reset-password/", ResetPasswordView.as_view(), name="auth-reset-password"),
    path("profile/", ProfileView.as_view(), name="auth-profile"),
    path("mfa/", MFASetupView.as_view(), name="auth-mfa"),
    path("sessions/", SessionListView.as_view(), name="auth-sessions"),
    path("sessions/<uuid:session_id>/revoke/", SessionRevokeView.as_view(), name="auth-session-revoke"),
]
