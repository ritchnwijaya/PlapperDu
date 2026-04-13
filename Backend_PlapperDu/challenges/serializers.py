from rest_framework import serializers
from .models import Challenge, UserChallengeProgress
from content.models import ModuleCompletion
from .models import STATUS_CHOICES

class ChallengeSerializer(serializers.ModelSerializer):
    """
    Serializer for challenges.
    Includes module information and user's completion status.
    """
    
    connected_module_title_de = serializers.SerializerMethodField()
    connected_module_title_en = serializers.SerializerMethodField()
    
    # Will be populated in the view with user's progress
    is_completed_by_user = serializers.SerializerMethodField()
    is_available = serializers.SerializerMethodField()
    
    class Meta:
        model = Challenge
        fields = [
            'id', 
            'title_de', 'title_en', 
            'description_de', 'description_en',
            'calendar_week', 'year', 
            'instructions_de', 'instructions_en',
            'icon',
            'tips_de', 'tips_en',
            'is_completed_by_user', 'is_available', 
            'connected_module', 'connected_module_title_de', 'connected_module_title_en'
        ]
        read_only_fields = ['id', 'connected_module_title_de', 'connected_module_title_en', 'is_completed_by_user']

    def get_connected_module_title_de(self, obj):
        return obj.connected_module.title_de if obj.connected_module else None

    def get_connected_module_title_en(self, obj):
        return obj.connected_module.title_en if obj.connected_module else None
    
    def get_is_completed_by_user(self, obj):
        """Check if the current user has completed this exercise (status='COMPLETED')"""
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return obj.user_completions.filter(
                user=request.user,
                status='COMPLETED'
            ).exists()
        return False
    
    def get_is_available(self, obj):
        """
        Determine if the challenge is available/unlocked for the user.
        Rules:
        1. User must have a challenges_start_date (Global unlock).
        2. Time Logic: Challenge Week must be within [Start Week ... Current Week] cycle.
           - Future weeks are Locked.
           - Past weeks (before start) are Locked (until cycle wraps).
        3. Prerequisite: If connected_module exists, it must be completed.
        """
        from datetime import timedelta
        from django.utils import timezone
        
        request = self.context.get('request')
        user = request.user if request and request.user.is_authenticated else None
        
        if not user:
            return False

        # 1. Check Global Start Date
        if not user.challenges_start_date:
            return False

        start_date = user.challenges_start_date
        today = timezone.now().date()
        
        # If for some reason start_date is in future (time travel?), it's locked
        if start_date > today:
            return False

        # 2. Check Time Logic (Cyclical Availability)
        # We generate the set of "valid/unlocked" week numbers based on the user's timeline.
        # This handles the "End of Cycle" logic automatically.
        # e.g. Start KW 50, Current KW 2 -> Valid: {50, 51, 52, 1, 2}
        # e.g. Start KW 3, Current KW 5 -> Valid: {3, 4, 5}. KW 1 and KW 2 are locked.
        
        valid_weeks = set()
        
        # Efficiently iterate: We only care about the week numbers. 
        # ISO weeks are stable.
        
        current_iter_date = start_date
        
        # Iterate from start_date to today to collect all "active" weeks in the cycle
        while current_iter_date <= today:
            valid_weeks.add(current_iter_date.isocalendar()[1])
            # Advance 7 days
            current_iter_date += timedelta(days=7)
            
        # Add 'today' explicitly to ensure we don't miss the current partial week 
        valid_weeks.add(today.isocalendar()[1])
        
        if obj.calendar_week not in valid_weeks:
            return False

        # 3. Check Prerequisite Module
        if obj.connected_module:
            # Check if user has completed the connected module
            has_completed_module = ModuleCompletion.objects.filter(
                user=user, 
                module=obj.connected_module
            ).exists()
            
            if not has_completed_module:
                return False

        # If all checks pass
        return True


class UserChallengeProgressSerializer(serializers.ModelSerializer):
    """
    Serializer for tracking and submitting challenge progress.
    """
    
    challenge_title = serializers.CharField(source='challenge.title_en', read_only=True)

    status = serializers.ChoiceField(choices=STATUS_CHOICES, required=False)
    
    # Computed field for frontend compatibility
    weekly_completions = serializers.SerializerMethodField()
    completed_days = serializers.SerializerMethodField()
    
    class Meta:
        model = UserChallengeProgress
        fields = [
            'id', 'challenge', 'challenge_title', 'completed_at',
            'status',
            'weekly_completions', 'is_favorite', 'completed_days'
        ]
        read_only_fields = ['id', 'challenge_title', 'completed_at', 'weekly_completions', 'completed_days']

    def get_weekly_completions(self, obj):
        days = [
            obj.completed_mon, obj.completed_tue, obj.completed_wed,
            obj.completed_thu, obj.completed_fri, obj.completed_sat, obj.completed_sun
        ]
        return sum(1 for d in days if d)

    def get_completed_days(self, obj):
        # Convert booleans back to list of indices [0, 1, 2...]
        days = []
        if obj.completed_mon: days.append(0)
        if obj.completed_tue: days.append(1)
        if obj.completed_wed: days.append(2)
        if obj.completed_thu: days.append(3)
        if obj.completed_fri: days.append(4)
        if obj.completed_sat: days.append(5)
        if obj.completed_sun: days.append(6)
        return days

    def create(self, validated_data):
        """
        Create or update progress for a user and challenge.
        """
        from django.utils import timezone
        
        user = self.context['request'].user
        challenge = validated_data.get('challenge')
        
        # Get or create the progress record
        progress, created = UserChallengeProgress.objects.get_or_create(
            user=user,
            challenge=challenge,
            defaults=validated_data
        )
        
        if not created:
            # Update existing record
            for key, value in validated_data.items():
                setattr(progress, key, value)
        
        # Set completed_at timestamp if marking as completed
        # Set completed_at timestamp if status is COMPLETED
        if validated_data.get('status') == 'COMPLETED' and not progress.completed_at:
            progress.completed_at = timezone.now()
        
        progress.save()
        return progress


class ChallengePathSerializer(serializers.Serializer):
    """
    Serializer for the complete challenge path overview.
    Returns weekly tasks and extras organized for Duolingo-style display.
    """
    
    weekly_challenges = ChallengeSerializer(many=True, read_only=True)
    extra_challenges = ChallengeSerializer(many=True, read_only=True)
    total_challenges = serializers.IntegerField(read_only=True)
    completed_challenges = serializers.IntegerField(read_only=True)
    completion_percentage = serializers.FloatField(read_only=True)


