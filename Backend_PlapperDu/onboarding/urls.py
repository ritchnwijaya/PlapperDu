from django.urls import path
from .views import ChildOnboardingView, OnboardingStatusView, ParentOnboardingView

urlpatterns = [
    path('submit/', ChildOnboardingView.as_view(), name='api_onboarding_submit'),
    path('status/', OnboardingStatusView.as_view(), name='api_onboarding_status'),
    path('parent/complete/', ParentOnboardingView.as_view(), name='api_parent_onboarding'),
]

