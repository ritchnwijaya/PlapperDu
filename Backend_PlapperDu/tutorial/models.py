from django.db import models
from app.media_paths import tutorial_image_upload_path

class TutorialScreen(models.Model):
    title = models.CharField(max_length=100)
    order = models.PositiveIntegerField(default=0)
    
    route_path = models.CharField(max_length=100, blank=True, null=True, help_text="e.g. /dashboard")
    target_element_id = models.CharField(max_length=100, blank=True, null=True, help_text="e.g. nav-learn")
    
    action_hint = models.CharField(
        max_length=150, 
        blank=True, 
        null=True, 
        help_text="Text shown when pointing (DE), e.g. 'Öffne den Lernbereich'"
    )

    action_hint_en = models.CharField(
        max_length=150, 
        blank=True, 
        null=True, 
        help_text="Text shown when pointing (EN), e.g. 'Open Learning Area'"
    )

    header_icon = models.CharField(max_length=20, default='👋', help_text="Emoji for the chat avatar")
    hint_emoji = models.CharField(max_length=20, default='👇', help_text="Direction of the finger")

    GROUP_CHOICES = [
        ('onboarding', 'Onboarding Flow'),
        ('challenges', 'Challenges Feature'),
        ('progress', 'Progress Feature'),
        ('diary', 'Diary Feature'),
        ('lists', 'Wortlisten Feature'),   
        ('assessments', 'Tests Feature'), 
    ]
    group = models.CharField(
        max_length=20, 
        choices=GROUP_CHOICES, 
        default='onboarding',
        help_text="Defines when this tutorial should be shown"
    )

    class Meta:
        ordering = ['group', 'order']

    def __str__(self):
        return f"{self.title} ({self.group})"


class TutorialMessage(models.Model):
    TYPE_CHOICES = [
        ('TEXT', 'Text'),
        ('IMAGE', 'Image'),
    ]

    screen = models.ForeignKey(TutorialScreen, related_name='messages', on_delete=models.CASCADE)
    
    type = models.CharField(max_length=10, choices=TYPE_CHOICES, default='TEXT')
    image = models.ImageField(upload_to=tutorial_image_upload_path, blank=True, null=True)
    
    content = models.TextField(blank=True, help_text="Text content DE (HTML allowed)")
    
    content_en = models.TextField(blank=True, help_text="Text content EN (HTML allowed)")

    order = models.PositiveIntegerField(default=0)
    delay_ms = models.PositiveIntegerField(default=1000)

    class Meta:
        ordering = ['order']