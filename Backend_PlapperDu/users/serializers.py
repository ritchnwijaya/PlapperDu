from rest_framework import serializers
from django.contrib.auth import get_user_model
from rest_framework.validators import UniqueValidator #username unique by default but not email
from django.contrib.auth.password_validation import validate_password

User = get_user_model()

class UserProfileUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ('full_name', 'avatar','preferred_language')


class UserSerializer(serializers.ModelSerializer):
    # New field to expose Family/Group info to the frontend
    memberships = serializers.SerializerMethodField()
    avatar = serializers.SerializerMethodField()

    password = serializers.CharField(
        write_only=True, 
        required=True, 
        style={'input_type': 'password'},
        validators=[validate_password]
    )
    
    email = serializers.EmailField(
        required=True,
        validators=[UniqueValidator(queryset=User.objects.all(), message="This email address is already in use.")]
    )

    username = serializers.CharField(
        required=False,
        allow_blank=True,
        validators=[UniqueValidator(queryset=User.objects.all(), message="This username is already taken.")]
    )

    class Meta:
        model = User
        fields = (
            'id', 
            'email', 
            'username', 
            'preferred_language',
            'password', 
            'first_name', 
            'last_name', 
            'full_name',
            'role',
            'avatar',
            'memberships', 
            'has_completed_parent_onboarding', 
            'has_completed_child_onboarding',
        )
        read_only_fields = ('id', 'avatar', 'memberships')

    def get_avatar(self, obj):
        if not obj.avatar:
            return None
        # Return relative URL - frontend handles the base URL
        return obj.avatar.url

    def get_memberships(self, obj):
        """
        Retrieves the user's family memberships and the specific permissions 
        assigned to their role in each family.
        """
        # We import locally to avoid circular dependency issues
        from families.models import Membership
        
        mobs = Membership.objects.filter(user=obj).select_related('family', 'role')
        
        result = []
        for m in mobs:
            result.append({
                "family_id": m.family.id,
                "family_name": m.family.name,
                "role_name": m.role.name,
                # Codename strings (e.g., 'invite_member', 'add_child')
                "permissions": list(m.role.permissions.values_list('codename', flat=True))
            })
        return result

    def create(self, validated_data):
        user = User.objects.create_user(
            email=validated_data['email'],
            username=validated_data.get('username'),
            password=validated_data['password'],
            first_name=validated_data.get('first_name', ''),
            last_name=validated_data.get('last_name', ''),
            full_name=validated_data.get('full_name'),
            role=validated_data.get('role'),
            preferred_language=validated_data.get('preferred_language', 'de')
        )
        return user

class ChangePasswordSerializer(serializers.Serializer):
    old_password = serializers.CharField(required=True)
    new_password = serializers.CharField(required=True, validators=[validate_password])

    # DRF automatically calls this for the 'old_password' field
    def validate_old_password(self, value):
        user = self.context['request'].user
        if not user.check_password(value):
            # This is exactly what will be sent back to your Nuxt frontend
            raise serializers.ValidationError("Current password is incorrect.")
        return value


