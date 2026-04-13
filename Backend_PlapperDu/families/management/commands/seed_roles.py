from django.core.management.base import BaseCommand
from families.models import FamilyRole

class Command(BaseCommand):
    help = 'Seeds the database with default Family Roles (Leader, Editor, Viewer)'

    def handle(self, *args, **options):
        self.stdout.write("Seeding Family Roles...")
        
        created_roles = FamilyRole.objects.seed_roles()
        
        for role in created_roles:
            self.stdout.write(self.style.SUCCESS(f" - Role '{role.name}' ready with {role.permissions.count()} permissions."))

        self.stdout.write(self.style.SUCCESS("Done."))


