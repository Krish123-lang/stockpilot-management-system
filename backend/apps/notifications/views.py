from drf_spectacular.utils import extend_schema
from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .selectors import notifications_for_user
from .serializers import NotificationPreferenceSerializer, NotificationSerializer
from .services import mark_read, notifications_for, preferences_for


class NotificationListView(generics.ListAPIView):
    serializer_class = NotificationSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            from .models import Notification

            return Notification.objects.none()
        return notifications_for(self.request.organization, self.request.user)


@extend_schema(request=None, responses={200: None})
class MarkNotificationReadView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        notification = mark_read(request.organization, request.user, pk)
        if notification is None:
            return Response(status=status.HTTP_404_NOT_FOUND)
        return Response({"status": "read"})


class NotificationPreferenceView(APIView):
    permission_classes = [IsAuthenticated]
    serializer_class = NotificationPreferenceSerializer

    @extend_schema(responses={200: NotificationPreferenceSerializer})
    def get(self, request):
        return Response(
            NotificationPreferenceSerializer(
                preferences_for(request.organization, request.user)
            ).data
        )

    @extend_schema(request=NotificationPreferenceSerializer)
    def patch(self, request):
        preference = preferences_for(request.organization, request.user)
        serializer = NotificationPreferenceSerializer(
            preference, data=request.data, partial=True
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)
