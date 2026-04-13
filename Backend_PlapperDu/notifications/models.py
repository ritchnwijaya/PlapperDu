from django.db import models
from django.conf import settings
from django.core.exceptions import ValidationError

class NotificationShort(models.Model):
    """The templates created by Admin for Case 4"""
    title_de = models.CharField(max_length=255, default="Gut zu wissen! 💡")
    title_en = models.CharField(max_length=255, default="Good to know! 💡")
    message_de = models.TextField()
    message_en = models.TextField()
    start_month = models.PositiveSmallIntegerField(null=True, blank=True, help_text="1=January, 12=December")
    start_day = models.PositiveSmallIntegerField(null=True, blank=True,help_text="Day: 1-31")
    end_month = models.PositiveSmallIntegerField(null=True, blank=True, help_text="1=January, 12=December")
    end_day = models.PositiveSmallIntegerField(null=True, blank=True, help_text="Day: 1-31")

    def clean(self):
        """Validates that months are 1-12 and days are 1-31."""
        
        # Check Months
        for field, value in [('start_month', self.start_month), ('end_month', self.end_month)]:
            if value is not None and (value < 1 or value > 12):
                raise ValidationError({field: "Der Monat muss zwischen 1 und 12 liegen."})

        # Check Days
        for field, value in [('start_day', self.start_day), ('end_day', self.end_day)]:
            if value is not None and (value < 1 or value > 31):
                raise ValidationError({field: "Der Tag muss zwischen 1 und 31 liegen."})

        # Ensure that if a month is set, a day is also set (and vice-versa)
        if (self.start_month and not self.start_day) or (self.start_day and not self.start_month):
            raise ValidationError("Start-Monat und Start-Tag müssen zusammen angegeben werden.")

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    class Meta:
        verbose_name = "Täglicher Short"
        verbose_name_plural = "Tägliche Shorts"

class Notification(models.Model):
    """The actual messages sent to users (Cases 1-4)"""
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='notifications')
    title = models.CharField(max_length=255)
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

class NotificationTemplate(models.Model):
    # Use slugs like 'welcome', 'next-module', 'step-reminder'
    code = models.CharField(max_length=50, unique=True, help_text="Unique code to identify the reminder type")
    
    subject_de = models.CharField(max_length=255)
    subject_en = models.CharField(max_length=255)
    
    body_de = models.TextField(help_text="Nutze {username}, {module_de}, und {step_de} als Placeholders")
    body_en = models.TextField(help_text="Use {username}, {module_en}, and {step_en} as placeholders")

    def __str__(self):
        return f"Template: {self.code}"