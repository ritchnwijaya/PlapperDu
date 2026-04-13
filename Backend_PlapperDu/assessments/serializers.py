from rest_framework import serializers
from children.utils import ensure_child_access
from children.models import Child
from .models import AssessmentHistory, SpokenWord, WordCombination

class SpokenWordSerializer(serializers.ModelSerializer):
    class Meta:
        model = SpokenWord
        fields = ['word', 'is_manual_entry']

class WordCombinationSerializer(serializers.ModelSerializer):
    class Meta:
        model = WordCombination
        fields = ['phrase']

class AssessmentHistorySerializer(serializers.ModelSerializer):
    combination_count = serializers.SerializerMethodField()
    test_type_label = serializers.CharField(source='get_assessment_type_display', read_only=True)
    parent_name = serializers.SerializerMethodField()

    class Meta:
        model = AssessmentHistory
        fields = [
            'id', 'date_completed', 'assessment_type', 'child', 
            'uses_combinations', 'combination_count',
            'total_word_count', 'total_score', 'grammar_score', 'result_status', 'grammar_answers',
            'test_type_label', 'parent_name'
        ]

    def get_combination_count(self, obj):
        return obj.word_combinations.count()
    
    def get_parent_name(self, obj):
        full_name = obj.parent.get_full_name() 
        if full_name:
            return full_name
        return obj.parent.username
    
class AssessmentDetailSerializer(serializers.ModelSerializer):
    spoken_words = SpokenWordSerializer(many=True, read_only=True)
    word_combinations = WordCombinationSerializer(many=True, read_only=True)
    test_type_label = serializers.CharField(source='get_assessment_type_display', read_only=True)

    class Meta:
        model = AssessmentHistory
        fields = [
            'id', 'date_completed', 'assessment_type', 'uses_combinations',
            'test_type_label',
            'spoken_words', 'word_combinations',
            'total_word_count', 'total_score', 
            'result_status', 
            'grammar_score', 'vocabulary_score', 'grammar_answers', 'child_age_months'
        ]

class AssessmentSubmissionSerializer(serializers.Serializer):
    assessment_type = serializers.CharField(max_length=20)
    child_id = serializers.IntegerField(required=False) 
    
    spoken_words = serializers.ListField(child=serializers.CharField(max_length=100))
    manual_words = serializers.ListField(child=serializers.CharField(max_length=100), required=False)
    word_combinations = serializers.ListField(child=serializers.CharField(max_length=255), required=False)
    uses_combinations = serializers.BooleanField(default=False)

    total_score = serializers.IntegerField(required=False, default=0)
    grammar_score = serializers.IntegerField(required=False, default=0)
    vocabulary_score = serializers.IntegerField(required=False, default=0)
    result_status = serializers.CharField(max_length=20, required=False, default='OK')
    
    child_age_months = serializers.IntegerField(required=False, default=0)
    grammar_answers = serializers.DictField(required=False, default=dict)

    def save(self, **kwargs):
        user = kwargs.pop('user', None)
        child_id = self.validated_data.get('child_id') 
        
        family = None
        if child_id:
            child = ensure_child_access(user, child_id)
            family = child.family
        
        spoken = self.validated_data['spoken_words']
        manual = self.validated_data.get('manual_words', [])
        combos = self.validated_data.get('word_combinations', [])
        
        total_count = len(spoken) + len(manual)

        history = AssessmentHistory.objects.create(
            parent=user,
            child_id=child_id,
            family=family,
            assessment_type=self.validated_data['assessment_type'],
            uses_combinations=self.validated_data['uses_combinations'],
            total_word_count=total_count,
            
            total_score=self.validated_data.get('total_score', 0),
            grammar_score=self.validated_data.get('grammar_score', 0),
            vocabulary_score=self.validated_data.get('vocabulary_score', 0),
            result_status=self.validated_data.get('result_status', 'OK'),
            child_age_months=self.validated_data.get('child_age_months', 0),
            grammar_answers=self.validated_data.get('grammar_answers', {})
        )

        all_words = [SpokenWord(assessment=history, word=w, is_manual_entry=False) for w in spoken]
        all_words += [SpokenWord(assessment=history, word=w, is_manual_entry=True) for w in manual]
        SpokenWord.objects.bulk_create(all_words)

        all_combos = [WordCombination(assessment=history, phrase=p) for p in combos]
        WordCombination.objects.bulk_create(all_combos)

        return history


