from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User

# CROSS-APP IMPORT: We need Membership to show it inline here
from families.models import Membership

class MembershipInline(admin.TabularInline):
    model = Membership
    extra = 0  # Clean look, no empty rows by default
    # We only show the family and role here, as the user is implied
    fields = ('family', 'role', 'current_child', 'joined_at')
    readonly_fields = ('joined_at',)
    can_delete = False # distinct permissions usually handled in Family admin

class CustomUserAdmin(UserAdmin):
    # Columns in the list view
    list_display = ('email', 'username', 'is_active', 'active_family', 'is_email_verified', 'is_staff', 'date_joined', 'simulated_date')
    
    # Filters
    list_filter = ('is_active', 'is_email_verified', 'is_staff', 'has_completed_parent_onboarding')
    
    # Search
    search_fields = ('email', 'username', 'full_name')
    
    ordering = ('email',)

    # Edit Form Layout
    fieldsets = (
        (None, {'fields': ('username', 'password')}),
        ('Personal info', {'fields': ('full_name', 'email', 'avatar','preferred_language')}),
        ('Permissions', {'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        ('Session State', {'fields': ('active_family',)}),
        ('Important dates', {'fields': ('last_login', 'date_joined')}),
        ('Verification', {'fields': ('is_email_verified',)}),
        ('Onboarding Status', {'fields': (
            'has_completed_parent_onboarding',
            'has_completed_child_onboarding',
            'parent_onboarding_completed_at',
            'child_onboarding_completed_at'
        )}),
        ('Notification', {'fields': ('weekly_reminders_enabled','task_reminders_enabled','daily_shorts_enabled','last_reminder_sent')}),
        ('Development Tools', {
            'fields': ('simulated_date', 'challenges_start_date'),
            'description': 'Set a date here to override "Today" for this user (Time Travel).'
        }),

    )

    # This shows the list of Families the user belongs to at the bottom of their page
    inlines = [MembershipInline]

admin.site.register(User, CustomUserAdmin)


