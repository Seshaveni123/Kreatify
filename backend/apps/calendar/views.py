from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.calendar.models import ContentCalendarItem
from common.permissions import IsWorkspaceWriteAllowed


class CalendarListCreateView(APIView):
    permission_classes = [IsWorkspaceWriteAllowed]

    def get(self, request):
        items = ContentCalendarItem.objects.filter(workspace=request.active_workspace)
        status_filter = request.query_params.get("status")
        if status_filter:
            items = items.filter(status=status_filter)
        return Response(
            {
                "results": [
                    {
                        "id": str(i.id),
                        "title": i.title,
                        "content_format": i.content_format,
                        "status": i.status,
                        "scheduled_for": i.scheduled_for.isoformat(),
                        "campaign_name": i.campaign_name,
                        "notes": i.notes,
                        "reminder_enabled": i.reminder_enabled,
                    }
                    for i in items
                ]
            }
        )

    def post(self, request):
        title = (request.data.get("title") or "").strip()
        scheduled_for = request.data.get("scheduled_for")
        if not title or not scheduled_for:
            return Response({"detail": "Title and scheduled_for date are required."}, status=status.HTTP_400_BAD_REQUEST)
        item = ContentCalendarItem.objects.create(
            workspace=request.active_workspace,
            title=title,
            content_format=request.data.get("content_format", "REEL"),
            status=request.data.get("status", "idea"),
            scheduled_for=scheduled_for,
            campaign_name=request.data.get("campaign_name", ""),
            notes=request.data.get("notes", ""),
            reminder_enabled=bool(request.data.get("reminder_enabled", True)),
        )
        return Response(
            {
                "id": str(item.id),
                "title": item.title,
                "status": item.status,
                "scheduled_for": item.scheduled_for.isoformat(),
            },
            status=status.HTTP_201_CREATED,
        )


class CalendarDetailView(APIView):
    permission_classes = [IsWorkspaceWriteAllowed]

    def patch(self, request, item_id):
        item = ContentCalendarItem.objects.filter(id=item_id, workspace=request.active_workspace).first()
        if not item:
            return Response({"detail": "Calendar item not found."}, status=status.HTTP_404_NOT_FOUND)
        for field in ("title", "content_format", "status", "scheduled_for", "campaign_name", "notes", "reminder_enabled"):
            if field in request.data:
                setattr(item, field, request.data[field])
        item.save()
        return Response({"id": str(item.id), "status": item.status, "scheduled_for": item.scheduled_for.isoformat()})

    def delete(self, request, item_id):
        deleted, _ = ContentCalendarItem.objects.filter(id=item_id, workspace=request.active_workspace).delete()
        if not deleted:
            return Response({"detail": "Calendar item not found."}, status=status.HTTP_404_NOT_FOUND)
        return Response(status=status.HTTP_204_NO_CONTENT)
