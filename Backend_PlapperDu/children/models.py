"""
Child profile model.

Each child belongs to exactly one Family (FK).  When a family is deleted
(e.g. because all members left), its children are cascade-deleted
automatically by the database.
"""

from django.db import models

from families.models import Family
from app.media_paths import child_avatar_upload_path


class Child(models.Model):
    """A child profile within a family, tracked for language development."""
    name = models.CharField(max_length=100)
    family = models.ForeignKey(
        Family,
        on_delete=models.CASCADE, 
        related_name='children',
        null=True,  # Optional: allows existing children to not crash migration
        blank=True
    )
    birthdate = models.DateField(blank=True, null=True)
    age_in_months = models.PositiveIntegerField(blank=True, null=True)
    gender = models.CharField(max_length=10, choices=[('M', 'Male'), ('F', 'Female')], blank=True)
    languages = models.JSONField(default=list, blank=True)
    main_language = models.CharField(max_length=50, blank=True)
    avatar = models.ImageField(upload_to=child_avatar_upload_path, blank=True, null=True)
    language_phase = models.CharField(max_length=50, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    # is_active removed - moved to families.Membership.current_child

    class Meta:
        verbose_name = "Child"
        verbose_name_plural = "Children"

    def __str__(self):
        return self.name



