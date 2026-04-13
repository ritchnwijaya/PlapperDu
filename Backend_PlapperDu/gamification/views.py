from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.db.models import Count
from django.shortcuts import get_object_or_404
from rest_framework.exceptions import PermissionDenied
from datetime import date

from .models import Milestone, MilestoneCategory
from content.models import UserModuleProgress, UserStepProgress, LearningModule 
from assessments.models import SpokenWord, AssessmentHistory, WordCombination
from diary.models import DiaryEntry 
from challenges.models import UserChallengeProgress
from families.models import Membership
from children.models import Child

class MilestonesView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        
        # 1. Determine Child
        child = None
        requested_child_id = request.query_params.get('child_id')

        if requested_child_id:
            child = get_object_or_404(Child, pk=requested_child_id)
            if not Membership.objects.filter(user=user, family=child.family).exists():
                 raise PermissionDenied("No access.")
        else:
            if user.active_family_id:
                membership = Membership.objects.filter(user=user, family_id=user.active_family_id).first()
                if membership and membership.current_child:
                    child = membership.current_child
            if not child:
                child = Child.objects.filter(family__members=user).first()

        # 2. Permissions & Age
        can_edit_vocab = False
        can_do_tests = False
        can_add_diary = False
        child_age_months = 0

        if child:
            membership = Membership.objects.filter(user=user, family=child.family).first()
            if membership:
                can_edit_vocab = membership.has_perm('change_child')
                can_do_tests = membership.has_perm('add_assessmenthistory')
                can_add_diary = membership.has_perm('add_diaryentry')
            
            if child.birthdate:
                today = date.today()
                age_months = (today.year - child.birthdate.year) * 12 + today.month - child.birthdate.month
                child_age_months = max(0, age_months)

        # 3. Fetch Data
        vocab_count = 0
        sentence_count = 0
        diary_count = 0
        completed_tests = []
        
        if child:
            history_qs = AssessmentHistory.objects.filter(child=child)
            vocab_count = SpokenWord.objects.filter(assessment_id__in=history_qs.values('id')).values('word').distinct().count()
            sentence_count = WordCombination.objects.filter(assessment_id__in=history_qs.values('id')).values('phrase').distinct().count()
            diary_count = DiaryEntry.objects.filter(child=child).count() if can_add_diary else 0
            completed_tests = list(history_qs.values_list('assessment_type', flat=True))

        # 4. User Progress
        completed_module_ids = set(UserModuleProgress.objects.filter(user=user, completed_at__isnull=False).values_list('module_id', flat=True))
        
        module_step_map = {}
        for m in LearningModule.objects.annotate(step_count=Count('steps')):
            module_step_map[m.id] = m.step_count

        user_step_map = {}
        for item in UserStepProgress.objects.filter(user=user, completed_at__isnull=False).values('step__module_id').annotate(count=Count('id')):
            user_step_map[item['step__module_id']] = item['count']

        completed_exercise_ids = UserChallengeProgress.objects.filter(user=user, status='COMPLETED').values_list('challenge_id', flat=True)

        # Calculate longest streak from current week's challenge progress
        longest_streak = 0
        all_progress = UserChallengeProgress.objects.filter(user=user)
        for progress in all_progress:
            days = [
                progress.completed_mon,
                progress.completed_tue,
                progress.completed_wed,
                progress.completed_thu,
                progress.completed_fri,
                progress.completed_sat,
                progress.completed_sun,
            ]
            # Find longest consecutive True sequence
            current_streak = 0
            max_streak = 0
            for day in days:
                if day:
                    current_streak += 1
                    max_streak = max(max_streak, current_streak)
                else:
                    current_streak = 0
            if max_streak > longest_streak:
                longest_streak = max_streak

        # 5. Build Milestones List
        all_milestones = Milestone.objects.all().order_by('category', 'level')
        results = []

        for ms in all_milestones:
            if (ms.category == 'VOCABULARY' or ms.category == 'SENTENCES') and not can_edit_vocab: continue
            if ms.category == 'ASSESSMENT' and not can_do_tests: continue
            if ms.category == 'DIARY' and not can_add_diary: continue

            current = 0
            display_target = ms.target_value 
            is_completed = False
            is_expired = False
            
            # --- LOGIC ---
            if ms.category == 'VOCABULARY':
                current = vocab_count
                is_completed = current >= ms.target_value
            
            elif ms.category == 'SENTENCES':
                current = sentence_count
                is_completed = current >= ms.target_value
            
            elif ms.category == 'DIARY':
                current = diary_count
                is_completed = current >= ms.target_value

            elif ms.category == 'ASSESSMENT':
                test_map = {1: 'kt2', 2: 'frakis_k', 3: 'kt3'}
                core_test_name = test_map.get(ms.target_value)
                display_target = 1 
                
                # 2. Make all completed tests lowercase for safe comparison
                completed_tests_lower = [t.lower() for t in completed_tests]

                # 3. Check if any completed test starts with our core name
                # This matches 'kt2', 'kt2_en', 'kt2_tr', etc.
                is_completed = any(t.startswith(core_test_name) for t in completed_tests_lower)
                
                if is_completed:
                    current = 1
                else:
                    current = 0
                    # Age logic
                    if ms.target_value == 1 and child_age_months > 24: is_expired = True
                    if ms.target_value == 2 and child_age_months > 30: is_expired = True
                    if ms.target_value == 3 and child_age_months > 40: is_expired = True

            elif ms.category == 'MODULE':
                module_id = ms.target_value
                display_target = module_step_map.get(module_id, 0)
                if module_id in completed_module_ids:
                    current = display_target
                    is_completed = True
                else:
                    current = user_step_map.get(module_id, 0)
                    is_completed = False

            elif ms.category == 'EXERCISE':
                current = completed_exercise_ids.count()
                is_completed = current >= ms.target_value

            elif ms.category == 'STREAK':
                # Calculate longest consecutive days streak from current week's challenge
                current = longest_streak
                is_completed = current >= ms.target_value

            percent = 0
            if display_target > 0:
                percent = int((current / display_target) * 100)
            if percent > 100: percent = 100
            if is_completed: percent = 100

            if user.preferred_language == 'en':
                title = ms.title_en
                description = ms.description_en
            else:
                title = ms.title_de
                description = ms.description_de

            results.append({
                'id': ms.id,
                'category': ms.category,
                'level': ms.level,
                'title': title,
                'description': description,
                'target_value': display_target,
                'current_value': current,
                'progress_percent': percent,
                'is_completed': is_completed,
                'is_expired': is_expired,
                'icon': ms.icon.url if ms.icon else None
            })

        # --- 6. SORTING LOGIC (UPDATED) ---
        
        # Priority: Module > Exercise > Vocab > Sentence > Test > Diary
        cat_prio = { 'MODULE': 1, 'EXERCISE': 2, 'VOCABULARY': 3, 'SENTENCES': 4, 'ASSESSMENT': 5, 'DIARY': 6 }

        def sort_key(x):
            # Group 1: Active (Ongoing or Not Started)
            # Group 2: Completed
            # Group 3: Expired
            
            if x['is_expired']:
                status_group = 3 
            elif x['is_completed']:
                status_group = 2 
            else:
                status_group = 1 
            
            cat_order = cat_prio.get(x['category'], 99)
            return (status_group, cat_order, x['level'])

        results.sort(key=sort_key)

        # A. "All Milestones" Page -> Return everything sorted
        if request.query_params.get('all') == 'true':
            return Response(results)

        # B. Dashboard -> Show only Next Active
        dashboard_candidates = []
        categories = set(r['category'] for r in results)
        
        for cat in categories:
            cat_items = [r for r in results if r['category'] == cat]
            cat_items.sort(key=lambda x: x['level'])
            
            # Find next active (Not done, not expired)
            next_up = next((item for item in cat_items if not item['is_completed'] and not item['is_expired']), None)
            
            if next_up:
                dashboard_candidates.append(next_up)
        
        dashboard_candidates.sort(key=sort_key)

        return Response(dashboard_candidates)

