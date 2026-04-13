from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ChallengeViewSet, UserChallengeProgressViewSet

router = DefaultRouter()
router.register(r'exercises', ChallengeViewSet, basename='challenge-exercise')
router.register(r'progress', UserChallengeProgressViewSet, basename='challenge-progress')

urlpatterns = [
    # Manually map the 'dashboard' action to the root /dashboard/ URL
    path('dashboard/', ChallengeViewSet.as_view({'get': 'dashboard'}), name='challenge-dashboard'),
    path('', include(router.urls)),
]

