from django.core.management.base import BaseCommand
from gamification.models import Milestone, MilestoneCategory

class Command(BaseCommand):
    help = 'Updates existing milestones with bilingual support (DE/EN) without deleting user progress.'

    def handle(self, *args, **options):
        self.stdout.write("Updating bilingual milestones...")

        milestones_data = [
            # --- MODULES ---
            {
                "lookup": {"category": MilestoneCategory.MODULE, "level": 1},
                "defaults": {
                    "target_value": 1, 
                    "title_de": "Ein wahrer Sprachexperte", 
                    "title_en": "A True Language Expert",
                    "description_de": "Schließe das 1. Kapitel 'Wie Sprache entsteht' ab!",
                    "description_en": "Complete Chapter 1 'How Language Emerges'!",
                    "order": 10
                }
            },
            {
                "lookup": {"category": MilestoneCategory.MODULE, "level": 2},
                "defaults": {
                    "target_value": 2, 
                    "title_de": "Sprach-Entdecker", 
                    "title_en": "Language Explorer",
                    "description_de": "Schließe das 2. Kapitel 'Was Sprache braucht' ab!",
                    "description_en": "Complete Chapter 2 'What Language Needs'!",
                    "order": 11
                }
            },

            # --- VOCABULARY ---
            {
                "lookup": {"category": MilestoneCategory.VOCABULARY, "level": 1},
                "defaults": {
                    "target_value": 10, 
                    "title_de": "Die ersten 10", 
                    "title_en": "The First 10",
                    "description_de": "Trage 10 Wörter ein, die Dein Kind spricht.",
                    "description_en": "Enter 10 words that your child speaks.",
                    "order": 20
                }
            },
            {
                "lookup": {"category": MilestoneCategory.VOCABULARY, "level": 2},
                "defaults": {
                    "target_value": 25, 
                    "title_de": "Wortschatz-Sammler", 
                    "title_en": "Vocabulary Collector",
                    "description_de": "Sammle 25 Wörter.",
                    "description_en": "Collect 25 words.",
                    "order": 21
                }
            },
            {
                "lookup": {"category": MilestoneCategory.VOCABULARY, "level": 3},
                "defaults": {
                    "target_value": 50, 
                    "title_de": "Wortschatz-Profi", 
                    "title_en": "Vocabulary Pro",
                    "description_de": "Sammle 50 Wörter.",
                    "description_en": "Collect 50 words.",
                    "order": 22
                }
            },
            {
                "lookup": {"category": MilestoneCategory.VOCABULARY, "level": 4},
                "defaults": {
                    "target_value": 100, 
                    "title_de": "Wortschatz-Meister", 
                    "title_en": "Vocabulary Master",
                    "description_de": "Unglaubliche 100 Wörter dokumentiert!",
                    "description_en": "Incredible 100 words documented!",
                    "order": 23
                }
            },

            # --- SENTENCES ---
            {
                "lookup": {"category": MilestoneCategory.SENTENCES, "level": 1},
                "defaults": {
                    "target_value": 3, 
                    "title_de": "Erste Sätze", 
                    "title_en": "First Sentences",
                    "description_de": "Trage 3 Wortkombinationen (Sätze) ein.",
                    "description_en": "Enter 3 word combinations (sentences).",
                    "order": 25
                }
            },
            {
                "lookup": {"category": MilestoneCategory.SENTENCES, "level": 2},
                "defaults": {
                    "target_value": 10, 
                    "title_de": "Satz-Baumeister", 
                    "title_en": "Sentence Builder",
                    "description_de": "Dokumentiere 10 Wortkombinationen.",
                    "description_en": "Document 10 word combinations.",
                    "order": 26
                }
            },
            {
                "lookup": {"category": MilestoneCategory.SENTENCES, "level": 3},
                "defaults": {
                    "target_value": 20, 
                    "title_de": "Geschichtenerzähler", 
                    "title_en": "Storyteller",
                    "description_de": "20 Sätze! Ihr macht tolle Fortschritte.",
                    "description_en": "20 sentences! You are making great progress.",
                    "order": 27
                }
            },

            # --- DIARY ---
            {
                "lookup": {"category": MilestoneCategory.DIARY, "level": 1},
                "defaults": {
                    "target_value": 1, 
                    "title_de": "Erster Moment", 
                    "title_en": "First Moment",
                    "description_de": "Schreibe deinen ersten Eintrag im Tagebuch.",
                    "description_en": "Write your first entry in the diary.",
                    "order": 30
                }
            },
            {
                "lookup": {"category": MilestoneCategory.DIARY, "level": 2},
                "defaults": {
                    "target_value": 5, 
                    "title_de": "Tagebuch-Liebe", 
                    "title_en": "Diary Lover",
                    "description_de": "Halte 5 besondere Sprachmomente fest.",
                    "description_en": "Record 5 special language moments.",
                    "order": 31
                }
            },

            # --- EXERCISE ---
            {
                "lookup": {"category": MilestoneCategory.EXERCISE, "level": 1},
                "defaults": {
                    "target_value": 1, 
                    "title_de": "Übung macht den Meister", 
                    "title_en": "Practice Makes Perfect",
                    "description_de": "Schließt eure erste Übung ab!",
                    "description_en": "Complete your first exercise!",
                    "order": 40
                }
            },
            {
                "lookup": {"category": MilestoneCategory.EXERCISE, "level": 2},
                "defaults": {
                    "target_value": 5, 
                    "title_de": "Dranbleiber", 
                    "title_en": "Keeper",
                    "description_de": "Absolviere 5 Übungen.",
                    "description_en": "Complete 5 exercises.",
                    "order": 41
                }
            },
            {
                "lookup": {"category": MilestoneCategory.EXERCISE, "level": 3},
                "defaults": {
                    "target_value": 12, 
                    "title_de": "Vierteljahr-Champion", 
                    "title_en": "Quarterly Champion",
                    "description_de": "3 Monate durchgehalten - 12 Challenges!",
                    "description_en": "3 months completed - 12 challenges!",
                    "order": 42
                }
            },
            {
                "lookup": {"category": MilestoneCategory.EXERCISE, "level": 4},
                "defaults": {
                    "target_value": 26, 
                    "title_de": "Halbzeit-Held", 
                    "title_en": "Halfway Hero",
                    "description_de": "Die Hälfte geschafft - 26 Challenges!",
                    "description_en": "Halfway there - 26 challenges!",
                    "order": 43
                }
            },

            # --- STREAK (Consecutive Days) ---
            {
                "lookup": {"category": MilestoneCategory.STREAK, "level": 1},
                "defaults": {
                    "target_value": 2, 
                    "title_de": "Doppelter Einsatz", 
                    "title_en": "Double Effort",
                    "description_de": "Übe 2 Tage hintereinander!",
                    "description_en": "Practice 2 days in a row!",
                    "order": 45
                }
            },
            {
                "lookup": {"category": MilestoneCategory.STREAK, "level": 2},
                "defaults": {
                    "target_value": 4, 
                    "title_de": "Durchhalte-Profi", 
                    "title_en": "Persistence Pro",
                    "description_de": "4 Tage am Stück geübt!",
                    "description_en": "4 consecutive days of practice!",
                    "order": 46
                }
            },
            {
                "lookup": {"category": MilestoneCategory.STREAK, "level": 3},
                "defaults": {
                    "target_value": 7, 
                    "title_de": "Perfekte Woche", 
                    "title_en": "Perfect Week",
                    "description_de": "Jeden Tag der Woche geübt - Fantastisch!",
                    "description_en": "Practiced every day of the week - Fantastic!",
                    "order": 47
                }
            },

            # --- ASSESSMENT ---
            {
                "lookup": {"category": MilestoneCategory.ASSESSMENT, "level": 1},
                "defaults": {
                    "target_value": 1, 
                    "title_de": "SBE-2-KT", 
                    "title_en": "SBE-2-KT",
                    "description_de": "Schließe den SBE-2-KT Sprachtest ab.",
                    "description_en": "Complete the SBE-2-KT language test.",
                    "order": 50
                }
            },
            {
                "lookup": {"category": MilestoneCategory.ASSESSMENT, "level": 2},
                "defaults": {
                    "target_value": 2, 
                    "title_de": "FRAKIS", 
                    "title_en": "FRAKIS",
                    "description_de": "Schließe den FRAKIS Sprachtest ab.",
                    "description_en": "Complete the FRAKIS language test.",
                    "order": 51
                }
            },
            {
                "lookup": {"category": MilestoneCategory.ASSESSMENT, "level": 3},
                "defaults": {
                    "target_value": 3, 
                    "title_de": "SBE-3-KT", 
                    "title_en": "SBE-3-KT",
                    "description_de": "Schließe den SBE-3-KT Sprachtest ab.",
                    "description_en": "Complete the SBE-3-KT language test.",
                    "order": 52
                }
            }
        ]

        created_count = 0
        updated_count = 0

        for data in milestones_data:
            obj, created = Milestone.objects.update_or_create(
                category=data['lookup']['category'],
                level=data['lookup']['level'],
                defaults=data['defaults']
            )
            if created:
                created_count += 1
            else:
                updated_count += 1

        self.stdout.write(self.style.SUCCESS(
            f'✅ Success! Created {created_count} new, Updated {updated_count} existing milestones with bilingual content.'
        ))

