"""Routes for the single shared multi-signature document API."""

from django.urls import path

from . import documents_views

app_name = 'documents'

urlpatterns = [
    path('', documents_views.document_list, name='list'),
    path('<slug:slug>/', documents_views.document_detail, name='detail'),
    path('<slug:slug>/sign/', documents_views.sign_document, name='sign'),
    path('<slug:slug>/pdf/', documents_views.document_pdf, name='pdf'),
]
