"""URL configuration for Reverse Browse."""

from django.contrib import admin
from django.urls import include, path, re_path

from . import views

urlpatterns = [
    path('admin/', admin.site.urls),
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
