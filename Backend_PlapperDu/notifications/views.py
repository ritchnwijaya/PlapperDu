from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework import status, permissions
from .models import Notification
from .serializers import NotificationSerializer

class NotificationListView(APIView):
    permission_classes = [IsAuthenticated]

    # GET: Fetch all notifications for the logged-in user
    def get(self, request):
        notifications = Notification.objects.filter(user=request.user).order_by('-created_at')
        serializer = NotificationSerializer(notifications, many=True)
        return Response(serializer.data)

    # PATCH: Mark notifications as read when clicked
    def patch(self, request, pk=None):
        if pk:
            try:
                notification = Notification.objects.get(pk=pk, user=request.user)
                notification.is_read = True
                notification.save()
                return Response(NotificationSerializer(notification).data)
            except Notification.DoesNotExist:
                return Response({"error": "Not found"}, status=status.HTTP_404_NOT_FOUND)
        else:
            # Mark ALL as read (e.g., "Clear all" button)
            Notification.objects.filter(user=request.user, is_read=False).update(is_read=True)
            return Response({"message": "All marked as read"}, status=status.HTTP_200_OK)

class NotificationSettingsView(APIView):
    permission_classes = [IsAuthenticated]

    def patch(self, request):
        user = request.user
        lang = request.data.get('preferred_language')
        
        if lang in ['de', 'en']:
            user.preferred_language = lang
            
        weekly = request.data.get('weekly_reminders_enabled')
        task = request.data.get('task_reminders_enabled')
        daily = request.data.get('daily_shorts_enabled')
        if weekly is not None:
            user.weekly_reminders_enabled = weekly
        if task is not None:
            user.task_reminders_enabled = task
        if daily is not None:
            user.daily_shorts_enabled = daily
            
        user.save()
        return Response({"detail": "Notification settings updated."}, status=status.HTTP_200_OK)

