from django.urls import path
from apps.ai_assistant.views import AIAssistantChatView

urlpatterns = [
    path("chat/", AIAssistantChatView.as_view(), name="ai-assistant-chat"),
]
