from django_cron import CronJobBase, Schedule
from django.core.management import call_command

class LearningRemindersCronJob(CronJobBase):
    """Handles Module 1, Module 2+, and Unfinished Step reminders."""
    RUN_EVERY_MINS = 120 
    schedule = Schedule(run_every_mins=RUN_EVERY_MINS)
    code = 'notifications.learning_reminders'

    def do(self):
        call_command('send_progress_reminders', mode='weekly') 

class DailyShortsCronJob(CronJobBase):
    RUN_EVERY_MINS = 1440 
    schedule = Schedule(run_every_mins=RUN_EVERY_MINS)
    code = 'notifications.daily_shorts'

    def do(self):
        call_command('send_progress_reminders', mode='daily')

