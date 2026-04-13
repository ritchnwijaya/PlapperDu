from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
import logging
import logging
from django.utils.timezone import now
from django.utils import timezone
from datetime import timedelta, datetime
from django.db.models import Exists, OuterRef
from django.utils.dateparse import parse_date

from .models import UserStepProgress, ModuleStep, LearningModule, UserModuleProgress, ModuleCompletion
from .serializers import LearningModuleSerializer, ModuleStepSerializer, get_translated_field, ModuleCompletionSerializer

# In-memory dev-only override of "current date" by user id.

DEV_TIME_CACHE = {}
logger = logging.getLogger(__name__)

def get_simulated_now(user):
    simulated_date_str = DEV_TIME_CACHE.get(user.id)
    
    if not simulated_date_str and hasattr(user, 'simulated_date') and user.simulated_date:
        simulated_date_str = str(user.simulated_date)

    if simulated_date_str:
        simulated_date = parse_date(simulated_date_str)
        if simulated_date:
            return timezone.make_aware(datetime.combine(simulated_date, datetime.min.time()))
    
    return timezone.now()

class ModuleCompletionViewSet(viewsets.ModelViewSet):
    """Allow users to list and create module completions (mark module quiz completed)."""

    queryset = ModuleCompletion.objects.all().select_related('module', 'user')
    serializer_class = ModuleCompletionSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        return self.queryset.filter(user=user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

class LearningModuleViewSet(viewsets.ReadOnlyModelViewSet):
    """
    API ViewSet to list and retrieve learning modules. 
    Uses ReadOnlyModelViewSet as creation/update is handled by the Admin.
    """
    
    queryset = LearningModule.objects.all().prefetch_related(
        'steps', 
        'steps__questions',
        'steps__blocks'
    ).order_by('order') 
    
    serializer_class = LearningModuleSerializer
    permission_classes = [IsAuthenticated] 

    def get_serializer_context(self):
        """Passes request context (including language) to the serializer."""
        return {'request': self.request}
    
    def retrieve(self, request, *args, **kwargs):
        module = self.get_object()
        UserModuleProgress.objects.get_or_create(user=request.user, module=module)

        completed_subquery = UserStepProgress.objects.filter(
            step=OuterRef('pk'),
            user=request.user,
            completed_at__isnull=False  # Only finished steps
        )

        started_subquery = UserStepProgress.objects.filter(
            step=OuterRef('pk'),
            user=request.user
        )
        steps_queryset = module.steps.annotate(
            is_completed_by_user=Exists(completed_subquery),
            is_started_by_user=Exists(started_subquery)
        ).order_by('order')

        steps_list = list(steps_queryset)
        
        # Lock state is computed in-memory from ordered progress.
        previous_step_completed = True

        for step in steps_list:
            step.is_locked = not previous_step_completed
            
            if not step.is_completed_by_user:
                previous_step_completed = False
            else:
                previous_step_completed = True

        serializer = self.get_serializer(module)
        data = serializer.data
        
        step_serializer = ModuleStepSerializer(
            steps_list, 
            many=True, 
            context={'request': request}
        )
        data['steps'] = step_serializer.data

        return Response(data)
    

class StartStepView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, step_id):
        try:
            step = ModuleStep.objects.get(id=step_id)
        except ModuleStep.DoesNotExist:
            return Response({"detail": "Step not found."}, status=status.HTTP_404_NOT_FOUND)

        # This creates the record and sets 'started_at' automatically
        # but leaves 'completed_at' as NULL (the dash in Admin)
        progress, created = UserStepProgress.objects.get_or_create(
            user=request.user, 
            step=step
        )
        
        return Response({
            "detail": "Step started.", 
            "started_at": progress.started_at
        })
    
class CompleteStepView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, step_id):
        try:
            step = ModuleStep.objects.get(id=step_id)
        except ModuleStep.DoesNotExist:
            return Response({"detail": "Step not found."}, status=status.HTTP_404_NOT_FOUND)

        progress, _ = UserStepProgress.objects.get_or_create(user=request.user, step=step)
        if not progress.completed_at:
            progress.completed_at = get_simulated_now(request.user)
            progress.save()
        
        module = step.module
        total_steps = module.steps.count()
        completed_steps = UserStepProgress.objects.filter(user=request.user, step__module=module,completed_at__isnull=False).count()
        
        if completed_steps >= total_steps:
             mod_progress, _ = UserModuleProgress.objects.get_or_create(user=request.user, module=module)
             if not mod_progress.completed_at:
                 mod_progress.completed_at = get_simulated_now(request.user)
                 mod_progress.save()

        return Response({"detail": "Step completed."})
    
class CompleteModuleView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, module_id):
        try:
            module = LearningModule.objects.get(id=module_id)
        except LearningModule.DoesNotExist:
            return Response({"detail": "Module not found."}, status=status.HTTP_404_NOT_FOUND)

        progress, _ = UserModuleProgress.objects.get_or_create(
            user=request.user,
            module=module
        )

        if progress.completed_at is None:
            progress.completed_at = get_simulated_now(request.user)
            progress.save()

        return Response({"detail": "Module completed."})
    
class DevTimeMachineView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        date_str = request.data.get('simulated_date')
        
        if date_str:
            DEV_TIME_CACHE[request.user.id] = date_str
            return Response({"detail": f"Time traveled to {date_str}", "active": True})
        else:
            if request.user.id in DEV_TIME_CACHE:
                del DEV_TIME_CACHE[request.user.id]
            return Response({"detail": "Back to real time.", "active": False})
        
class AvailableModulesView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        now_dt = get_simulated_now(user)

        modules = LearningModule.objects.all().order_by("order")
        user_progress = {
            up.module_id: up for up in UserModuleProgress.objects.filter(user=user)
        }

        last_required_completed_at = None
        all_required_done = True

        first_module = modules.filter(is_required=True).first()

        response_data = {
            "Required": [],
            "Optional": []
        }

        for idx, module in enumerate(modules):
            progress = user_progress.get(module.id)
            is_completed = bool(progress and progress.completed_at)
            
            is_unlocked = False
            lock_reason = None
            available_at = None

            if module.is_required:
                if module == first_module:
                    is_unlocked = True
                else:
                    # Required modules unlock 7 days after previous required completion.
                    prev_module = modules[idx - 1]
                    prev_progress = user_progress.get(prev_module.id)

                    if prev_progress and prev_progress.completed_at:
                        unlock_time = prev_progress.completed_at + timedelta(days=7)
                        available_at = unlock_time

                        if now_dt >= unlock_time:
                            is_unlocked = True
                        else:
                            is_unlocked = False
                            lock_reason = "wait_7_days"
                    else:
                        is_unlocked = False
                        lock_reason = "finish_previous"
                
                if not is_completed:
                    all_required_done = False 

            else:
                if all_required_done:
                    is_unlocked = True
                else:
                    is_unlocked = False
                    lock_reason = "complete_basis_first"

            total_steps = module.steps.count()
            completed_steps = UserStepProgress.objects.filter(
                user=user, 
                step__module=module, 
                completed_at__isnull=False
            ).count()

            module_info = {
                "id": module.id,
                "order": module.order,
                "title": get_translated_field(module, "title", request),
                "description": get_translated_field(module, "description", request),
                "thumbnail_url": module.thumbnail.url if module.thumbnail else None,
                "is_unlocked": is_unlocked,
                "is_completed": is_completed,
                "is_required": module.is_required,
                
                "total_steps_count": total_steps,
                "completed_steps_count": completed_steps,
                
                "lock_reason": lock_reason,
                "available_at": available_at,
            }

            if module.is_required:
                response_data["Required"].append(module_info)
            else:
                response_data["Optional"].append(module_info)

        return Response(response_data)
        
class UserTimelineView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        today_dt = get_simulated_now(user)
        today = today_dt.date()

        modules = LearningModule.objects.all().order_by("order")

        events = []

        for idx, module in enumerate(modules):
            progress = UserModuleProgress.objects.filter(user=user, module=module).first()
            is_completed = bool(progress and progress.completed_at)

            unlock_date = None
            status = "locked"
            locked_reason = None
            prereq_module_id = None

            if idx == 0:
                unlock_date = user.date_joined.date()
                status = "completed" if is_completed else "available"

            else:
                prev_module = modules[idx - 1]
                prev_progress = UserModuleProgress.objects.filter(user=user, module=prev_module).first()

                prereq_module_id = prev_module.id

                if prev_progress and prev_progress.completed_at:
                    unlock_date = (prev_progress.completed_at + timedelta(days=7)).date()

                    if is_completed:
                        status = "completed"
                    elif today >= unlock_date:
                        status = "available"
                    else:
                        status = "locked"
                        locked_reason = "not_yet_time"
                else:
                    status = "completed" if is_completed else "locked"
                    locked_reason = "finish_previous_first"

            events.append({
                "date": unlock_date,  
                "type": "module",
                "module_id": module.id,
                "title": get_translated_field(module, "title", request),
                "description": get_translated_field(module, "description", request),
                "link": f"/modules/{module.id}/steps/1",
                "status": status,
                "locked_reason": locked_reason, 
                "prereq_module_id": prereq_module_id,
            })

        events = [e for e in events if e["status"] != "completed"]

        def sort_key(e):
            return (e["date"] is None, e["date"] or today)

        events.sort(key=sort_key)

        past_days = 7
        future_days = 14
        window_start = today - timedelta(days=past_days)
        window_end = today + timedelta(days=future_days)

        window_events = []
        for e in events:
            d = e["date"]
            if d is not None and window_start <= d <= window_end:
                window_events.append(e)

        next_unfinished = None
        for e in events:
            if e["type"] == "module":   
                next_unfinished = e
                break

        next_after = None
        if next_unfinished:
            found = False
            for e in events:
                if e["type"] != "module":
                    continue
                if not found:
                    if e["module_id"] == next_unfinished["module_id"]:
                        found = True
                    continue
                next_after = e
                break

        combined = []
        seen = set()

        def add_event(e):
            key = (e["type"], e.get("module_id"), e.get("date"))
            if key not in seen:
                seen.add(key)
                combined.append(e)

        for e in window_events:
            add_event(e)

        if next_unfinished:
            add_event(next_unfinished)

        if next_after:
            add_event(next_after)

        combined.sort(key=sort_key)
        return Response(combined)



