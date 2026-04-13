from rest_framework import serializers
from .models import Notification, NotificationShort

class NotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        # Include fields your bell drawer needs
        fields = ['id', 'title', 'message', 'is_read', 'created_at']
        read_only_fields = ['id', 'created_at']

class NotificationShortSerializer(serializers.ModelSerializer):
    class Meta:
        model = NotificationShort
        fields = '__all__'

