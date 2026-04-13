from django.db import models
from django.contrib.auth.models import AbstractUser
from django.contrib.auth.base_user import BaseUserManager
from django.dispatch import receiver
from django_rest_passwordreset.signals import reset_password_token_created
from django.core.mail import send_mail
from django.conf import settings
from app.media_paths import user_avatar_upload_path

# --- 1. USER MANAGER ---

class UserManager(BaseUserManager):
    use_in_migrations = True

    def _create_user(self, email, password, username=None, **extra_fields):
        if not email:
            raise ValueError("Users require an email field")
        email = self.normalize_email(email)
        user = self.model(email=email, username=username, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_user(self, email, password=None, username=None, **extra_fields):
        extra_fields.setdefault("is_staff", False)
        extra_fields.setdefault("is_superuser", False)
        return self._create_user(email, password, username, **extra_fields)

    def create_superuser(self, email, password, username=None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("is_active", True)

        if username is None:
            username = email.split('@')[0] 
        return self._create_user(email, password, username, **extra_fields)

# --- 2. USER MODEL ---
class User(AbstractUser):
    # Core Fields
    email = models.EmailField(unique=True)
    username = models.CharField(max_length=150, unique=True, null=True, blank=True)
    
    # Profile Fields
    full_name = models.CharField(max_length=100, blank=True, null=True)
    role = models.CharField(max_length=50, blank=True, null=True)
    avatar = models.ImageField(upload_to=user_avatar_upload_path, null=True, blank=True)

    preferred_language = models.CharField(
        max_length=2, 
        choices=[('de', 'Deutsch'), ('en', 'English')], 
        default='de'
    )

    # Status Flags
    is_active = models.BooleanField(default=False) 
    is_email_verified = models.BooleanField(default=False)
    
    # Session State
    active_family = models.ForeignKey(
        'families.Family',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='users_active_in'
    )

    # Onboarding Tracking
    has_completed_parent_onboarding = models.BooleanField(default=False)
    has_completed_child_onboarding = models.BooleanField(default=False)
    parent_onboarding_completed_at = models.DateTimeField(null=True, blank=True)
    child_onboarding_completed_at = models.DateTimeField(null=True, blank=True)

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True, null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True, null=True, blank=True)

    # Notifications
    weekly_reminders_enabled = models.BooleanField(
        default=True, 
        verbose_name="wöchentliche Erinnerung / Weekly Reminder"
    )
    task_reminders_enabled = models.BooleanField(
        default=True, 
        verbose_name=" Aufgaben-Erinnerung / Task Reminder"
    )
    daily_shorts_enabled = models.BooleanField(
        default=True, 
        verbose_name=" Tägliche Shorts / Daily Tips"
    )
    last_reminder_sent = models.DateTimeField(
        null=True, 
        blank=True,
        help_text="The last time any automated reminder was sent to this user."
    )

    # Time Machine dev tool to skip/go back in time
    simulated_date = models.DateField(null=True, blank=True, help_text="Development only: Overrides 'now' for this user to test time-based features.")
    
    # Challenges Start Date
    challenges_start_date = models.DateField(null=True, blank=True, verbose_name="Challenges Start Date")

    objects = UserManager()

    USERNAME_FIELD = "username"
    REQUIRED_FIELDS = ["email"]

    def __str__(self):
        return self.username or self.email
        
# --- 3. SIGNALS ---
@receiver(reset_password_token_created)
def password_reset_token_created(sender, instance, reset_password_token, *args, **kwargs):
    base_url = getattr(settings, 'FRONTEND_BASE_URL').rstrip('/')
    user = reset_password_token.user
    token = reset_password_token.key

    if user.preferred_language == 'en':
        reset_url = f"{base_url}/en/password/reset?token={token}"
        subject = "Password Reset Request"
        body = (
            f"Hi {user.username},\n\n"
            f"You requested a password reset. Please click the link below to set a new password:\n"
            f"{reset_url}\n\n"
            f"If you did not request this, please ignore this email."
        )
    else:
        reset_url = f"{base_url}/password/reset?token={token}"
        subject = "Passwort zurücksetzen"
        body = (
            f"Hallo {user.username},\n\n"
            f"Du hast angefordert, dein Passwort zurückzusetzen. Bitte klicke auf den folgenden Link:\n"
            f"{reset_url}\n\n"
            f"Falls du dies nicht angefordert hast, ignoriere diese E-Mail bitte."
        )

    send_mail(
        subject=subject,
        message=body,
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[user.email],
        fail_silently=False,
    )


