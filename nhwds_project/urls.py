"""
URL configuration for nhwds_project project.
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.views.generic import RedirectView
import logging

logger = logging.getLogger(__name__)

# Log URL configuration loading
logger.info("="*60)
logger.info("Loading NHWDS URL Configuration")
logger.info(f"ROOT_URLCONF: {settings.ROOT_URLCONF}")
logger.info(f"DEBUG: {settings.DEBUG}")
logger.info("="*60)

urlpatterns = [
    path('admin/', admin.site.urls),
    path('favicon.ico', RedirectView.as_view(url=settings.STATIC_URL + 'favicon.ico', permanent=False)),
    path('', include('nhwds.urls')),
]

logger.info(f"Main URL patterns loaded: {len(urlpatterns)} patterns")
logger.info("URL Pattern 1: admin/")
logger.info("URL Pattern 2: '' (root) -> nhwds.urls")

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
    logger.info(f"Added static/media URLs (DEBUG=True)")

logger.info(f"Total URL patterns configured: {len(urlpatterns)}")
logger.info("="*60)

