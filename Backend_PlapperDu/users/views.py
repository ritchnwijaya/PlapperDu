from rest_framework import status
from rest_framework.authtoken.models import Token
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework.authtoken.views import ObtainAuthToken
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.parsers import FormParser, MultiPartParser, JSONParser
from django.db import transaction

from django.contrib.auth import authenticate

from django.contrib.auth.tokens import default_token_generator
from django.contrib.auth import get_user_model
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from .serializers import (UserSerializer, ChangePasswordSerializer, UserProfileUpdateSerializer)

# from .models import Notification
from django.utils.translation import gettext_lazy as _

User = get_user_model()

from django.conf import settings

from django.core.mail import send_mail

from .models import User
from rest_framework.permissions import AllowAny
from families.models import Membership
from families.services import cleanup_orphaned_families


# ---------------------------------------------------------------------------
# Registration & Email Verification
# ---------------------------------------------------------------------------

class RegisterView(APIView):
    """
    Create a new user account and send a verification email.

    POST /api/v1/users/signup/
    Payload: { username, email, password, preferred_language? }

    The account is created as inactive (is_active=False) until the user
    clicks the verification link sent to their email.
    """
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = UserSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()

            preferred_lang = request.data.get('preferred_language', 'de')
            user.preferred_language = preferred_lang

            user.is_active = False 
            user.save()

            # generate uid + token
            uid = urlsafe_base64_encode(force_bytes(user.pk))
            token = default_token_generator.make_token(user)
            base_url = settings.FRONTEND_BASE_URL.rstrip('/')

            verify_url_en = f"{base_url}/en/verify?uid={uid}&token={token}"
            verify_url_de = f"{base_url}/verify?uid={uid}&token={token}"

            if user.preferred_language == 'en':
                subject = "Verify your email"
                message = (
                    f"Hi {user.username},\n\n"
                    f"Please click the link below to verify your email:\n{verify_url_en}\n\n"
                    f"If you didn't create an account, you can ignore this email."
                )
            else:
                subject = "Kontoverifizierung"
                message = (
                    f"Hallo {user.username},\n\n"
                    f"Bitte klicke auf den folgenden Link, um dein Konto zu aktivieren:\n{verify_url_de}\n\n"
                    f"Wenn du kein Konto erstellt hast, kannst du diese E-Mail ignorieren."
                )
            
            send_mail(
                subject=subject,
                message=message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[user.email],
            )

            return Response(
            {"detail": _("Registration successful. Please check your email to verify your account.")},
            status=status.HTTP_201_CREATED,
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    
class LogoutView(APIView):
    """
    Invalidate the current user's auth token to end the session.

    POST /api/v1/users/logout/
    """
    permission_classes = (IsAuthenticated,)

    def post(self, request):
        if request.user.is_authenticated and hasattr(request.user, 'auth_token'):
            request.user.auth_token.delete()
            return Response({'message': 'Logged out successfully'}, status=status.HTTP_200_OK)
        
        return Response({'detail': 'No active user session to log out.'}, status=status.HTTP_400_BAD_REQUEST)


class CustomAuthToken(ObtainAuthToken):
    def post(self, request, *args, **kwargs):
        serializer = self.serializer_class(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data['user']
        token, _ = Token.objects.get_or_create(user=user)
        return Response({'token': token.key}, status=status.HTTP_200_OK)
    

# ---------------------------------------------------------------------------
# Current User Profile (CRUD)
# ---------------------------------------------------------------------------

class MeView(APIView):
    """
    Retrieve, update, or delete the currently authenticated user's profile.

    GET    /api/v1/users/me/   - Return full profile with memberships.
    PATCH  /api/v1/users/me/   - Update profile fields (full_name, avatar, language).
    DELETE /api/v1/users/me/   - Delete account with orphan cleanup (see delete docstring).
    """
    permission_classes = [IsAuthenticated]
    parser_classes = [JSONParser, FormParser, MultiPartParser]

    def get(self, request):
        serializer = UserSerializer(request.user, context={'request': request})
        return Response(serializer.data)

    def patch(self, request):
        user = request.user
        data = {}
        for key in request.data.keys():
            data[key] = request.data.get(key)
        if 'fullName' in data and 'full_name' not in data:
            data['full_name'] = data.get('fullName')

        serializer = UserProfileUpdateSerializer(user, data=data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()

        return Response(UserSerializer(user, context={'request': request}).data, status=status.HTTP_200_OK)

    @transaction.atomic
    def delete(self, request):
        """
        Delete the user's account.

        Validation rules:
        - If the user is a Leader in a family that has other members but no
          other Leader, the deletion is blocked (409) so the role can be
          transferred first.

        Cleanup steps:
        - Families where this user is the sole remaining member are deleted
          entirely. Children are explicitly deleted if no members remain.
        - For families where other members remain, only the user's membership
          is removed.  If no members remain after removal, the family and its
          children are also cleaned up.
        - Finally the user record itself is deleted.
        """
        user = request.user
        memberships = list(
            Membership.objects.select_related('role', 'family').filter(user=user)
        )

        leader_memberships = [
            membership for membership in memberships
            if membership.role and membership.role.name == 'Leader'
        ]

        # Block deletion if the user is the only Leader but other members exist.
        for membership in leader_memberships:
            other_members = Membership.objects.filter(
                family=membership.family
            ).exclude(user=user)
            if other_members.exists():
                other_leader_exists = other_members.filter(role__name='Leader').exists()
                if not other_leader_exists:
                    return Response(
                        {
                            "detail": "Du bist der Leader. Gib deine Rolle weiter, bevor du dein Profil löschst."
                        },
                        status=status.HTTP_409_CONFLICT
                    )

        # Collect all affected family IDs before deleting memberships via user.delete().
        all_family_ids = [m.family_id for m in memberships if m.family_id]

        # Delete the user first (cascades Membership rows).
        user.delete()

        # Clean up families with zero members and delete their children profiles.
        cleanup_orphaned_families(all_family_ids)

        return Response(status=status.HTTP_204_NO_CONTENT)
    
from django.utils.http import urlsafe_base64_decode


# ---------------------------------------------------------------------------
# Email Verification & Password Management
# ---------------------------------------------------------------------------

class VerifyEmailView(APIView):
    """
    Activate a user account via the uid+token pair from the verification email.

    POST /api/v1/users/verify-email/
    Payload: { uid, token }
    """
    permission_classes = [AllowAny]

    def post(self, request):
        uidb64 = request.data.get("uid")
        token = request.data.get("token")

        try:
            uid = urlsafe_base64_decode(uidb64).decode()
            user = User.objects.get(pk=uid)
        except (TypeError, ValueError, OverflowError, User.DoesNotExist):
            return Response({"error": _("Invalid link.")}, status=status.HTTP_400_BAD_REQUEST)

        if default_token_generator.check_token(user, token):
            user.is_active = True  # Activate them!
            user.is_email_verified = True
            user.save()
            return Response({"message": _("Email verified successfully.")}, status=status.HTTP_200_OK)
        
        return Response({"error": _("Link expired.")}, status=status.HTTP_400_BAD_REQUEST)

class LoginView(APIView):
    """
    Authenticate with username + password and return a JWT access/refresh pair.

    POST /api/v1/users/login/
    Payload: { username, password, preferred_language? }
    """
    permission_classes = [AllowAny]

    def post(self, request):
        username = request.data.get("username")  
        password = request.data.get("password")
        lang = request.data.get("preferred_language")

        user = authenticate(username=username, password=password)

        if user is not None:
            if not user.is_active:
                return Response({"error": "Please verify your email first."}, status=status.HTTP_401_UNAUTHORIZED)
            
            if lang in ['de', 'en']:
                user.preferred_language = lang
                user.save(update_fields=['preferred_language'])
            
            # Generate JWT tokens instead of looking for Token.objects
            refresh = RefreshToken.for_user(user)
            return Response({
                'token': str(refresh.access_token), # This matches your Nuxt 'data.token'
                'refresh': str(refresh),
                'username': user.username,
                'preferred_language': user.preferred_language
            }, status=status.HTTP_200_OK)
        
        return Response({"error": "Invalid credentials"}, status=status.HTTP_401_UNAUTHORIZED)

class ResendActivationView(APIView):
    """
    Allows inactive users to request a new activation email.
    """
    permission_classes = [AllowAny]

    def post(self, request):
        email = request.data.get('email')

        if not email:
            return Response(
                {"error": _("Email address is required.")}, 
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            user = User.objects.get(email=email)
            
            # If user is already active, they don't need a new activation link
            if user.is_active:
                return Response(
                    {"error": _("This account is already verified. Please log in.")}, 
                    status=status.HTTP_400_BAD_REQUEST
                )

            # Generate fresh credentials
            uid = urlsafe_base64_encode(force_bytes(user.pk))
            token = default_token_generator.make_token(user)
            base_url = settings.FRONTEND_BASE_URL.rstrip('/')

            if user.preferred_language == 'en':
                verify_url = f"{base_url}/en/verify?uid={uid}&token={token}&email={email}"
                subject = "New Activation Link"
                message = (
                    f"Hi {user.username},\n\n"
                    f"You requested a new activation link. Please click below to verify your email:\n"
                    f"{verify_url}\n\n"
                    f"This link will expire soon."
                )
            else:
                verify_url = f"{base_url}/verify?uid={uid}&token={token}&email={email}"
                subject = "Neuer Aktivierungslink"
                message = (
                    f"Hallo {user.username},\n\n"
                    f"Du hast einen neuen Aktivierungslink angefordert. Bitte klicke hier:\n"
                    f"{verify_url}\n\n"
                    f"Dieser Link ist nur für kurze Zeit gültig."
                )

            send_mail(
                subject=subject,
                message=message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[email],
                fail_silently=False,
            )

            return Response(
                {"message": _("A new activation link has been sent to your email.")}, 
                status=status.HTTP_200_OK
            )

        except User.DoesNotExist:
            # Return a 404 so the user knows the email isn't in the system
            return Response(
                {"error": _("No account found with this email address.")}, 
                status=status.HTTP_404_NOT_FOUND
            )

class ChangePasswordView(APIView):
    """
    Change the authenticated user's password.

    POST /api/v1/users/change-password/
    Payload: { old_password, new_password }
    """
    permission_classes = [IsAuthenticated]

    def post(self, request, *args, **kwargs):
        serializer = ChangePasswordSerializer(data=request.data, context={'request': request})
        
        if serializer.is_valid():
            user = request.user
            user.set_password(serializer.validated_data['new_password'])
            user.save()
            return Response({"detail": "Password updated successfully."}, status=status.HTTP_200_OK)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

