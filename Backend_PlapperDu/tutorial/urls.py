from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import TutorialViewSet

router = DefaultRouter()
# This registers the endpoint at /api/v1/tutorial/screens/ (depending on your project root urls)
router.register(r'screens', TutorialViewSet, basename='tutorial-screens')

urlpatterns = [
    path('', include(router.urls)),
]

