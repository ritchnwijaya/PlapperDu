from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import Family, Membership, FamilyInvite, FamilyRole

User = get_user_model()

class FamilyRoleSerializer(serializers.ModelSerializer):
    class Meta:
        model = FamilyRole
        fields = ['id', 'name']

class MembershipSerializer(serializers.ModelSerializer):
    user_id = serializers.ReadOnlyField(source='user.id')
    username = serializers.ReadOnlyField(source='user.username')
    email = serializers.ReadOnlyField(source='user.email')
    avatar = serializers.ImageField(source='user.avatar', read_only=True)
    role = serializers.CharField(source='role.name') 

    class Meta:
        model = Membership
        fields = ['id', 'user_id', 'username', 'email', 'avatar', 'role', 'joined_at']

class FamilySerializer(serializers.ModelSerializer):
    members = MembershipSerializer(source='memberships', many=True, read_only=True)
    my_role = serializers.SerializerMethodField()
    my_permissions = serializers.SerializerMethodField()
    is_active = serializers.SerializerMethodField()
    
    class Meta:
        model = Family
        fields = ['id', 'name', 'created_at', 'members', 'my_role', 'my_permissions', 'is_active']

    def get_is_active(self, obj):
        request = self.context.get('request')
        if not request or not request.user.is_authenticated:
            return False
        return request.user.active_family_id == obj.id

    def get_my_role(self, obj):
        request = self.context.get('request')
        if not request or not request.user.is_authenticated:
            return None
        membership = Membership.objects.filter(user=request.user, family=obj).select_related('role').first()
        if membership and membership.role:
            return membership.role.name
        return None

    def get_my_permissions(self, obj):
        request = self.context.get('request')
        if not request or not request.user.is_authenticated:
            return []

        membership = Membership.objects.filter(
            user=request.user, 
            family=obj
        ).select_related('role').prefetch_related('role__permissions').first()
        
        if not membership or not membership.role:
            return []
            
        perms = list(membership.role.permissions.values_list('codename', flat=True))
    
        role_name = membership.role.name
        
        if role_name == 'Leader':
            if 'add_assessmenthistory' not in perms: perms.append('add_assessmenthistory')
            if 'add_familyinvite' not in perms: perms.append('add_familyinvite')
            if 'change_child' not in perms: perms.append('change_child')
            
        if role_name == 'Editor':
            if 'change_child' not in perms: perms.append('change_child')
            
        return perms

class CreateInviteSerializer(serializers.Serializer):
    role_id = serializers.IntegerField(required=True)
    def validate_role_id(self, value):
        if not FamilyRole.objects.filter(id=value).exists():
            raise serializers.ValidationError("Invalid Role ID.")
        return value

class MembershipRoleUpdateSerializer(serializers.Serializer):
    role_id = serializers.IntegerField(required=True)

    def validate_role_id(self, value):
        if not FamilyRole.objects.filter(id=value).exists():
            raise serializers.ValidationError("Invalid Role ID.")
        return value


