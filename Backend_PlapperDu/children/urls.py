from django.urls import path, include
from rest_framework.routers import DefaultRouter

# 1. Import ChildViewSet from the local children/views.py
from .views import ChildViewSet 

# 2. Import Onboarding views from your OTHER app 
# !!! CHANGE 'app' TO THE ACTUAL NAME OF YOUR APP FOLDER (e.g., 'users', 'core') !!!
from onboarding.views import (
    OnboardingStatusView, 
    ParentOnboardingView, 
    ChildOnboardingView
)

router = DefaultRouter()
router.register(r'', ChildViewSet, basename='child')

urlpatterns = [
    # --- Onboarding Endpoints (Imported from the other app) ---
    path('onboarding/status/', OnboardingStatusView.as_view(), name='onboarding-status'),
    path('onboarding/parent/', ParentOnboardingView.as_view(), name='onboarding-parent'),
    path('onboarding/child/', ChildOnboardingView.as_view(), name='onboarding-child'),

    # --- Child CRUD Endpoints (Local to this app) ---
    path('', include(router.urls)),
]

