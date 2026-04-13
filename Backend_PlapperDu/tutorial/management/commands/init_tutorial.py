from django.core.management.base import BaseCommand
from tutorial.models import TutorialScreen, TutorialMessage

class Command(BaseCommand):
    help = 'Initializes the interactive tutorial with German and English translations.'

    def handle(self, *args, **kwargs):
        self.stdout.write(self.style.WARNING("Deleting old tutorial data..."))
        TutorialScreen.objects.all().delete()

        # DATA DEFINITION
        screens_data = [
            # ==========================================
            # INDEPENDENT GROUPS (Single Step Feature Intros)
            # ==========================================
            
            # 1. Tagebuch (Diary)
            {
                "title": "Tagebuch Intro",
                "group": "diary",
                "order": 1,
                "route_path": "/diary",
                "target_element_id": None,
                "action_hint": None,
                "action_hint_en": None,
                "header_icon": "learn",
                "messages": [
                    {
                        "content": "<b>Eure Momente</b> ✨<br>Halte besondere Erlebnisse und Meilensteine fest.",
                        "content_en": "<b>Your Moments</b> ✨<br>Capture special experiences and milestones."
                    }
                ]
            },

            # 2. Tests (Assessments)
            {
                "title": "Tests Intro",
                "group": "assessments",
                "order": 1,
                "route_path": "/progress/assessments",
                "target_element_id": None,
                "action_hint": None,
                "action_hint_en": None,
                "header_icon": "progress",
                "messages": [
                    {
                        "content": "<b>Regelmäßige Checks</b> 📝<br>Hier kannst du standardisierte Fragebögen ausfüllen.",
                        "content_en": "<b>Regular Checks</b> 📝<br>Here you can fill out standardized questionnaires."
                    }
                ]
            },

            # 3. Wortlisten (Lists)
            {
                "title": "Wortlisten Intro",
                "group": "lists",
                "order": 1,
                "route_path": "/progress/lists",
                "target_element_id": None,
                "action_hint": None,
                "action_hint_en": None,
                "header_icon": "learn",
                "messages": [
                    {
                        "content": "<b>Wortschatz-Tagebuch</b> 📖<br>Dokumentiere hier neue Wörter, die dein Kind lernt.",
                        "content_en": "<b>Vocabulary Diary</b> 📖<br>Document new words your child learns here."
                    }
                ]
            },

            # 4. Fortschritt (Progress)
            {
                "title": "Fortschritt Intro",
                "group": "progress",
                "order": 1,
                "route_path": "/progress",
                "target_element_id": None,
                "action_hint": None,
                "action_hint_en": None,
                "header_icon": "progress",
                "messages": [
                    {
                        "content": "<b>Dein Fortschritt</b> 📈<br>Hier siehst du, wie sich der Wortschatz entwickelt.",
                        "content_en": "<b>Your Progress</b> 📈<br>Here you can see how the vocabulary is developing."
                    }
                ]
            },

            # 5. Challenges
            {
                "title": "Challenges Intro",
                "group": "challenges",
                "order": 1,
                "route_path": "/challenges",
                "target_element_id": None,
                "action_hint": None,
                "action_hint_en": None,
                "header_icon": "train",
                "messages": [
                    {
                        "content": "<b>Challenges freigeschaltet!</b> 🔓<br>Hier findest du wöchentliche Übungen für den Alltag.",
                        "content_en": "<b>Challenges Unlocked!</b> 🔓<br>Here you will find weekly exercises for everyday life."
                    }
                ]
            },

            # ==========================================
            # GROUP: ONBOARDING (Linear Flow 1-5)
            # ==========================================

            # Step 1
            {
                "title": "Willkommen",
                "group": "onboarding",
                "order": 1,
                "route_path": "/tutorial",
                "target_element_id": "mobile-nav-learn",
                "action_hint": "Öffne den Lernbereich",
                "action_hint_en": "Open Learning Area",
                "header_icon": "wave",
                "messages": [
                    {
                        "content": "<b>Willkommen bei PlapperDu!</b> 👋",
                        "content_en": "<b>Welcome to PlapperDu!</b> 👋"
                    },
                    {
                        "content": "Sprache ist der <b>Schlüssel zur Welt</b>.",
                        "content_en": "Language is the <b>key to the world</b>."
                    },
                    {
                        "content": "Wir unterstützen dich dabei – einfach, effektiv und stressfrei.",
                        "content_en": "We support you in this – simply, effectively, and wihtout stress."
                    }
                ]
            },

            # Step 2
            {
                "title": "Lernmodule",
                "group": "onboarding",
                "order": 2,
                "route_path": "/modules",
                "target_element_id": "mobile-nav-dashboard",
                "action_hint": "Zum Dashboard",
                "action_hint_en": "To Dashboard",
                "header_icon": "learn",
                "messages": [
                    {
                        "content": "<b>Wissen auf den Punkt.</b> 🧠",
                        "content_en": "<b>Knowledge on point.</b> 🧠"
                    },
                    {
                        "content": "In kurzen Lektionen lernst du <b>bewährte Strategien</b> zur Sprachförderung des Kindes.",
                        "content_en": "In short lessons, you will learn <b>proven strategies</b> to promote your child's language development."
                    },
                    {
                        "content": "Alles ist einfach und verständlich erklärt, damit du das Wissen direkt anwenden kannst.",
                        "content_en": "Everything is explained simply and clearly so you can apply the knowledge directly."
                    }
                ]
            },

            # Step 3
            {
                "title": "Dashboard",
                "group": "onboarding",
                "order": 3,
                "route_path": "/dashboard",
                "target_element_id": "milestone-container",
                "action_hint": "Meilensteine ansehen",
                "action_hint_en": "View Milestones",
                "header_icon": "home",
                "messages": [
                    {
                        "content": "<b>Alles im Blick.</b> 🏠",
                        "content_en": "<b>Overview.</b> 🏠"
                    },
                    {
                        "content": "Dein Dashboard ist deine <b>Zentrale</b>.",
                        "content_en": "Your Dashboard is your <b>headquarters</b>."
                    },
                    {
                        "content": "Hier findest du deine anstehenden Lektionen, wöchentliche Challenges und tägliche Tipps.",
                        "content_en": "Here you will find your upcoming lessons, weekly challenges, and daily tips."
                    }
                ]
            },

            # Step 4
            {
                "title": "Meilensteine",
                "group": "onboarding",
                "order": 4,
                "route_path": "/milestones",
                "target_element_id": "milestones-back",
                "action_hint": "Abschließen",
                "action_hint_en": "Finish",
                "header_icon": "train",
                "messages": [
                    {
                        "content": "<b>Kleine Schritte feiern.</b> ⭐",
                        "content_en": "<b>Celebrate small steps.</b> ⭐"
                    },
                    {
                        "content": "Dranbleiben lohnt sich!",
                        "content_en": "Persistence pays off!"
                    },
                    {
                        "content": "Sammle <b>Abzeichen</b> für erreichte Meilensteine.",
                        "content_en": "Collect <b>badges</b> for milestones reached."
                    }
                ]
            },

            # Step 5
            {
                "title": "Abschluss",
                "group": "onboarding",
                "order": 5,
                "route_path": "/dashboard",
                "target_element_id": None,
                "action_hint": "Zurück zum Dashboard",
                "action_hint_en": "Back to Dashboard",
                "header_icon": "wave",
                "messages": [
                    {
                        "content": "<b>Das war's schon!</b> 🎉",
                        "content_en": "<b>That's it!</b> 🎉"
                    },
                    {
                        "content": "Werde zum <b>Sprach-Superhelden</b> für dein Kind.",
                        "content_en": "Become a <b>language superhero</b> for your child."
                    },
                    {
                        "content": "Viel Spaß auf eurer gemeinsamen Reise!",
                        "content_en": "Have fun on your journey together!"
                    }
                ]
            }
        ]

        # INSERT DATA
        for s_data in screens_data:
            screen = TutorialScreen.objects.create(
                title=s_data["title"],
                group=s_data.get("group", "onboarding"),
                order=s_data["order"],
                route_path=s_data["route_path"],
                target_element_id=s_data["target_element_id"],
                action_hint=s_data.get("action_hint"),
                # Insert English Action Hint
                action_hint_en=s_data.get("action_hint_en"),
                header_icon=s_data.get("header_icon", "wave")
            )
            
            for idx, msg_data in enumerate(s_data["messages"]):
                TutorialMessage.objects.create(
                    screen=screen,
                    content=msg_data["content"],
                    # Insert English Content
                    content_en=msg_data.get("content_en", ""),
                    order=idx,
                    type='TEXT'
                )

        self.stdout.write(self.style.SUCCESS("Tutorial initialized successfully with English translations!"))