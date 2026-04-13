from rest_framework import serializers
from .models import TutorialScreen, TutorialMessage

class TutorialMessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = TutorialMessage
        # Ensure 'image' and 'type' are included here too!
        fields = ['id', 'content', 'content_en', 'type', 'image', 'order', 'delay_ms']

class TutorialScreenSerializer(serializers.ModelSerializer):
    messages = TutorialMessageSerializer(many=True, read_only=True)

    class Meta:
        model = TutorialScreen
        fields = ['id', 'title', 'order','group', 'route_path', 'target_element_id', 'action_hint', 'action_hint_en', 'header_icon', 'hint_emoji', 'messages']

