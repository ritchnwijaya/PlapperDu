from django.db import models
from django.conf import settings
from children.models import Child
from app.media_paths import diary_image_upload_path

class DiaryEntry(models.Model):
    child = models.ForeignKey(Child, on_delete=models.CASCADE, related_name='diary_entries')
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    
    # The date the event happened (can be different from created_at if entered later)
    date = models.DateField()
    content = models.TextField()

    image = models.ImageField(upload_to=diary_image_upload_path, blank=True, null=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-date', '-created_at']
        verbose_name = "Diary Entry"
        verbose_name_plural = "Diary Entries"

    def __str__(self):
        return f"{self.date} - {self.child.name} ({self.author.username})"

