from django.core.management.base import BaseCommand
from django.db.models import Count, Q, F
from django.utils.timezone import now
from django.conf import settings
from datetime import timedelta
from django.core.mail import send_mail
from django.contrib.auth import get_user_model
from content.models import UserStepProgress, UserModuleProgress, LearningModule
from notifications.models import Notification,NotificationShort, NotificationTemplate

User = get_user_model()

class Command(BaseCommand):

    def get_template_content(self, code, context, user):
        try:
            template = NotificationTemplate.objects.get(code=code)

            if user.preferred_language == 'en':
                subject = template.subject_en.format(**context)
                message = template.body_en.format(**context)
            else:
                subject = template.subject_de.format(**context)
                message = template.body_de.format(**context)

            return subject, message
        except NotificationTemplate.DoesNotExist:
            self.stdout.write(self.style.ERROR(f"Template '{code}' missing in Admin!"))
            return None, None
        
    def add_arguments(self, parser):
        parser.add_argument('--mode', type=str, help='weekly or daily')

    def handle(self, *args, **options):
        mode = options.get('mode')
        today_date = now().date()

        if mode == 'weekly':
        
            # Case 1: Module 1 New User Reminder
            # Unlocked at signup. Reminder sent 3 days after joining if Module 1 isn't done.
            signup_threshold = today_date - timedelta(days=3)

            new_users = User.objects.filter(
                Q(last_reminder_sent__isnull=True) | Q(last_reminder_sent__date__lt=today_date),
                date_joined__date__lte=signup_threshold,
                weekly_reminders_enabled=True
            )
            first_module = LearningModule.objects.order_by('order').first()

            if first_module:
                for user in new_users:
                    completed_first = UserModuleProgress.objects.filter(
                        user=user, 
                        module=first_module, 
                        completed_at__isnull=False
                    ).exists()

                    if not completed_first:
                        self.send_reminder(user, first_module)

            # Case 2: Module 2 and above reminder
            # Unlocked 7 days after previous completion. 
            # Reminder sent 3 days after unlock (Total 10 days since previous completion).
            unlock_threshold = today_date - timedelta(days=10)
            
            # Find progress records finished exactly 10 days ago
            past_completions = UserModuleProgress.objects.filter(
                Q(user__last_reminder_sent__isnull=True) | Q(user__last_reminder_sent__date__lt=today_date),
                completed_at__date__lte=unlock_threshold,
                user__weekly_reminders_enabled=True
            )

            for progress in past_completions:
                # Find the module immediately following the one they finished
                next_mod = LearningModule.objects.filter(
                    order__gt=progress.module.order
                ).order_by('order').first()

                if next_mod:
                    # Double check they haven't finished the next one already
                    already_done = UserModuleProgress.objects.filter(
                        user=progress.user, 
                        module=next_mod, 
                        completed_at__isnull=False
                    ).exists()
                    
                    if not already_done:
                        self.send_reminder(progress.user, next_mod)

            # Case 3 : Module Reminder + Learning steps which aren't finished yet
            # Target: Tasks started 2 days ago but not finished
            task_threshold = today_date - timedelta(days=2)

            unfinished_progress = UserStepProgress.objects.filter(
                Q(user__last_reminder_sent__isnull=True) | Q(user__last_reminder_sent__date__lt=today_date),
                started_at__date__lte=task_threshold,
                completed_at__isnull=True,
                user__task_reminders_enabled=True,
            ).select_related('step', 'step__module', 'user')

            for progress in unfinished_progress:
                user = progress.user
                step = progress.step
                module = step.module
                self.send_step_reminder(user, module, step)

        
        if mode == 'daily':

            # Case 4: Daily Reminder during the Compulsary Module
            total_required = LearningModule.objects.filter(is_required=True).count()
            users_to_remind = User.objects.annotate(
                completed_required_count=Count(
                    'module_progress', 
                    filter=Q(module_progress__module__is_required=True, 
                            module_progress__completed_at__isnull=False)
                )
            ).filter(
                completed_required_count__lt=total_required,
                daily_shorts_enabled=True
            )

            for user in users_to_remind:
                self.send_daily_short(user)

    def send_reminder(self, user, module):

        context = {
            'username': user.username,
            'module_de': module.title_de,
            'module_en': module.title_en
        }

        subject, message = self.get_template_content('next-module', context, user)
        
        if subject and message:
            send_mail(subject, message, settings.DEFAULT_FROM_EMAIL, [user.email])
            Notification.objects.create(user=user, title=subject, message=message)
            
            user.last_reminder_sent = now()
            user.save(update_fields=['last_reminder_sent'])

    def send_daily_short(self, user):

        now_dt = now()
        m = now_dt.month
        d = now_dt.day

        seasonal_tips = NotificationShort.objects.filter(
            start_month__isnull=False,
            start_month__lte=m, end_month__gte=m,
            start_day__lte=d, end_day__gte=d
        )

        if seasonal_tips.exists():
            # Prioritize these!
            tips = seasonal_tips.order_by('?').first()
        else:
            # Tier 2: Fallback to General tips (where month is NULL)
            general_tips = NotificationShort.objects.filter(start_month__isnull=True)
            
            # To avoid repeats, we can exclude the last 3 notifications the user received
            last_notif_titles = Notification.objects.filter(user=user).values_list('title', flat=True)[:3]
            
            tips = general_tips.exclude(
                Q(title_de__in=last_notif_titles) | Q(title_en__in=last_notif_titles)
            ).order_by('?').first() or general_tips.order_by('?').first()
        if tips:
            if user.preferred_language == 'en':
                title = tips.title_en
                message = tips.message_en
            else:
                title = tips.title_de
                message = tips.message_de

            # 3. Create the notification in the user's bell drawer
            Notification.objects.create(
                user=user,
                title=title,
                message=message,
                is_read=False
            )

            # 4. (Optional) Also send it as an email if you want them to see it outside the app
            # send_mail(combined_title, combined_message, settings.DEFAULT_FROM_EMAIL, [user.email])

            self.stdout.write(f"Daily short sent to {user.username}")

    def send_step_reminder(self, user, module, step):
        context = {
            'username': user.username,
            'module_de': module.title_de,
            'module_en': module.title_en,
            'step_de': step.step_title_de,
            'step_en': step.step_title_en
        }
        
        subject, message = self.get_template_content('step-reminder', context, user)

        if subject and message:
            send_mail(
                subject=subject,
                message=message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[user.email]
            )

            Notification.objects.create(
                user=user,
                title=subject,
                message=message
            )

            user.last_reminder_sent = now()
            user.save(update_fields=['last_reminder_sent'])

