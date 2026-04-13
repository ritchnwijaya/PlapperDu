from django.contrib import admin
from .models import Challenge, UserChallengeProgress

@admin.register(Challenge)
class ChallengeAdmin(admin.ModelAdmin):
    """Admin interface for managing challenges"""
    
    list_display = [
        'calendar_week', 'year', 'title_de', 'title_en', 
        'connected_module', 'created_at'
    ]
    list_filter = ['year', 'calendar_week', 'connected_module']
    search_fields = ['title_de', 'title_en', 'description_de', 'description_en']
    ordering = ['year', 'calendar_week']
    
    fieldsets = (
        ('Schedule (Calendar Week) / Zeitplan', {
            'fields': ('calendar_week', 'year'),
            'description': "Wann soll diese Übung erscheinen? / When should this exercise appear?"
        }),
        ('Content / Inhalt', {
            'fields': (
                'title_de', 'title_en',
                'description_de', 'description_en',
                'instructions_de', 'instructions_en',
            )
        }),
        ('Details & Media / Details & Medien', {
            'fields': (
                'connected_module',
                'tips_de', 'tips_en',
                'icon'
            )
        }),
    )

@admin.register(UserChallengeProgress)
class UserChallengeProgressAdmin(admin.ModelAdmin):
    """Admin view for user progress"""
    
    list_display = ['user', 'challenge', 'status', 'started_at', 'get_weekly_completion_count']
    list_filter = ['status', 'is_favorite']
    search_fields = ['user__email', 'user__username', 'challenge__title_de']
    autocomplete_fields = ['user', 'challenge']

    fieldsets = (
        ('Progress Info', {
            'fields': ('user', 'challenge', 'status', 'completed_at', 'is_favorite')
        }),
        ('Daily Progress', {
            'fields': (
                ('completed_mon', 'completed_tue', 'completed_wed', 'completed_thu', 'completed_fri', 'completed_sat', 'completed_sun'),
            ),
            'description': "Check the days this challenge was completed."
        }),
        ('Internal Tracking', {
            'fields': ('started_at', 'last_interaction_at'),
            'classes': ('collapse',),
            'description': "Technical fields for tracking weekly resets and start times."
        }),
    )

    def get_weekly_completion_count(self, obj):
        days = [
            obj.completed_mon, obj.completed_tue, obj.completed_wed,
            obj.completed_thu, obj.completed_fri, obj.completed_sat, obj.completed_sun
        ]
        return sum(1 for d in days if d)
    get_weekly_completion_count.short_description = 'Weekly Total'


