from django.contrib import admin
from django.urls import path, include 
from django.conf import settings
from django.conf.urls.static import static
import os
import types
from .admin_config import get_app_list

# Monkey-patch the default admin site to customize app ordering

admin.site.get_app_list = types.MethodType(get_app_list, admin.site)

urlpatterns = [
    # Django admin
    path('admin/', admin.site.urls),

    # User authentication
    path('api/v1/users/', include('users.urls')),
    
    # Onboarding - Cleanly included from its own app
    path('api/v1/onboarding/', include('onboarding.urls')),
    
    # Content 
    path('api/v1/content/', include('content.urls')),

    # Progress
    path('api/v1/progress/', include('assessments.urls')),
    
    # Children
    path('api/v1/children/', include('children.urls')),

    # Families
    path('api/v1/families/', include('families.urls')),
    
    # Challenges (Üben)
    path('api/v1/challenges/', include('challenges.urls')),

    # Diary
    path('api/v1/diary/', include('diary.urls')),
    # achievements
    path('api/v1/gamification/', include('gamification.urls')),

    # Notification
    path('api/v1/notifications/', include('notifications.urls')),

    # Tutorial
    path('api/v1/tutorial/', include('tutorial.urls')),
]

if settings.DEBUG or os.getenv('SERVE_MEDIA', 'True') == 'True':
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)


