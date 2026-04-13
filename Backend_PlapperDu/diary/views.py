from rest_framework import viewsets, permissions
from rest_framework.exceptions import PermissionDenied
from .models import DiaryEntry
from .serializers import DiaryEntrySerializer
from children.utils import ensure_child_access

class DiaryEntryViewSet(viewsets.ModelViewSet):
    serializer_class = DiaryEntrySerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        
        if self.detail:
            return DiaryEntry.objects.filter(child__family__memberships__user=user)

        child_id = self.request.query_params.get('child')
        if child_id:
            try:
                ensure_child_access(user, child_id)
                # Order by newest first
                return DiaryEntry.objects.filter(child_id=child_id).order_by('-date')
            except Exception:
                return DiaryEntry.objects.none()
        
        return DiaryEntry.objects.none() 

    def perform_create(self, serializer):
        child_id = self.request.data.get('child')
        child = ensure_child_access(self.request.user, child_id)
        
        serializer.save(author=self.request.user, child=child)

    def perform_update(self, serializer):
        entry = serializer.instance
        
        if entry.author != self.request.user:
            raise PermissionDenied("You can only edit your own entries.")
            
        serializer.save()

    def perform_destroy(self, instance):
        if instance.author != self.request.user:
            raise PermissionDenied("You can only delete your own entries.")
            
        instance.delete()


