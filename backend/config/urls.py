"""
URL configuration for config project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
"""
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from rest_framework_simplejwt.views import TokenRefreshView

from accounts.views import LoginView, MeView, RegisterView

urlpatterns = [
    path('admin/', admin.site.urls),

    # Accounts
    path('api/token/', LoginView.as_view(), name='token_obtain_pair'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('api/register/', RegisterView.as_view(), name='register'),
    path('api/me/', MeView.as_view(), name='me'),

    # Apps
    path('api/student/', include('students.urls')),
    path('api/recruiter/', include('recruiters.urls')),
    path('api/applications/', include('applications.urls')),
    path('api/matching/', include('matching.urls')),
    path('api/prediction/', include('prediction.urls')),
    path('api/tpo/', include('tpo.urls')),
    path('api/notifications/', include('notifications.urls')),
    path('api/interviews/', include('interviews.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)