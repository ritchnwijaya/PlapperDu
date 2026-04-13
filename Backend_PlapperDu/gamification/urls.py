from django.urls import path
from .views import MilestonesView

urlpatterns = [
    path('progress/', MilestonesView.as_view(), name='milestones-progress'),
]

