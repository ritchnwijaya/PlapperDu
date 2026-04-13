from django.contrib import admin
from .models import TutorialScreen, TutorialMessage

class TutorialMessageInline(admin.StackedInline):
    """
    Allows editing messages directly inside the Screen page.
    """
    model = TutorialMessage
    extra = 0
    ordering = ['order']
    fields = ('type', 'content', 'content_en', 'image', 'delay_ms', 'order')

@admin.register(TutorialScreen)
class TutorialScreenAdmin(admin.ModelAdmin):
    list_display = ('title', 'route_path', 'target_element_id', 'action_hint','action_hint_en',  'order') 
    list_editable = ('order', 'route_path', 'target_element_id', 'action_hint', 'action_hint_en')
    inlines = [TutorialMessageInline]
    ordering = ['order']

    def message_count(self, obj):
        return obj.messages.count()
    
    message_count.short_description = 'Messages'

