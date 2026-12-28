from django.contrib import admin
from .models import DataSource, DataRecord, ReverseLookup


@admin.register(DataSource)
class DataSourceAdmin(admin.ModelAdmin):
    list_display = ['name', 'data_type', 'created_at']
    search_fields = ['name', 'data_type']


@admin.register(DataRecord)
class DataRecordAdmin(admin.ModelAdmin):
    list_display = ['identifier', 'data_source', 'created_at']
    list_filter = ['data_source', 'created_at']
    search_fields = ['identifier']


@admin.register(ReverseLookup)
class ReverseLookupAdmin(admin.ModelAdmin):
    list_display = ['query', 'data_source', 'created_at']
    list_filter = ['data_source', 'created_at']
    search_fields = ['query']
