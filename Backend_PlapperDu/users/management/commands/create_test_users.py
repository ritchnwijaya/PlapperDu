import random
from datetime import timedelta, date
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.utils import timezone

from families.models import Family, Membership, FamilyRole
from children.models import Child
from content.models import (
    LearningModule, 
    ModuleStep, 
    UserModuleProgress, 
    UserStepProgress
)
from assessments.models import AssessmentHistory, SpokenWord, WordCombination
from challenges.models import Challenge, UserChallengeProgress

User = get_user_model()

# --- Sample Data ---
CHILD_NAMES = [
    "Mia", "Lina", "Emma", "Lea", "Anna", "Lena", "Marie", "Sophie", "Clara", "Hanna",
    "Ben", "Paul", "Leon", "Finn", "Lukas", "Noah", "Elias", "Max", "Felix", "Jonas"
]

SAMPLE_WORDS = [
    # Basic words
    "Mama", "Papa", "Ball", "Auto", "Hund", "Katze", "Milch", "Brot", "Wasser", "Ja",
    "Nein", "Bitte", "Danke", "Oma", "Opa", "Baby", "Buch", "Schuh", "Nase", "Auge",
    "Mund", "Hand", "Baum", "Haus", "Tür", "Stuhl", "Tisch", "Bett", "Apfel", "Banane",
    "Eis", "Keks", "Löffel", "Teller", "Teddy", "Puppe", "Licht", "Blume", "Vogel", "Fisch",
    "Sonne", "Mond", "Stern", "Regen", "Schnee", "Hallo", "Tschüss", "Mehr", "Weg", "Da",
    # Extended vocabulary
    "Tante", "Onkel", "Freund", "Kind", "Mädchen", "Junge", "Frau", "Mann", "Kopf", "Fuß",
    "Ohr", "Zahn", "Haar", "Finger", "Bauch", "Arm", "Bein", "Herz", "Küche", "Bad",
    "Zimmer", "Garten", "Straße", "Park", "Schule", "Kirche", "Laden", "Markt", "Fenster", "Lampe",
    "Uhr", "Telefon", "Fernseher", "Computer", "Tasche", "Jacke", "Hose", "Kleid", "Mütze", "Socke",
    "Hut", "Brille", "Gabel", "Messer", "Tasse", "Glas", "Flasche", "Topf", "Pfanne", "Ofen",
    "Kühlschrank", "Waschmaschine", "Treppe", "Spielzeug", "Lego", "Puzzle", "Farbe", "Papier", "Stift", "Bild",
    "Musik", "Lied", "Tanz", "Spiel", "Spaß", "Freude", "Liebe", "Kuss", "Umarmung", "Schlaf",
    "Traum", "Hunger", "Durst", "Müde", "Glücklich", "Traurig", "Wütend", "Kalt", "Warm", "Groß",
    "Klein", "Schnell", "Langsam", "Laut", "Leise", "Schön", "Neu", "Alt", "Gut", "Böse"
]

SAMPLE_COMBOS = [
    "Mama da", "Papa weg", "mehr Milch", "Ball haben", "Auto fahren",
    "Hund bellen", "Katze miau", "Oma kommt", "ich will", "nein das",
    "das da", "wo Papa", "noch mehr", "alle weg", "da oben",
    # Extended combinations
    "ich auch", "nicht das", "wo Mama", "mein Ball", "dein Buch",
    "schau mal", "komm her", "geh weg", "nochmal bitte", "ist lecker",
    "bin müde", "hab Hunger", "will spielen", "nicht schlafen", "Oma Opa",
    "großer Hund", "kleines Baby", "schöne Blume", "rotes Auto", "blaue Hose"
]


class Command(BaseCommand):
    help = 'Creates 50 test users with children, vocabulary progress, and challenge completions.'

    def handle(self, *args, **kwargs):
        # Set seed for reproducible test data
        random.seed(42)
        
        self.stdout.write("🚀 Starting enhanced test user generation...")

        # 1. Check for Modules
        all_modules = list(LearningModule.objects.all().order_by('order'))
        if not all_modules:
            self.stdout.write(self.style.ERROR("No Learning Modules found! Run your content init script first."))
            return

        # 2. Setup Roles
        if not FamilyRole.objects.exists():
            self.stdout.write(self.style.WARNING("No FamilyRoles found. Seeding default roles..."))
            FamilyRole.objects.seed_roles()
        
        try:
            default_role = FamilyRole.objects.get(name="Leader")
        except FamilyRole.DoesNotExist:
            default_role = FamilyRole.objects.create(name="Leader")

        # 3. Get current week's challenge (for challenge progress)
        now = timezone.now()
        current_week = now.isocalendar()[1]
        current_year = now.year
        current_challenge = Challenge.objects.filter(
            calendar_week=current_week, 
            year=current_year
        ).first()

        # 4. Define Logic
        total_users = 50
        cutoff_complete = 40  # Users 1-40 have all modules done
        
        # Users with 3 kids (one for each Fragebogen age range)
        users_with_3_kids = [5, 10, 15, 20, 25, 30, 35, 40]

        for i in range(1, total_users + 1):
            email = f"user{i}@test.com"
            username = f"User{i}"
            
            # Determine how many days this user has been on the app (30-60 days = 1-2 months)
            days_on_app = random.randint(30, 60)
            app_start_date = now - timedelta(days=days_on_app)
            
            # --- A. Create User ---
            user, created = User.objects.get_or_create(
                email=email,
                defaults={
                    'username': username,
                    'full_name': f"Test Parent {i}",
                    'is_active': True,
                    'is_email_verified': True,
                    'has_completed_parent_onboarding': True,
                    'has_completed_child_onboarding': True,
                    'parent_onboarding_completed_at': app_start_date,
                    'child_onboarding_completed_at': app_start_date,
                    'preferred_language': 'de',
                }
            )
            
            if created:
                user.set_password('password123')
                user.save()

            # --- B. Create Family & Membership ---
            family_name = f"Family {i}"
            family, _ = Family.objects.get_or_create(name=family_name)
            
            membership, _ = Membership.objects.get_or_create(
                user=user,
                family=family,
                defaults={
                    'role': default_role,
                    'joined_at': app_start_date
                }
            )
            
            user.active_family = family
            user.save()

            # --- C. Create Children ---
            children = []
            
            if i in users_with_3_kids:
                # 3 kids for all Fragebogen types: SBE-2 (21-24), SBE-3 (27-31), FRAKIS (33-36)
                age_configs = [
                    random.randint(21, 24),  # SBE-2
                    random.randint(27, 31),  # SBE-3
                    random.randint(33, 36),  # FRAKIS
                ]
            elif i % 3 == 0:
                # 1 child
                age_configs = [random.choice([22, 27, 34])]
            else:
                # 2 children
                age_configs = [random.choice([21, 22, 23, 24]), random.choice([27, 28, 34, 35])]
            
            for c_idx, target_age_months in enumerate(age_configs):
                child_name = random.choice(CHILD_NAMES)
                
                days_old = int(target_age_months * 30.44)
                birth_date_val = now.date() - timedelta(days=days_old)

                child, child_created = Child.objects.get_or_create(
                    family=family,
                    name=f"{child_name} ({target_age_months}m)",
                    defaults={
                        'birthdate': birth_date_val,
                        'gender': 'M' if (i + c_idx) % 2 == 0 else 'F'
                    }
                )
                children.append((child, target_age_months, child_created))

            # Set first child as active
            if children:
                membership.current_child = children[0][0]
                membership.save()

            # --- D. Create Vocabulary Progress for each child (NO Fragebogen!) ---
            vocab_stats = []
            for child, age_months, was_created in children:
                if was_created:
                    words_count, combos_count, days_recorded = self._create_vocabulary_progress(
                        user, child, family, days_on_app, age_months
                    )
                    vocab_stats.append(f"{child.name}: {words_count}W/{combos_count}S over {days_recorded}d")

            # --- E. Set Module Progress ---
            challenge_info = ""
            if i <= cutoff_complete:
                self._create_module_progress(user, all_modules, complete_all=True)
                
                # Also set challenges_start_date so challenges are unlocked
                if not user.challenges_start_date:
                    user.challenges_start_date = app_start_date.date()
                    user.save()
                
                # For every 5th user with completed modules, add challenge progress
                if i % 5 == 0 and current_challenge:
                    completed_days = self._create_challenge_progress(user, current_challenge)
                    challenge_info = f" | 🎯 Challenge: {completed_days} days"
                
                status_msg = "✅ ALL Modules"
            else:
                self._create_module_progress(user, all_modules, complete_all=False)
                status_msg = "⚠️ PARTIAL Progress"

            # --- F. Print detailed output ---
            child_info = ", ".join([f"{c[0].name}" for c in children])
            self.stdout.write(f"\nUser {i}: [{child_info}] | {days_on_app}d on app | {status_msg}{challenge_info}")
            
            for stat in vocab_stats:
                self.stdout.write(f"  📚 Wörterbuch: {stat}")

        self.stdout.write(self.style.SUCCESS(f"\n✨ Successfully processed {total_users} users."))

    def _create_module_progress(self, user, all_modules, complete_all=True):
        """
        Creates module/step progress with proper date intervals.
        Each module is backdated with 8-day intervals.
        """
        if complete_all:
            modules_to_do = all_modules
        else:
            modules_to_do = all_modules[:1]

        now = timezone.now()
        num_modules = len(modules_to_do)
        
        for idx, module in enumerate(modules_to_do):
            days_ago = (num_modules - idx) * 8
            completed_at = now - timedelta(days=days_ago)
            started_at = completed_at - timedelta(days=1)
            
            UserModuleProgress.objects.get_or_create(
                user=user,
                module=module,
                defaults={
                    'started_at': started_at,
                    'completed_at': completed_at
                }
            )

            steps = ModuleStep.objects.filter(module=module)
            for step in steps:
                UserStepProgress.objects.get_or_create(
                    user=user,
                    step=step,
                    defaults={
                        'started_at': started_at,
                        'completed_at': completed_at
                    }
                )

    def _create_vocabulary_progress(self, user, child, family, days_on_app, age_months):
        """
        Creates realistic vocabulary growth over multiple days.
        Only creates VOCAB type assessments (NO Fragebogen!).
        
        Returns: (total_words, total_combos, days_recorded)
        """
        now = timezone.now()
        
        # Determine vocabulary growth rate based on age
        if age_months < 24:
            words_per_day = (1, 3)
            combo_chance = 0.2
        elif age_months < 30:
            words_per_day = (2, 4)
            combo_chance = 0.4
        else:
            words_per_day = (2, 5)
            combo_chance = 0.6
        
        # Shuffle words for variety
        available_words = SAMPLE_WORDS.copy()
        random.shuffle(available_words)
        available_combos = SAMPLE_COMBOS.copy()
        random.shuffle(available_combos)
        
        total_words = 0
        total_combos = 0
        days_recorded = 0
        word_idx = 0
        combo_idx = 0
        
        # Create assessments across multiple days (skip some days randomly)
        for day_offset in range(days_on_app):
            # Skip ~30% of days
            if random.random() < 0.3:
                continue
            
            days_recorded += 1
            assessment_date = now - timedelta(days=days_on_app - day_offset)
            
            # Create MANUAL assessment for this day (won't show in assessment history)
            assessment = AssessmentHistory.objects.create(
                child=child,
                family=family,
                parent=user,
                assessment_type='MANUAL',  # Manuelle Eingabe - not shown in history
                date_completed=assessment_date,
                child_age_months=age_months,
                total_word_count=0
            )
            
            # Add words for this day
            num_words_today = random.randint(*words_per_day)
            
            for _ in range(num_words_today):
                if word_idx < len(available_words):
                    SpokenWord.objects.create(
                        assessment=assessment,
                        word=available_words[word_idx],
                        is_manual_entry=True
                    )
                    word_idx += 1
                    total_words += 1
            
            # Add combos (Sätze) after day 7 or if age >= 24 months
            if (day_offset >= 7 or age_months >= 24) and random.random() < combo_chance:
                if combo_idx < len(available_combos):
                    WordCombination.objects.create(
                        assessment=assessment,
                        phrase=available_combos[combo_idx]
                    )
                    combo_idx += 1
                    total_combos += 1
                    assessment.uses_combinations = True
            
            assessment.total_word_count = total_words
            assessment.save()
        
        return total_words, total_combos, days_recorded

    def _create_challenge_progress(self, user, challenge):
        """
        Creates challenge progress for the current week.
        Marks some days as completed (Mon-Thu).
        Returns: number of completed days
        """
        now = timezone.now()
        
        # Random number of completed days (1-4)
        completed_days = random.randint(1, 4)
        
        progress, created = UserChallengeProgress.objects.get_or_create(
            user=user,
            challenge=challenge,
            defaults={
                'status': 'IN_PROGRESS',
                'started_at': now - timedelta(days=completed_days),
            }
        )
        
        if created or progress.status == 'UNLOCKED':
            progress.status = 'IN_PROGRESS'
            progress.started_at = now - timedelta(days=completed_days)
            
            # Mark days as completed
            day_fields = ['completed_mon', 'completed_tue', 'completed_wed', 'completed_thu']
            for idx in range(min(completed_days, len(day_fields))):
                setattr(progress, day_fields[idx], True)
            
            progress.last_interaction_at = now - timedelta(days=1)
            progress.save()
        
        return completed_days