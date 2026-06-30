"""URL configuration for cargodesk project."""
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/v1/', include('accounts.urls')),
    path('api/v1/', include('courses.urls')),
    path('api/v1/', include('documents.urls')),
    path('api/v1/', include('invoices.urls')),
]

# Сервиране на качените файлове в development.
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
