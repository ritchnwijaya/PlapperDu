from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    LearningModuleViewSet, 
    UserTimelineView, 
    CompleteModuleView, 
    AvailableModulesView, 
    StartStepView, 
    CompleteStepView,
    ModuleCompletionViewSet, 
    DevTimeMachineView
)

router = DefaultRouter()
router.register(r'modules', LearningModuleViewSet, basename='learning-modules') 
router.register(r'module-completions', ModuleCompletionViewSet, basename='module-completions')

urlpatterns = [
    path('modules/available/', AvailableModulesView.as_view(), name='modules-available'),
    path('modules/<int:module_id>/complete/', CompleteModuleView.as_view(), name='module-complete'),
    
    path("timeline/", UserTimelineView.as_view(), name="module-timeline"),
    
    path('steps/<int:step_id>/start/', StartStepView.as_view(), name='step-start'),
    path('steps/<int:step_id>/complete/', CompleteStepView.as_view(), name='complete-step'),
    
    path('dev/time-travel/', DevTimeMachineView.as_view(), name='dev-time-travel'),

    path('', include(router.urls)),
]

