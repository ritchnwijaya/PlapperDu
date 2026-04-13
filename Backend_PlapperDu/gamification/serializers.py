from rest_framework import serializers
from .models import Milestone, MilestoneCategory

class MilestoneProgressSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField()
    category = serializers.CharField()
    level = serializers.IntegerField()
    title = serializers.CharField()
    description = serializers.CharField()
    current_value = serializers.IntegerField(read_only=True)
    target_value = serializers.IntegerField(read_only=True) # Explicitly include
    progress_percent = serializers.IntegerField(read_only=True)
    is_completed = serializers.BooleanField(read_only=True)
    is_locked = serializers.BooleanField(read_only=True) # If previous level not done

    class Meta:
        model = Milestone
        fields = [
            'id', 'category', 'level', 'title', 'description', 
            'icon', 'current_value', 'target_value', 
            'progress_percent', 'is_completed', 'is_locked'
        ]

