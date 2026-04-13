from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.utils import timezone
from datetime import timedelta
from django.db.models import Q

from .models import Challenge, UserChallengeProgress
from .serializers import ChallengeSerializer, UserChallengeProgressSerializer
from content.models import LearningModule, UserModuleProgress

def check_weekly_rollover(progress):
    """
    Checks if the last interaction was in a previous week.
    If so, finalizes status (if active) and resets weekly counters ONLY if it's a new cycle.
    """
    if not progress or not progress.last_interaction_at:
        return
        
    now = timezone.now()
    current_year, current_week, _ = now.isocalendar()
    last_year, last_week, _ = progress.last_interaction_at.isocalendar()
    
    # If the last interaction was not in the current week/year combo
    if (last_week != current_week or last_year != current_year):
        
        # 1. AUTO COMPLETE Logic:
        # If user had activity (>0 completions) in that previous week, mark as COMPLETED.
        has_activity = any([
            progress.completed_mon, progress.completed_tue, progress.completed_wed,
            progress.completed_thu, progress.completed_fri, progress.completed_sat, progress.completed_sun
        ])
        
        if has_activity and progress.status != 'COMPLETED':
            progress.status = 'COMPLETED'
            progress.completed_at = progress.last_interaction_at
        
        # 2. RESET Logic:
        # Only reset the counter if this challenge matches the CURRENT calendar week.
        # This implies it's a "New Cycle" (e.g., next year) and we want to start fresh.
        # If it's a past challenge, we KEEP the old count as a "high score" for history.
        
        # We need the challenge object. progress.challenge implies a DB hit if not selected related.
        # But usually challenge is fetched.
        challenge = progress.challenge
        
        target_week = challenge.calendar_week
        # Check against ISO calendar (handling year year rollover roughly)
        if target_week == current_week:
             progress.completed_mon = False
             progress.completed_tue = False
             progress.completed_wed = False
             progress.completed_thu = False
             progress.completed_fri = False
             progress.completed_sat = False
             progress.completed_sun = False

        progress.save()

class ChallengeViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = ChallengeSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return Challenge.objects.all().order_by('year', 'calendar_week')
    
    @action(detail=False, methods=['get'])
    def dashboard(self, request):
        user = request.user
        now = timezone.now()
        today = now.date()
        
        # 1. Check/Set Start Date based on Module Completion
        if not user.challenges_start_date:
            # Check if all required modules are completed
            required_modules_count = LearningModule.objects.filter(is_required=True).count()
            completed_modules_count = UserModuleProgress.objects.filter(
                user=user, 
                module__is_required=True, 
                completed_at__isnull=False
            ).count()

            if completed_modules_count >= required_modules_count and required_modules_count > 0:
                # All required modules completed! Unlock challenges.
                user.challenges_start_date = today
                user.save()
            else:
                # Locked layer
                return Response({
                    "is_locked": True,
                    "message": "Please complete all required modules to unlock challenges.",
                    "required": required_modules_count,
                    "completed": completed_modules_count
                })

        # 2. Calculate User's challenge progression
        user_start_date = user.challenges_start_date
        user_start_year, user_start_week, _ = user_start_date.isocalendar()

        current_year, current_week_number, _ = now.isocalendar()

        # 3. Fetch ALL relevant challenges for the user's timeline.
        # Include challenges for the current year, any generic (year=None) entries,
        # and also include challenges from the user's start year so a start date in
        # a previous year (e.g. Dec) still shows those modules.
        candidates = Challenge.objects.filter(
            Q(year=current_year) | Q(year__isnull=True) | Q(year=user_start_year)
        )

        def resolve_generic_year(ch_week: int):
            """
            Deterministically resolve a year for a generic (year-less) challenge
            by advancing from the user's start year until the (year, week) tuple
            falls on or after the user's start (inclusive). If the resolved year
            is after the current year/week, return None.
            """
            year = user_start_year
            # Advance year until (year, ch_week) is not before the user's start
            while (year, ch_week) < (user_start_year, user_start_week):
                year += 1

            # If that resolved (year, week) is within the user's window (<= now), return it
            if (year, ch_week) <= (current_year, current_week_number):
                return year
            return None
        
        # Group by week
        challenges_by_week = {}
        for c in candidates:
            if c.calendar_week not in challenges_by_week:
                challenges_by_week[c.calendar_week] = []
            challenges_by_week[c.calendar_week].append(c)
            
        final_challenge_list = []
        
        # Iterate through sorted weeks
        for week in sorted(challenges_by_week.keys()):
            week_candidates = challenges_by_week[week]
            
            # Logic: Specific Year > Generic
            specific = [x for x in week_candidates if x.year == current_year]
            generics = [x for x in week_candidates if x.year is None]
            
            # If specific exists, use it. Otherwise generic.
            selected = specific if specific else generics
            final_challenge_list.extend(selected)
        
        progress_map = {p.challenge_id: p for p in UserChallengeProgress.objects.filter(user=user)}

        # Auto-create missing progress records for any challenges that fall
        # within the user's active timeline: from their start date up to the current week.
        # This ensures users who started in a previous year (e.g., December) get progress
        # rows for those December weeks even if they had no prior record.
        for challenge in final_challenge_list:
            if challenge.id in progress_map:
                continue

            challenge_week = challenge.calendar_week
            if challenge.year is not None:
                candidate_year = challenge.year
            else:
                candidate_year = resolve_generic_year(challenge_week)

            # If we could resolve a concrete year for this generic challenge,
            # or the challenge already has a year assigned, check if it falls
            # within the user's active window and create progress.
            if candidate_year is None:
                continue

            if (candidate_year, challenge_week) >= (user_start_year, user_start_week) and (candidate_year, challenge_week) <= (current_year, current_week_number):
                new_prog = UserChallengeProgress.objects.create(user=user, challenge=challenge)
                progress_map[new_prog.challenge_id] = new_prog

        challenge_list_data = []

        for challenge in final_challenge_list:
            prog = progress_map.get(challenge.id)
            
            if prog:
                check_weekly_rollover(prog)
            
            # Serialize
            serializer = ChallengeSerializer(challenge, context={'request': request})
            data = serializer.data
            
            # Add user_progress and determine status
            if prog:
                data['user_progress'] = UserChallengeProgressSerializer(prog).data
                data['status'] = prog.status
            else:
                data['user_progress'] = None
                challenge_week = challenge.calendar_week
                # Resolve a concrete year for the challenge. For year-less entries,
                # try to map them into a year that falls within the user's timeline.
                if challenge.year is not None:
                    candidate_year = challenge.year
                else:
                    candidate_year = resolve_generic_year(challenge_week)

                # If we couldn't resolve a year for this generic challenge, treat
                # it as a future/locked item for now.
                if candidate_year is None:
                    data['status'] = 'LOCKED'
                else:
                    # Compare (year, week) tuples to handle year rollovers correctly.
                    if (candidate_year, challenge_week) < (user_start_year, user_start_week):
                        data['status'] = 'LOCKED'  # Challenge is from before the user started.
                    elif (candidate_year, challenge_week) <= (current_year, current_week_number):
                        data['status'] = 'AVAILABLE'  # Challenge is in the user's available window.
                    else:
                        data['status'] = 'LOCKED'  # Future challenge.
            
            challenge_list_data.append(data)

        return Response({
            "is_locked": False,
            "current_week": current_week_number,
            "start_date": user.challenges_start_date,
            "challenges": challenge_list_data
        })

class UserChallengeProgressViewSet(viewsets.ModelViewSet):
    serializer_class = UserChallengeProgressSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return UserChallengeProgress.objects.filter(user=self.request.user)
    
    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    @action(detail=True, methods=['post'])
    def complete(self, request, pk=None):
        """
        Marks today as completed for this challenge.
        Updates appropriate boolean field.
        Accepts 'day_index' from client (0=Mon, 6=Sun) for timezone accuracy.
        """
        progress = self.get_object()
        
        check_weekly_rollover(progress)

        # Use client-provided day_index if available, otherwise fallback to server time
        client_day = request.data.get('day_index')
        if client_day is not None:
            try:
                current_day_index = int(client_day)
                if current_day_index < 0 or current_day_index > 6:
                    current_day_index = timezone.localtime(timezone.now()).weekday()
            except (ValueError, TypeError):
                current_day_index = timezone.localtime(timezone.now()).weekday()
        else:
            current_day_index = timezone.localtime(timezone.now()).weekday() # 0=Mon, 6=Sun
        
        # Map index to field name
        day_fields = [
            'completed_mon', 'completed_tue', 'completed_wed',
            'completed_thu', 'completed_fri', 'completed_sat', 'completed_sun'
        ]
        
        field_name = day_fields[current_day_index]
        
        # Check if already done
        if not getattr(progress, field_name):
            setattr(progress, field_name, True)
            progress.last_interaction_at = timezone.now()
            
            if progress.status != 'COMPLETED':
                progress.status = 'IN_PROGRESS'
                
            progress.save()
            
            serializer = self.get_serializer(progress)
            return Response(serializer.data)
        else:
            # Always return the progress object so the frontend can sync its state
            serializer = self.get_serializer(progress)
            return Response(serializer.data)


