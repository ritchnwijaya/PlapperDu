from rest_framework import serializers
from .models import ContentBlock, LearningModule, ModuleStep, QuizQuestion, TaskContent, TaskSection


def build_media_url(request, media_file):
    if not media_file or not hasattr(media_file, 'url'):
        return None
    if request is None:
        return media_file.url
    return request.build_absolute_uri(media_file.url)

def get_translated_field(instance, field_name, request):
    """
    Resolve localized fields strictly from explicit `?lang=en|de`.
    Browser language headers are intentionally ignored for deterministic API output.
    """
    lang_code = 'de'

    if request is not None:
        # Support DRF Request and plain Django request objects.
        params = getattr(request, 'query_params', request.GET)
        explicit = params.get('lang')
        if explicit in ('en', 'de'):
            lang_code = explicit

    suffix = '_en' if lang_code == 'en' else '_de'
    translated_field = f'{field_name}{suffix}'
    fallback_field = f'{field_name}_en'

    value = getattr(instance, translated_field, None)
    # Fall back to English when localized content is missing or empty.
    if not value:
        value = getattr(instance, fallback_field, '')

    return value


class QuizQuestionSerializer(serializers.ModelSerializer):
    """Serializer for individual quiz questions within a ModuleStep."""
    question_video_url = serializers.SerializerMethodField()
    question_text = serializers.SerializerMethodField()
    option_a = serializers.SerializerMethodField()
    option_b = serializers.SerializerMethodField()
    option_c = serializers.SerializerMethodField()
    option_d = serializers.SerializerMethodField()
    video_option_a_url = serializers.SerializerMethodField()
    video_option_b_url = serializers.SerializerMethodField()
    video_option_c_url = serializers.SerializerMethodField()
    video_option_d_url = serializers.SerializerMethodField()

    class Meta:
        model = QuizQuestion
        # Exclude 'step' and 'correct_answer' on initial display;
        fields = ['id', 'order', 'question_text', 'question_video_url', 'option_a', 'option_b', 'option_c', 'option_d', 'video_option_a_url', 'video_option_b_url', 'video_option_c_url', 'video_option_d_url','correct_answer']
        read_only_fields = ['id', 'order','question_video_url'] 

    def get_question_video_url(self, instance):
        return build_media_url(self.context.get('request'), instance.question_video)
    
    def get_question_text(self, instance):
        return get_translated_field(instance, 'question_text', self.context.get('request'))

    def get_option_a(self, instance):
        return get_translated_field(instance, 'option_a', self.context.get('request'))

    def get_option_b(self, instance):
        return get_translated_field(instance, 'option_b', self.context.get('request'))

    def get_option_c(self, instance):
        return get_translated_field(instance, 'option_c', self.context.get('request'))
    
    def get_option_d(self, instance):
        return get_translated_field(instance, 'option_d', self.context.get('request'))
    
    def get_video_option_a_url(self, instance):
        return build_media_url(self.context.get('request'), instance.video_option_a)
    
    def get_video_option_b_url(self, instance):
        return build_media_url(self.context.get('request'), instance.video_option_b)
    
    def get_video_option_c_url(self, instance):
        return build_media_url(self.context.get('request'), instance.video_option_c)
    
    def get_video_option_d_url(self, instance):
        return build_media_url(self.context.get('request'), instance.video_option_d)

class ContentBlockSerializer(serializers.ModelSerializer):
    text = serializers.SerializerMethodField()
    extra_info = serializers.SerializerMethodField()
    file_url = serializers.SerializerMethodField()

    class Meta:
        model = ContentBlock
        fields = ['id', 'order', 'block_type', 'text', 'extra_info','file_url']

    def get_text(self, instance):
        request = self.context.get('request')
        return get_translated_field(instance, 'text', request)
    
    def get_extra_info(self, instance):
        request = self.context.get('request')
        return get_translated_field(instance, 'extra_info', request)

    def get_file_url(self, instance):
        return build_media_url(self.context.get('request'), instance.file)

class TaskSectionSerializer(serializers.ModelSerializer):
    header = serializers.SerializerMethodField()
    body = serializers.SerializerMethodField()

    class Meta:
        model = TaskSection
        fields = ['id', 'order', 'header', 'body']

    def get_header(self, instance):
        return get_translated_field(instance, 'header', self.context.get('request'))
    
    def get_body(self, instance):
        return get_translated_field(instance, 'body', self.context.get('request'))

class TaskContentSerializer(serializers.ModelSerializer):
    intro = serializers.SerializerMethodField()
    sections = TaskSectionSerializer(many=True, read_only=True)

    class Meta:
        model = TaskContent
        fields = ['intro', 'sections']

    def get_intro(self, instance):
        return get_translated_field(instance, 'intro', self.context.get('request'))

class ModuleStepSerializer(serializers.ModelSerializer):
    """Serializer for a single section/page (Quiz, Content, or Task)."""

    questions = QuizQuestionSerializer(many=True, required=False) 

    step_type_display = serializers.CharField(source='get_step_type_display', read_only=True)

    step_title = serializers.SerializerMethodField()
    task_details = TaskContentSerializer(read_only=True)
    task_sections = TaskSectionSerializer(many=True, read_only=True)

    blocks = ContentBlockSerializer(many=True, read_only=True)
    is_started = serializers.SerializerMethodField()
    is_completed = serializers.SerializerMethodField()
    is_locked = serializers.BooleanField(read_only=True)

    class Meta:
        model = ModuleStep
        fields = [
            'id', 'order', 'step_title', 'step_type', 'step_type_display', 'sources',
            'task_details',
            'task_sections',
            'questions', 
            'blocks',
            'is_started',
            'is_completed',
            'is_locked'
        ]
        read_only_fields = ['id', 'order', 'step_type_display', 'is_locked']

    def get_step_title(self, instance):
        return get_translated_field(instance, 'step_title', self.context.get('request'))
    
    def get_is_completed(self, instance):
        # Value is annotated in the view query for this user.
        return getattr(instance, 'is_completed_by_user', False)

    def get_is_started(self, instance):
        # Value is annotated in the view query for this user.
        return getattr(instance, 'is_started_by_user', False)

class LearningModuleSerializer(serializers.ModelSerializer):
    """Main Serializer for the module overview and detail."""

    steps = ModuleStepSerializer(many=True, required=False)
    thumbnail_url = serializers.SerializerMethodField()
    
    title = serializers.SerializerMethodField()
    description = serializers.SerializerMethodField()

    class Meta:
        model = LearningModule
        fields = [
            'id', 'order', 'title', 'description', 'is_required', 'thumbnail_url',
            'steps' # Nested module steps
        ]
        read_only_fields = ['id', 'order']

    def get_title(self, instance):
        return get_translated_field(instance, 'title', self.context.get('request'))
    
    def get_description(self, instance):
        return get_translated_field(instance, 'description', self.context.get('request'))
    
    def get_thumbnail_url(self, instance):
        return build_media_url(self.context.get('request'), instance.thumbnail)

from .models import ModuleCompletion

class ModuleCompletionSerializer(serializers.ModelSerializer):
    """Serializer to record or display a user's completion of a module quiz."""

    user = serializers.PrimaryKeyRelatedField(read_only=True)
    module_title = serializers.CharField(source='module.title', read_only=True)

    class Meta:
        model = ModuleCompletion
        fields = ['id', 'user', 'module', 'module_title', 'completed_at']
        read_only_fields = ['id', 'user', 'module_title', 'completed_at']
        



