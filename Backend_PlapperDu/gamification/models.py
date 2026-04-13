from django.db import models
from django.conf import settings
from app.media_paths import milestone_icon_upload_path

class MilestoneCategory(models.TextChoices):
    MODULE = 'MODULE', 'Lernmodul'
    VOCABULARY = 'VOCABULARY', 'Wortschatz'
    SENTENCES = 'SENTENCES', 'Sätze'
    DIARY = 'DIARY', 'Tagebuch'
    EXERCISE = 'EXERCISE', 'Übung'
    STREAK = 'STREAK', 'Übungsserie'
    ASSESSMENT = 'ASSESSMENT', 'Sprachtest'

class Milestone(models.Model):
    category = models.CharField(max_length=20, choices=MilestoneCategory.choices)
    level = models.IntegerField(default=1, help_text="1, 2, 3... used for badges like 'Expert Lvl 1'")
    title_de = models.CharField(max_length=100, help_text="e.g. 'Ein wahrer Sprachexperte'")
    title_en = models.CharField(max_length=100, help_text="e.g. 'A true speaking expert'", default="", blank=True)
    description_de = models.TextField(help_text="e.g. 'Schließe das 1. Kapitel ab'")
    description_en = models.TextField(help_text="e.g. 'Finish the first module'",default="", blank=True)
    
    # Logic Configuration
    target_value = models.IntegerField(help_text="For Vocab/Diary: Count (e.g. 10). For Module: The Module ID.")
    
    icon = models.ImageField(upload_to=milestone_icon_upload_path, null=True, blank=True)
    order = models.PositiveIntegerField(default=0, help_text="Global sorting order")

    class Meta:
        ordering = ['category', 'target_value']

    def __str__(self):
        return f"[{self.category}] {self.title_de} (Lvl {self.level})"

# Track earned badges (Optional, but good for 'Date Earned' history)
class UserBadge(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='badges')
    milestone = models.ForeignKey(Milestone, on_delete=models.CASCADE)
    earned_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'milestone')

