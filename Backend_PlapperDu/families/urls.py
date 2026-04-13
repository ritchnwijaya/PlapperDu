from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import FamilyViewSet, JoinFamilyView

router = DefaultRouter()
router.register(r'', FamilyViewSet, basename='families')

urlpatterns = [
    path('join/', JoinFamilyView.as_view(), name='join-family'), # Must be before router.urls
    path('', include(router.urls)),
]

