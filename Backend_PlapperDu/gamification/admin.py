from django.contrib import admin
from .models import Milestone, UserBadge

@admin.register(Milestone)
class MilestoneAdmin(admin.ModelAdmin):
    list_display = ('title_de', 'category', 'level', 'target_value', 'order')
    list_filter = ('category',)
    search_fields = ('title_de', 'description_de')
    ordering = ('category', 'target_value')

@admin.register(UserBadge)
class UserBadgeAdmin(admin.ModelAdmin):
    list_display = ('user', 'milestone', 'earned_at')

