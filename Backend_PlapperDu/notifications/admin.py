from django.contrib import admin, messages
from django.core.mail import send_mail
from django.conf import settings
from .models import Notification, NotificationShort, NotificationTemplate

@admin.register(NotificationShort)
class NotificationShortAdmin(admin.ModelAdmin):
    # What you see in the list view
    list_display = ('title_de', 'schedule', 'message_snippet')
    search_fields = ('title_de', 'message_de', 'title_en', 'message_en')

    fieldsets = (
        (None, {
            'fields': (('title_de', 'title_en'), ('message_de', 'message_en'))
        }),
        ('Zeitraum / Schedule (Optional)', {
            'description': 'Lass diese Felder leer, damit der Tipp das ganze Jahr über erscheint.',
            'fields': (('start_day', 'start_month'), ('end_day', 'end_month')),
        }),
    )

    def schedule(self, obj):
        if obj.start_month and obj.end_month:
            return f"{obj.start_day}.{obj.start_month}. bis {obj.end_day}.{obj.end_month}."
        return "Ganzjährig / All year"
    schedule.short_description = 'Zeitraum'
    
    # Custom method to show just a preview of the message in the table
    def message_snippet(self, obj):
        return obj.message_de[:50] + "..." if len(obj.message_de) > 50 else obj.message_de
    message_snippet.short_description = 'Inhalt Vorschau'

@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ('user', 'title', 'is_read', 'created_at')
    list_filter = ('is_read', 'created_at')
    search_fields = ('user__username', 'title', 'message')
    # Make these read-only so admins don't accidentally "falsify" logs
    readonly_fields = ('created_at',)
    
    # Optional: Organize the detail view nicely
    fieldsets = (
        ('Empfänger & Status', {
            'fields': ('user', 'is_read')
        }),
        ('Inhalt', {
            'fields': ('title', 'message')
        }),
        ('Zeitstempel', {
            'fields': ('created_at',),
        }),
    )

@admin.register(NotificationTemplate)
class NotificationTemplateAdmin(admin.ModelAdmin):
    list_display = ('code', 'subject_de', 'subject_en')
    actions = ['send_test_email']

    @admin.action(description="Send test email to myself")
    def send_test_email(self, request, queryset):
        # We use dummy data to show how placeholders look
        dummy_context = {
            'username': request.user.username,
            'module_de': 'BEISPIEL MODUL',
            'module_en': 'EXAMPLE MODULE',
            'step_de': 'BEISPIEL SCHRITT',
            'step_en': 'EXAMPLE STEP'
        }

        for template in queryset:
            try:
                # Format strings using our dummy data
                subject = f"TEST: {template.subject_de} | {template.subject_en}".format(**dummy_context)
                msg_de = template.body_de.format(**dummy_context)
                msg_en = template.body_en.format(**dummy_context)
                combined_msg = f"{msg_de}\n" + "-"*50 + f"\n{msg_en}"

                send_mail(
                    subject,
                    combined_msg,
                    settings.DEFAULT_FROM_EMAIL,
                    [request.user.email], # Sends to the Admin's email
                    fail_silently=False,
                )
                self.message_user(request, f"Test mail for '{template.code}' sent to {request.user.email}")
            except Exception as e:
                self.message_user(request, f"Error sending test: {str(e)}", level=messages.ERROR)

