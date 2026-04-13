from rest_framework import serializers
from .models import Child
from families.models import Family
from .utils import build_languages_value, parse_age_in_months

class ChildSerializer(serializers.ModelSerializer):
    # Allow assigning a family by ID when creating/updating a child
    family_id = serializers.PrimaryKeyRelatedField(
        queryset=Family.objects.all(), 
        source='family', 
        required=False
    )
    
    # Computed is_active based on User session
    is_active = serializers.SerializerMethodField()

    class Meta:
        model = Child
        fields = [
            'id',
            'name',
            'is_active',
            'birthdate',
            'age_in_months',
            'gender',
            'languages',
            'main_language',
            'avatar',
            'language_phase',
            'family_id', # Field to link child to family
        ]
        read_only_fields = ['language_phase', 'age_in_months', 'is_active']
    
    def get_is_active(self, obj):
        request = self.context.get('request')
        if not request or not request.user.is_authenticated:
            return False
            
        # We need to know if this child is the "current_child" of the user's membership in this family
        # OPTIMIZATION: This query runs N times for N children. 
        # In production, we'd prefetch this data. For now, we do a safe lookup.
        from families.models import Membership
        membership = Membership.objects.filter(user=request.user, family=obj.family).first()
        if not membership:
            return False
            
        return membership.current_child_id == obj.id

    def validate_languages(self, value):
        return build_languages_value(value)

    def validate_age_in_months(self, value):
        return parse_age_in_months(value)

    def to_internal_value(self, data):
        data = data.copy()
        if 'languages' in data:
            data['languages'] = build_languages_value(data.get('languages'))
        return super().to_internal_value(data)

