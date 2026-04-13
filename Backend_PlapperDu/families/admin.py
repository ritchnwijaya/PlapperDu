from django.contrib import admin
from .models import Family, FamilyRole, Membership, FamilyInvite 

# CROSS-APP IMPORT for the Inline

try:
    from children.models import Child
except ImportError:
    Child = None

# --- INLINES ---

class MembershipInline(admin.TabularInline):
    """Shows Members (Users) directly inside the Family detail page."""
    model = Membership
    extra = 1
    fields = ('user', 'role', 'current_child', 'joined_at')
    readonly_fields = ('joined_at',) 
    # 'autocomplete_fields' makes the admin faster
    # Remove 'current_child' to use standard dropdown (filtered below)
    autocomplete_fields = ['user', 'role'] 

    def formfield_for_foreignkey(self, db_field, request, **kwargs):
        if db_field.name == "current_child":
            # Filter children to only show those belonging to the current Family
            if hasattr(request, '_family_obj') and request._family_obj:
               kwargs["queryset"] = Child.objects.filter(family=request._family_obj)
            else:
               # If creating a new family, no children exist yet => Empty
               kwargs["queryset"] = Child.objects.none()
               
        return super().formfield_for_foreignkey(db_field, request, **kwargs)

class ChildInline(admin.TabularInline):
    """Shows Children directly inside the Family detail page."""
    # This works because Child has a ForeignKey to Family
    from children.models import Child
    model = Child
    extra = 1
    fields = ('name', 'birthdate', 'main_language')


# --- ADMIN VIEWS ---

@admin.register(Family)
class FamilyAdmin(admin.ModelAdmin):
    list_display = ('name', 'created_at', 'get_member_count', 'get_child_count')
    search_fields = ('name',)
    inlines = [MembershipInline, ChildInline]

    def get_form(self, request, obj=None, **kwargs):
        # Store the current object (Family) on the request so Inlines can access it
        request._family_obj = obj
        return super().get_form(request, obj, **kwargs)

    def get_member_count(self, obj):
        return obj.members.count()
    get_member_count.short_description = 'Members'

    def get_child_count(self, obj):
        return obj.children.count()
    get_child_count.short_description = 'Children'


@admin.register(Membership)
class MembershipAdmin(admin.ModelAdmin):
    list_display = ('user', 'family', 'role', 'current_child', 'joined_at')
    list_filter = ('role', 'family', 'joined_at')
    search_fields = ('user__username', 'user__email', 'family__name')
    autocomplete_fields = ['user', 'family', 'role']

    def get_form(self, request, obj=None, **kwargs):
        form = super().get_form(request, obj, **kwargs)
        if obj:
            # If editing an existing membership, restrict children to that family
            try:
                # Need to import Child here or at top level if not circular
                from children.models import Child
                form.base_fields['current_child'].queryset = Child.objects.filter(family=obj.family)
            except Exception:
                pass
        return form


@admin.register(FamilyRole)
class FamilyRoleAdmin(admin.ModelAdmin):
    """Admin for the Roles/Permissions (e.g., 'Group Admin', 'Guest')."""
    list_display = ('name',)
    # Dual-list box for permission management
    filter_horizontal = ('permissions',) 
    search_fields = ('name',) 


@admin.register(FamilyInvite)
class FamilyInviteAdmin(admin.ModelAdmin):
    """Admin for managing family invites."""
    list_display = ('code', 'family', 'role', 'created_by', 'email', 'expires_at', 'uses', 'max_uses', 'is_active', 'created_at')
    list_filter = ('family', 'role', 'revoked', 'created_at')
    search_fields = ('code', 'family__name', 'email', 'created_by__username')
    readonly_fields = ('code', 'created_at', 'uses')
    ordering = ['-created_at']
    
    fieldsets = (
        ('Invite Details', {
            'fields': ('code', 'family', 'role', 'created_by')
        }),
        ('Target', {
            'fields': ('email',),
            'description': 'Optional: Send invite to specific email'
        }),
        ('Limits', {
            'fields': ('expires_at', 'max_uses', 'uses', 'revoked')
        }),
        ('Timestamps', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )
    
    def is_active(self, obj):
        return obj.is_valid()
    is_active.boolean = True
    is_active.short_description = 'Valid'

