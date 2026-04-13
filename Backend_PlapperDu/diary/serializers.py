from rest_framework import serializers
from .models import DiaryEntry

class DiaryEntrySerializer(serializers.ModelSerializer):
    author_name = serializers.ReadOnlyField(source='author.username') 
    
    class Meta:
        model = DiaryEntry
        fields = ['id', 'child', 'author', 'author_name', 'date', 'content', 'image', 'created_at']
        read_only_fields = ['id', 'created_at', 'author_name', 'author']

