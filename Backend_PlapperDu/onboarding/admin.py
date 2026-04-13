
# # onboarding/admin.py
# from django.contrib import admin
# from .models import OnboardingSubmission

# @admin.register(OnboardingSubmission)
# class OnboardingSubmissionAdmin(admin.ModelAdmin):
#     list_display = ('user', 'submission_type', 'created_at')
#     list_filter = ('submission_type', 'created_at')
#     search_fields = ('user__username', 'user__email')
#     readonly_fields = ('user', 'submission_type', 'payload', 'created_at')

#     def has_add_permission(self, request):
#         return False  # Prevent manual creation in admin


