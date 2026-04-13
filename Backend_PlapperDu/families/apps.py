from django.apps import AppConfig

class FamiliesConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'families'
    
    # Optional: nicer name in the Admin panel
    verbose_name = "Family Management"

