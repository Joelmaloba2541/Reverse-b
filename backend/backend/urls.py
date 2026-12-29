"""URL configuration for Reverse Browse."""

from django.contrib import admin
from django.urls import include, path, re_path

from sponsorship import views as sponsorship_views

from . import views

urlpatterns = [
    path('admin/', admin.site.urls),
    # Canonical Render/Uptime health-check path (/api/health/).
    path('api/health/', sponsorship_views.health, name='health'),
    path('api/', include('databrowser.urls')),
    path('api/sponsorship/', include('sponsorship.urls')),
    path('api/documents/', include('sponsorship.document_urls')),
    path('documents/<slug:slug>/print/', views.document_print_route, name='document-print'),
    path('lite/', include('sponsorship.lite_urls')),
    # Everything else is a React SPA route or a built asset (/, /sponsored,
    # /documents, /assets/..., /docs/..., /favicon.svg). Do not swallow
    # /admin/, /api/, /lite/, /documents/<slug>/print/ or /static/.
    re_path(
        r'^(?!admin/|api/|lite/|static/|documents/[^/]+/print/)(?P<path>.*)$',
        views.frontend_spa,
    ),
]
