from django.urls import path
from apps.calendar.views import CalendarDetailView, CalendarListCreateView

urlpatterns = [
    path("", CalendarListCreateView.as_view(), name="calendar-list-create"),
    path("<uuid:item_id>/", CalendarDetailView.as_view(), name="calendar-detail"),
]
