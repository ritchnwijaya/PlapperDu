from django.db import models
from django.contrib.auth import get_user_model
from django.core.validators import MinValueValidator
from django.utils import timezone
from app.media_paths import (
    learning_module_thumbnail_upload_path,
    module_block_upload_path,
    quiz_option_a_video_upload_path,
    quiz_option_b_video_upload_path,
    quiz_option_c_video_upload_path,
    quiz_option_d_video_upload_path,
    quiz_question_video_upload_path,
)
User = get_user_model()

# Choices for ModuleStep Type 
STEP_CHOICES = (
    ('QUIZ', 'Quiz'),
    ('KNOWLEDGE', 'Knowledge/Wissensabfrage'),
    ('CONTENT', 'Learning Module/Lerninhalt'),
    ('TASK', 'Work Assignment/Arbeitsauftrag'),
)

class LearningModule(models.Model):
    """Parent container for a full learning module"""

    thumbnail = models.FileField(
        upload_to=learning_module_thumbnail_upload_path,
        blank=True,
        null=True,
        verbose_name="Module thumbnail / logo"
    )
    
    # Linked to the creator/admin
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)

    title_de = models.CharField(max_length=255, verbose_name="Titel (DE)")
    title_en = models.CharField(max_length=255, verbose_name="Title (EN)")
    description_de = models.TextField(blank=True, verbose_name="Beschreibung (DE)")
    description_en = models.TextField(blank=True, verbose_name="Description (EN)")
    
    is_required = models.BooleanField(default=True) # Pflicht- or Erweiterungsmodul
    order = models.IntegerField(default=1,validators=[MinValueValidator(1)]) # For ordering the modules
    
    def __str__(self):
        return f"{self.order}. {self.title_de} ({'Pflicht/Required' if self.is_required else 'Optional'})"
    
class UserModuleProgress(models.Model):
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="module_progress"
    )
    module = models.ForeignKey(
        LearningModule,
        on_delete=models.CASCADE,
        related_name="user_progress"
    )

    """ started_at = models.DateTimeField(auto_now_add=True) """
    started_at = models.DateTimeField(default=timezone.now, null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        unique_together = ("user", "module")
        ordering = ["started_at"]

    def __str__(self):
        return f"{self.user} -> {self.module} ({'done' if self.completed_at else 'in progress'})"



class ModuleStep(models.Model):
    """Represents one section (Quiz, Input, or Task) of a learning module."""
    
    module = models.ForeignKey(
        LearningModule, 
        on_delete=models.CASCADE, 
        related_name='steps' # Allows accessing steps from module: module.steps.all()
    )
    
    step_type = models.CharField(max_length=10, choices=STEP_CHOICES)
    order = models.IntegerField(default=1,validators=[MinValueValidator(1)]) # For ordering the steps (Quiz first, then Input, then Task)

    step_title_de = models.CharField(max_length=255, blank=True, verbose_name="Schritt Titel (DE)")
    step_title_en = models.CharField(max_length=255, blank=True, verbose_name="Step Title (EN)")

    sources = models.TextField(blank=True, null=True, verbose_name="Quellen / Sources")
    
    class Meta:
        ordering = ['order']

    def __str__(self):
        return f"{self.module.title_de} - Step {self.order} ({self.get_step_type_display()})"

class ContentBlock(models.Model):
    """
    A flexible content block belonging to a ModuleStep.
    Allows arbitrary sequences of text, images, audio, video.
    """

    BLOCK_TYPES = (
        ('text', 'Text'),
        ('milestone', 'Milestone (Tap to expand)'),
        ('image', 'Image/Bild'),
        ('audio', 'Audio'),
        ('video', 'Video'),
    )

    step = models.ForeignKey(
        ModuleStep,
        on_delete=models.CASCADE,
        related_name='blocks'
    )

    order = models.PositiveIntegerField(default=1,validators=[MinValueValidator(1)])
    block_type = models.CharField(max_length=10, choices=BLOCK_TYPES)

    # normal text blocks for paragraphs.
    text_de = models.TextField(blank=True, verbose_name="Inhalt Text (DE)")
    text_en = models.TextField(blank=True, verbose_name="Content Text (EN)")

    #extra info are for the milestones extra information
    extra_info_de = models.TextField(blank=True, null=True, verbose_name="Zusatzinfo (DE)") # <--- ADD THIS
    extra_info_en = models.TextField(blank=True, null=True, verbose_name="Extra Info (EN)")

    # Media file for image/audio/video blocks
    file = models.FileField(
        upload_to=module_block_upload_path,
        blank=True,
        null=True,
        verbose_name="Data (Bild(Image)/Audio/Video)"
    )

    class Meta:
        ordering = ['order']

    def __str__(self):
        return f"{self.step} - Block {self.order} ({self.block_type})"
    
class QuizQuestion(models.Model):
    """Represents a single question/answer block within a QUIZ ModuleStep."""
    class Meta:
        verbose_name = "Wissens-Check / Einführungsquiz"
        verbose_name_plural = "Wissens-Checks & Einführungquiz Questions"
        ordering = ['order']
    
    step = models.ForeignKey(
        ModuleStep,
        on_delete=models.CASCADE,
        related_name='questions', # Allows accessing questions from step: step.questions.all()
        limit_choices_to={'step_type__in': ['QUIZ', 'KNOWLEDGE']} # Only link to quiz steps
    )

    question_video = models.FileField(
        upload_to=quiz_question_video_upload_path,
        blank=True,
        null=True,
        verbose_name="Video for Question (optional)"
    )
    
    question_text_de = models.TextField(default="", verbose_name="Fragetext (DE)")
    question_text_en = models.TextField(default="", verbose_name="Question Text (EN)")
    order = models.IntegerField(default=1,validators=[MinValueValidator(1)])
    
    # For multiple choice, choices can be stored in a JSONField or similar structure later.
    option_a_de = models.CharField(max_length=255, default="", blank=True, null=True, verbose_name="Option A (DE)")
    option_a_en = models.CharField(max_length=255, default="", blank=True, null=True, verbose_name="Option A (EN)")
    
    option_b_de = models.CharField(max_length=255, default="", blank=True, null=True, verbose_name="Option B (DE)")
    option_b_en = models.CharField(max_length=255, default="", blank=True, null=True, verbose_name="Option B (EN)")
    
    option_c_de = models.CharField(max_length=255, default="", blank=True, null=True, verbose_name="Option C (DE)")
    option_c_en = models.CharField(max_length=255, default="", blank=True, null=True, verbose_name="Option C (EN)")

    option_d_de = models.CharField(max_length=255, default="", blank=True, null=True, verbose_name="Option D (DE)")
    option_d_en = models.CharField(max_length=255, default="", blank=True, null=True, verbose_name="Option D (EN)")

    video_option_a = models.FileField(upload_to=quiz_option_a_video_upload_path, blank=True, null=True)
    video_option_b = models.FileField(upload_to=quiz_option_b_video_upload_path, blank=True, null=True)
    video_option_c = models.FileField(upload_to=quiz_option_c_video_upload_path, blank=True, null=True)
    video_option_d = models.FileField(upload_to=quiz_option_d_video_upload_path, blank=True, null=True)
    
    ANSWER_CHOICES = [
        ('A', 'Option A'),
        ('B', 'Option B'),
        ('C', 'Option C'),
        ('D', 'Option D'),
    ]

    correct_answer = models.CharField(
        max_length=1, 
        choices=ANSWER_CHOICES, 
        default='A',
        verbose_name="Correct Option Key"
    )

    def __str__(self):
        return f"Q{self.order}: {self.question_text_de[:30]}..."
    
class TaskStep(ModuleStep):
    class Meta:
        proxy = True
        verbose_name = "Arbeitsauftrag/Work Assignment"

class TaskContent(models.Model):
    """
    Detailed content for a Work Assignment (Task).
    Stores the introduction and specific sub-sections.
    """
    step = models.OneToOneField(
        ModuleStep, 
        on_delete=models.CASCADE, 
        related_name='task_details',
        limit_choices_to={'step_type': 'TASK'}
    )
    
    # The "Introduction Sentence"
    intro_de = models.TextField(blank=True, verbose_name="Einleitungssatz (DE)")
    intro_en = models.TextField(blank=True, verbose_name="Introduction Sentence (EN)")

    def __str__(self):
        return f"Task Content for {self.step.step_title_de}"

class TaskSection(models.Model):
    """
    Sub-sections within a Task (e.g., 'What to observe', 'What to write down').
    """
    task_content = models.ForeignKey(
        ModuleStep, 
        on_delete=models.CASCADE, 
        related_name='task_sections'
    )
    order = models.PositiveIntegerField(default=1, validators=[MinValueValidator(1)])
    
    header_de = models.CharField(max_length=255, verbose_name="Überschrift (DE)")
    header_en = models.CharField(max_length=255, verbose_name="Heading (EN)")
    
    body_de = models.TextField(blank=True, verbose_name="Inhalt/Anleitung (DE)")
    body_en = models.TextField(blank=True, verbose_name="Body/Instructions (EN)")

    class Meta:
        ordering = ['order']



class ModuleCompletion(models.Model):
    """Records that a user completed the quiz for a LearningModule."""

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='module_completions'
    )
    module = models.ForeignKey(
        LearningModule,
        on_delete=models.CASCADE,
        related_name='completions'
    )
    completed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['user', 'module']
        ordering = ['-completed_at']

    def __str__(self):
        return f"{self.user.username} completed {self.module.title} on {self.completed_at.isoformat()}"
    
class UserStepProgress(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='step_progress')
    step = models.ForeignKey(ModuleStep, on_delete=models.CASCADE, related_name='user_progress')
    """ started_at = models.DateTimeField(auto_now_add=True) """
    started_at = models.DateTimeField(default=timezone.now, null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        unique_together = ('user', 'step') # User can only complete a step once
        verbose_name = "User Step Progress"
        verbose_name_plural = "User Step Progress"

    def __str__(self):
        return f"{self.user.username} done with {self.step}"



