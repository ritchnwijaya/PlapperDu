from django.contrib import admin
from .models import DiaryEntry

@admin.register(DiaryEntry)
class DiaryEntryAdmin(admin.ModelAdmin):
    list_display = ('date', 'child', 'author', 'content_preview', 'has_image', 'created_at')
    list_filter = ('date', 'child', 'author')
    search_fields = ('content', 'child__name', 'author__username')
    date_hierarchy = 'date'
    ordering = ['-date', '-created_at']
    
    readonly_fields = ('created_at', 'updated_at')
    
    fieldsets = (
        ('Entry Info', {
            'fields': ('child', 'author', 'date')
        }),
        ('Content', {
            'fields': ('content', 'image')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def content_preview(self, obj):
        return obj.content[:50] + '...' if len(obj.content) > 50 else obj.content
    content_preview.short_description = 'Content'
    
    def has_image(self, obj):
        return bool(obj.image)
    has_image.boolean = True
    has_image.short_description = 'Image'

