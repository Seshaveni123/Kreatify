from django.urls import path
from apps.social_media.views import (
    InstagramOAuthStartView,
    SocialAccountListConnectView,
    SocialAccountSyncView,
)

urlpatterns = [
    path("instagram/oauth-start/", InstagramOAuthStartView.as_view(), name="ig-oauth-start"),
    path("accounts/", SocialAccountListConnectView.as_view(), name="social-accounts"),
    path("accounts/<uuid:account_id>/sync/", SocialAccountSyncView.as_view(), name="social-account-sync"),
]
