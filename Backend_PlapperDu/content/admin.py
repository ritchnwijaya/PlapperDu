from django.contrib import admin
from .models import ContentBlock, LearningModule, UserModuleProgress, ModuleStep, QuizQuestion, TaskStep, TaskSection, TaskContent,UserStepProgress

# 1. Define Inlines (Nested Forms)

class QuizQuestionInline(admin.TabularInline):
    """Allows adding questions directly inside the ModuleStep form."""
    model = QuizQuestion
    extra = 1 # Show 1 extra empty form by default
    fields = ['order', ('question_text_de', 'question_text_en'), 'question_video',('option_a_de', 'option_a_en'), ('option_b_de', 'option_b_en'),('option_c_de', 'option_c_en'),('option_d_de', 'option_d_en'), 'video_option_a', 'video_option_b', 'video_option_c', 'video_option_d', 'correct_answer']

class ContentBlockInline(admin.StackedInline):
    model = ContentBlock
    extra = 1
    fields = [
        'order',
        'block_type',
        ('text_de', 'text_en'),
        'extra_info_de', 'extra_info_en',
        'file',
    ]

class ModuleStepInline(admin.StackedInline):
    """Allows adding steps directly inside the LearningModule form."""
    model = ModuleStep
    extra = 1
    # Use 'StackedInline' for a bigger, clearer form layout
    
    # Define which fields are shown

    fields = [
        'order', 
        ('step_title_de', 'step_title_en'), # Group language fields
        'step_type','sources'
    ]

@admin.register(UserModuleProgress)
class UserModuleProgressAdmin(admin.ModelAdmin):
    list_display = ("user", "module", "started_at", "completed_at")
    list_filter = ("completed_at",)
    
    fields = ["user", "module", "started_at", "completed_at"]

# Register Models with Custom Admin Classes
@admin.register(LearningModule)
class LearningModuleAdmin(admin.ModelAdmin):
    """Admin interface for managing modules and their nested steps."""
    list_display = ('title_de', 'is_required', 'order', 'created_by')
    list_filter = ('is_required',)
    search_fields = ('title_de',)
    fields = [('title_de', 'title_en'), ('description_de', 'description_en'), 'thumbnail', 'is_required', 'order', 'created_by']
    inlines = [ModuleStepInline] # NESTED: Allows editing steps here

@admin.register(ModuleStep)
class ModuleStepAdmin(admin.ModelAdmin):
    """Admin interface for managing individual steps, including nested questions."""
    list_display = ('step_title_de', 'module', 'step_type', 'order')
    list_filter = ('step_type', 'module',)
    
    # Include the QuizQuestionInline only if the step type is QUIZ, requires extra setup, 
    # but for simplicity, we attach it here and rely on the admin's logic
    inlines = [ContentBlockInline, QuizQuestionInline]

    all_fields = [
        'module', 'order', ('step_title_de', 'step_title_en'), 'step_type', 'sources',
    ]

    def get_fields(self, request, obj=None):
        return self.all_fields

    def has_add_permission(self, request):
        return False

@admin.register(QuizQuestion)
class QuizQuestionAdmin(admin.ModelAdmin):
    """Admin interface for managing questions."""
    list_display = ('question_text_de', 'get_step_type', 'step', 'order', 'question_video')
    list_filter = ('step__step_type', 'step__module')

    def get_step_type(self, obj):
        return obj.step.get_step_type_display()
    get_step_type.short_description = 'Step Type'

    fieldsets = (
        (None, {
            'fields': ('step', 'order', ('question_text_de', 'question_text_en'), 'question_video')
        }),
        ('Text Options', {
            'fields': (
                ('option_a_de', 'option_a_en'),
                ('option_b_de', 'option_b_en'),
                ('option_c_de', 'option_c_en'),
                ('option_d_de', 'option_d_en'),
            ),
            'description': 'Fill these out if you want a text-based quiz.'
        }),
        ('Video Options', {
            'fields': (
                ('video_option_a', 'video_option_b'),
                ('video_option_c', 'video_option_d'),
            ),
            'description': 'Upload 4 videos here for a video-choice quiz.'
        }),
        ('Correct Answer', {
            'fields': ('correct_answer',),
        }),
    )

    """ fields = [
        'step', 
        'order', 
        ('question_text_de', 'question_text_en'),
        'question_video',
        ('option_a_de', 'option_a_en'),
        ('option_b_de', 'option_b_en'),
        ('option_c_de', 'option_c_en'),
        ('option_d_de', 'option_d_en'),
        'correct_answer'
    ] """

# 1. Inline for the sub-sections (the specific tasks)
class TaskSectionInline(admin.TabularInline):
    model = TaskSection
    extra = 1
    fields = ['order', ('header_de', 'header_en'), ('body_de', 'body_en')]
    verbose_name = "Task Section / Aufgabe"

# 2. Inline for the Introduction Sentence
class TaskContentInline(admin.StackedInline):
    model = TaskContent
    extra = 1
    max_num = 1  # You only need one introduction per step
    fields = [('intro_de', 'intro_en')]
    verbose_name = "Task Introduction / Einleitung"

# 3. The Main TaskStep Admin
@admin.register(TaskStep)
class TaskStepAdmin(admin.ModelAdmin):
    list_display = ("step_title_de", "module", "order")
    list_filter = ("module",)
    search_fields = ("step_title_de", "step_title_en")
    inlines = [TaskContentInline, TaskSectionInline]

    fields = (
        "module",
        "order",
        ("step_title_de", "step_title_en"),
    )

    def get_queryset(self, request):
        # Only show steps that are actually Tasks
        return super().get_queryset(request).filter(step_type="TASK")

    def save_model(self, request, obj, form, change):
        # Ensure it stays a TASK type regardless of what happens
        obj.step_type = "TASK" 
        super().save_model(request, obj, form, change)


@admin.register(UserStepProgress)
class UserStepProgressAdmin(admin.ModelAdmin):
    list_display = ('user', 'step', 'started_at', 'completed_at')
    list_filter = ('step__module', 'started_at','completed_at')
    fields = ["user", "step", "started_at", "completed_at"]
    search_fields = ('user__username', 'step__step_title_de')


