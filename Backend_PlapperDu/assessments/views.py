from rest_framework import viewsets, views
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework import status
from families.models import Membership
from children.models import Child
from children.utils import ensure_child_access
from rest_framework.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404

from .models import AssessmentHistory
from .serializers import (
    AssessmentHistorySerializer, 
    AssessmentSubmissionSerializer, 
    AssessmentDetailSerializer,
    SpokenWord,
    WordCombination
)

class ProgressHistoryViewSet(viewsets.ReadOnlyModelViewSet):
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        # 1. Get all families where the user is a member
        user_families = Membership.objects.filter(
            user=self.request.user
        ).values_list('family_id', flat=True)

        # 2. Filter history by children belonging to those families
        return AssessmentHistory.objects.filter(
            child__family_id__in=user_families
        ).order_by('-date_completed').select_related('child').distinct()


    def get_serializer_class(self):
        if self.action == 'list':
            return AssessmentHistorySerializer
        
        if self.action == 'retrieve':
            return AssessmentDetailSerializer
        return AssessmentHistorySerializer


class AssessmentSubmitView(views.APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        # 1. Basic Validation
        child_id = request.data.get('child_id')
        if not child_id:
            return Response({"error": "child_id is required"}, status=status.HTTP_400_BAD_REQUEST)

        # 2. Get Child & Family
        child = get_object_or_404(Child, pk=child_id)
        if not child.family:
            raise PermissionDenied("Child is not assigned to a family.")

        # 3. Check Membership
        membership = Membership.objects.filter(user=request.user, family=child.family).first()
        if not membership:
            raise PermissionDenied("You are not a member of this child's family.")

        # 4. CONDITIONAL PERMISSION CHECK
        # We check the payload to see what kind of submission this is.
        assessment_type = request.data.get('assessment_type', '').upper()
        
        if assessment_type == 'MANUAL':
            # "Manual" means adding words/sentences to the list.
            # Editors have 'change_child', so they pass this check.
            if not membership.has_perm('change_child'):
                raise PermissionDenied("You do not have permission to edit vocabulary.")
        else:
            # Standard Tests (SBE-2, FRAKIS, etc.)
            # Only Leaders have 'add_assessmenthistory'.
            if not membership.has_perm('add_assessmenthistory'):
                raise PermissionDenied("Only the Family Leader can perform language tests.")

        # 5. Save
        serializer = AssessmentSubmissionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        history = serializer.save(user=request.user)
        
        return Response({
            'total_words': history.total_word_count,
            'detail': 'Assessment results saved successfully.'
        }, status=status.HTTP_201_CREATED)
    
class ChildVocabularyView(views.APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, child_id):
        ensure_child_access(request.user, child_id)
        history_qs = AssessmentHistory.objects.filter(child_id=child_id)
        
        history_ids = history_qs.values_list('id', flat=True)

        words_qs = SpokenWord.objects.filter(assessment_id__in=history_ids).values('word', 'is_manual_entry')

        vocab_list = []
        seen = set()
        for item in words_qs:
            if item['word'] not in seen:
                vocab_list.append(item)
                seen.add(item['word'])
        
        vocab_list.sort(key=lambda x: x['word'])

        combos = WordCombination.objects.filter(assessment_id__in=history_ids)\
            .values_list('phrase', flat=True).distinct().order_by('phrase')

        return Response({
            'vocab_count': len(vocab_list),
            'combo_count': combos.count(),
            'words': vocab_list,
            'combinations': list(combos)
        })
    
class DeleteWordView(views.APIView):
    permission_classes = [IsAuthenticated]

    def delete(self, request, child_id, word):
        ensure_child_access(request.user, child_id)
        history_ids = AssessmentHistory.objects.filter(
            child_id=child_id
        ).values_list('id', flat=True)

        deleted_words, _ = SpokenWord.objects.filter(
            assessment_id__in=history_ids,
            word__iexact=word 
        ).delete()

        deleted_combos, _ = WordCombination.objects.filter(
            assessment_id__in=history_ids,
            phrase__iexact=word 
        ).delete()

        if deleted_words > 0 or deleted_combos > 0:
            return Response({'detail': f'"{word}" wurde gelöscht.'}, status=status.HTTP_200_OK)
        else:
            return Response({'detail': 'Eintrag nicht gefunden.'}, status=status.HTTP_404_NOT_FOUND)

class VocabularyGrowthView(views.APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, child_id):
        ensure_child_access(request.user, child_id)
        history_qs = AssessmentHistory.objects.filter(
            child_id=child_id
        ).values('id', 'date_completed')

        dates_map = {
            h['id']: h['date_completed'].strftime('%Y-%m-%d') 
            for h in history_qs
        }
        
        history_ids = dates_map.keys()

        words = SpokenWord.objects.filter(assessment_id__in=history_ids).values('word', 'assessment_id')
        combos = WordCombination.objects.filter(assessment_id__in=history_ids).values('phrase', 'assessment_id')

        data_points = []

        for w in words:
            data_points.append({
                'date': dates_map[w['assessment_id']],
                'type': 'word',
                'content': w['word']
            })

        for c in combos:
            data_points.append({
                'date': dates_map[c['assessment_id']],
                'type': 'combo',
                'content': c['phrase']
            })

        data_points.sort(key=lambda x: x['date'])

        return Response(data_points)


