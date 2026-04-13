from django.db import models
from django.conf import settings
from children.models import Child
from families.models import Family

class AssessmentHistory(models.Model):
    TEST_TYPES = [
        ('KT2', 'SBE-2-KT'),
        ('FRAKIS_K', 'FRAKIS-K (Deutsch)'),
        ('KT3', 'SBE-3-KT'),
        ('MANUAL', 'Manuelle Eingabe'),
        ('GENERIC', 'Generic Checkup'),

        ('KT2_TR', 'SBE-2-KT (Türkisch)'),
        ('KT2_RU', 'SBE-2-KT (Russisch)'),
        ('KT2_VI', 'SBE-2-KT (Vietnamesisch)'),
        ('KT2_UK', 'SBE-2-KT (Ukrainisch)'),
        ('KT2_PL', 'SBE-2-KT (Polnisch)'),
        ('KT2_ES', 'SBE-2-KT (Spanisch)'),
        ('KT2_IT', 'SBE-2-KT (Italienisch)'),
        ('KT2_EL', 'SBE-2-KT (Griechisch)'),
        ('KT2_FR', 'SBE-2-KT (Französisch)'),
        ('KT2_EN', 'SBE-2-KT (Englisch)'),
        ('KT2_HE', 'SBE-2-KT (Hebräisch)'),
        ('KT2_HU', 'SBE-2-KT (Ungarisch)'),
        ('KT2_CS', 'SBE-2-KT (Tschechisch)'),
        ('KT2_SK', 'SBE-2-KT (Slowakisch)'),
        ('KT2_BKS', 'SBE-2-KT (Bosnisch-Kroatisch-Serbisch)'),
        ('KT2_SQ', 'SBE-2-KT (Albanisch)'),
        ('KT2_PT', 'SBE-2-KT (Portugiesisch)'),
        ('KT2_PT_BR', 'SBE-2-KT (Portugiesisch-Brasilien)'),
        ('KT2_TH', 'SBE-2-KT (Thailändisch)'),
        ('KT2_TI', 'SBE-2-KT (Tigrinya)'),
        ('KT2_SO', 'SBE-2-KT (Somalisch)'),
        ('KT2_SV', 'SBE-2-KT (Schwedisch)'),
        ('KT2_NO', 'SBE-2-KT (Norwegisch)'),
        ('KT2_TA', 'SBE-2-KT (Tamilisch)'),
        ('KT2_ZH', 'SBE-2-KT (Chinesisch)'),
        ('KT2_KA', 'SBE-2-KT (Georgisch)'),
        ('KT2_NL', 'SBE-2-KT (Niederländisch)'),
        ('KT2_BG', 'SBE-2-KT (Bulgarisch)'),
        ('KT2_FA', 'SBE-2-KT (Persisch)'),
        ('KT2_CA', 'SBE-2-KT (Katalanisch)'),
        ('KT2_RO', 'SBE-2-KT (Rumänisch)'),
        ('KT2_KMR', 'SBE-2-KT (Kurdisch)'),
        ('KT2_CH', 'SBE-2-KT (Schweizerdeutsch)'),
        ('KT2_HSB', 'SBE-2-KT (Obersorbisch)'),
        ('KT2_DSB', 'SBE-2-KT (Niedersorbisch)'),
    ]

    child = models.ForeignKey(Child, on_delete=models.CASCADE, related_name='assessments', null=True, blank=True)
    family = models.ForeignKey(Family, on_delete=models.CASCADE, related_name='assessments', null=True, blank=True)
    parent = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='assessment_histories'
    )
    assessment_type = models.CharField(max_length=10, choices=TEST_TYPES, default='GENERIC')
    date_completed = models.DateTimeField(auto_now_add=True)
    
    total_word_count = models.IntegerField(default=0)
    total_score = models.IntegerField(default=0, null=True, blank=True)
    grammar_score = models.IntegerField(default=0, null=True, blank=True)
    vocabulary_score = models.IntegerField(default=0, null=True, blank=True)
    result_status = models.CharField(max_length=20, default='OK', null=True, blank=True)
    uses_combinations = models.BooleanField(default=False)
    
    child_age_months = models.IntegerField(default=0, null=True, blank=True)
    
    grammar_answers = models.JSONField(default=dict, blank=True)

    def __str__(self):
        return f"{self.assessment_type} for {self.child.name if self.child else 'Unknown'} ({self.date_completed.date()})"

class SpokenWord(models.Model):
    assessment = models.ForeignKey(AssessmentHistory, on_delete=models.CASCADE, related_name='spoken_words')
    word = models.CharField(max_length=100)
    is_manual_entry = models.BooleanField(default=False)

class WordCombination(models.Model):
    assessment = models.ForeignKey(AssessmentHistory, on_delete=models.CASCADE, related_name='word_combinations')
    phrase = models.CharField(max_length=255)

    def __str__(self):
        return self.phrase

