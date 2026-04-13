from rest_framework import viewsets, permissions
from .models import TutorialScreen
from .serializers import TutorialScreenSerializer

class TutorialViewSet(viewsets.ReadOnlyModelViewSet):
    """
    Returns the tutorial screens with their nested messages.
    Ordered by the 'order' field.
    """
    # prefetch_related is important here to load messages efficiently
    queryset = TutorialScreen.objects.all().order_by('order').prefetch_related('messages')
    serializer_class = TutorialScreenSerializer
    
    # Since this is onboarding after login, IsAuthenticated is usually best.
    # Change to AllowAny if you want it accessible without a token.
    permission_classes = [permissions.IsAuthenticated]

