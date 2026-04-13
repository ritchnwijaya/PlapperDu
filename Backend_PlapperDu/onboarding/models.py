
# # onboarding/models.py
# from django.db import models
# from django.conf import settings

# class OnboardingSubmission(models.Model):
#     TYPE_CHOICES = [
#         ('parent', 'Parent Onboarding'),
#         ('child', 'Child Onboarding'),
#     ]

#     user = models.ForeignKey(
#         settings.AUTH_USER_MODEL,
#         on_delete=models.CASCADE,
#         related_name='onboarding_submissions'
#     )
#     submission_type = models.CharField(max_length=10, choices=TYPE_CHOICES)
#     payload = models.JSONField(help_text="The raw data received from the frontend")
#     created_at = models.DateTimeField(auto_now_add=True)

#     class Meta:
#         ordering = ['-created_at']

#     def __str__(self):
#         return f"{self.user.username} - {self.submission_type} ({self.created_at.strftime('%Y-%m-%d')})"


