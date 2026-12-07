from django.urls import path
from apps.content_generator.views import ContentDraftDetailView, ContentDraftListGenerateView

urlpatterns = [
    path("", ContentDraftListGenerateView.as_view(), name="content-generator"),
    path("<uuid:draft_id>/", ContentDraftDetailView.as_view(), name="content-draft-detail"),
]
