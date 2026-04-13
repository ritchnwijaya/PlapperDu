from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator
from content.models import LearningModule
from app.media_paths import challenge_icon_upload_path

# Added 'IN_PROGRESS' to track the active week

STATUS_CHOICES = (
    ('LOCKED', 'Locked'),
    ('UNLOCKED', 'Unlocked'), # Visible but not started
    ('IN_PROGRESS', 'In Progress'), # Started but not completed
    ('COMPLETED', 'Completed'),
)

class Challenge(models.Model):
    # Bilingual Title
    title_de = models.CharField(max_length=255, verbose_name="Titel (DE)", default="")
    title_en = models.CharField(max_length=255, verbose_name="Title (EN)", default="")
    
    # Bilingual Description (Optional)
    description_de = models.TextField(blank=True, verbose_name="Beschreibung (DE)")
    description_en = models.TextField(blank=True, verbose_name="Description (EN)")

    # Renamed from prerequisite_module to connected_module
    connected_module = models.ForeignKey(
        LearningModule, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True, 
        related_name='connected_challenges',
        verbose_name="Verknüpftes Lernmodul / Connected Module (Optional)"
    )
    
    # Calendar Week Logic (Limited 1-53)
    calendar_week = models.IntegerField(
        help_text="Calendar Week (1-53)",
        validators=[MinValueValidator(1), MaxValueValidator(53)],
        verbose_name="Kalenderwoche / Calendar Week"
    )
    year = models.IntegerField(
        null=True, blank=True, 
        help_text="e.g. 2024. If null, applies to any year",
        verbose_name="Jahr / Year (Optional)"
    )
    
    # Bilingual Instructions
    instructions_de = models.TextField(verbose_name="Anleitung (DE)", default="")
    instructions_en = models.TextField(verbose_name="Instructions (EN)", default="")
    
    # Media
    icon = models.ImageField(upload_to=challenge_icon_upload_path, blank=True, null=True, verbose_name="Icon")
    
    # Bilingual Tips / Expected Reaction
    tips_de = models.TextField(blank=True, verbose_name="Tipps (DE)")
    tips_en = models.TextField(blank=True, verbose_name="Tips (EN)")

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['year', 'calendar_week']
        verbose_name = "Herausforderung / Challenge"
        verbose_name_plural = "Herausforderungen / Challenges"

    def __str__(self):
        return f"KW {self.calendar_week}: {self.title_de} / {self.title_en}"


class UserChallengeProgress(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='challenge_progress')
    challenge = models.ForeignKey(Challenge, on_delete=models.CASCADE, related_name='user_completions')
    
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='UNLOCKED')

    # NEW: Tracks when the user clicked "Start"
    started_at = models.DateTimeField(null=True, blank=True)
    
    # Tracks when they finished the week
    completed_at = models.DateTimeField(null=True, blank=True)
    
    # Weekly Tracking - 7 Booleans for each day
    completed_mon = models.BooleanField(default=False, verbose_name="Mo")
    completed_tue = models.BooleanField(default=False, verbose_name="Di")
    completed_wed = models.BooleanField(default=False, verbose_name="Mi")
    completed_thu = models.BooleanField(default=False, verbose_name="Do")
    completed_fri = models.BooleanField(default=False, verbose_name="Fr")
    completed_sat = models.BooleanField(default=False, verbose_name="Sa")
    completed_sun = models.BooleanField(default=False, verbose_name="So")

    last_interaction_at = models.DateTimeField(null=True, blank=True)
    
    # Favorites
    is_favorite = models.BooleanField(default=False)
    
    # Active Selection for Extra Challenges (Is user currently working on this as 'Extra'?)
    is_active_selection = models.BooleanField(default=False) 
    selected_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        unique_together = ['user', 'challenge']





