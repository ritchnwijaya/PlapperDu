from django.urls import path
from notifications.views import NotificationSettingsView, NotificationListView

urlpatterns = [
    # This will be /api/v1/notifications/
    path('', NotificationListView.as_view(), name='notification-list'),
    
    # This will be /api/v1/notifications/<id>/
    path('<int:pk>/', NotificationListView.as_view(), name='notification-detail'),
    
    # This will be /api/v1/notifications/settings/
    path('settings/', NotificationSettingsView.as_view(), name='update-notifications'),
]

