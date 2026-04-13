from django.contrib import admin
from .models import AssessmentHistory, SpokenWord, WordCombination

class SpokenWordInline(admin.TabularInline):
    model = SpokenWord
    extra = 0

class WordCombinationInline(admin.TabularInline):
    model = WordCombination
    extra = 0

@admin.register(AssessmentHistory)
class AssessmentHistoryAdmin(admin.ModelAdmin):
    list_display = (
        'id', 'parent', 'family', 'child', 'assessment_type', 'date_completed', 
        'total_word_count', 'total_score', 'grammar_score', 'result_status'
    )
    list_filter = ('assessment_type', 'date_completed', 'result_status', 'family')
    search_fields = ('family__name', 'child__name', 'parent__username')
    inlines = [SpokenWordInline, WordCombinationInline] 

admin.site.register(SpokenWord)
admin.site.register(WordCombination)

