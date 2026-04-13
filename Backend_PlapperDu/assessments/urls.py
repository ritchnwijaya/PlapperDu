from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    ProgressHistoryViewSet, 
    AssessmentSubmitView, 
    ChildVocabularyView, 
    DeleteWordView, 
    VocabularyGrowthView,
)

router = DefaultRouter()
# /api/v1/progress/history/
router.register(r'history', ProgressHistoryViewSet, basename='history') 

urlpatterns = [
    path('submit/', AssessmentSubmitView.as_view(), name='assessment-submit'), # /api/v1/progress/submit/
    path('', include(router.urls)),
    path('vocabulary/<int:child_id>/', ChildVocabularyView.as_view(), name='child-vocabulary'),
    path('vocabulary/<int:child_id>/delete/<str:word>/', DeleteWordView.as_view(), name='delete-word'),
    path('vocabulary/<int:child_id>/growth/', VocabularyGrowthView.as_view(), name='vocab-growth'),
]



