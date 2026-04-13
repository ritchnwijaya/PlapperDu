
# children/admin.py

from django.contrib import admin
from .models import Child

@admin.register(Child)
class ChildAdmin(admin.ModelAdmin):
    list_display = ('name', 'family', 'birthdate', 'gender', 'age_in_months')
    list_filter = ('gender', 'family')
    search_fields = ('name', 'languages', 'family__name')
    autocomplete_fields = ['family']

