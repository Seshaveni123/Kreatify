from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.notifications.models import Notification
from common.permissions import IsWorkspaceMember


class NotificationListView(APIView):
    permission_classes = [IsWorkspaceMember]

    def get(self, request):
        items = Notification.objects.filter(workspace=request.active_workspace)[:30]
        return Response(
            {
                "results": [
                    {
                        "id": str(n.id),
                        "title": n.title,
                        "message": n.message,
                        "category": n.category,
                        "is_read": n.is_read,
                        "created_at": n.created_at,
                    }
                    for n in items
                ]
            }
        )


class NotificationMarkReadView(APIView):
    permission_classes = [IsWorkspaceMember]

    def post(self, request, notification_id):
        updated = Notification.objects.filter(id=notification_id, workspace=request.active_workspace).update(is_read=True)
        if not updated:
            return Response({"detail": "Notification not found."}, status=status.HTTP_404_NOT_FOUND)
        return Response({"is_read": True})
