from rest_framework import serializers
from .models import DataSource, DataRecord, ReverseLookup


class DataSourceSerializer(serializers.ModelSerializer):
    record_count = serializers.SerializerMethodField()

    class Meta:
        model = DataSource
        fields = ['id', 'name', 'description', 'data_type', 'source_url', 'record_count', 'created_at', 'updated_at']

    def get_record_count(self, obj):
        return obj.records.count()


class DataRecordSerializer(serializers.ModelSerializer):
    data_source_name = serializers.CharField(source='data_source.name', read_only=True)

    class Meta:
        model = DataRecord
        fields = ['id', 'identifier', 'data', 'data_source', 'data_source_name', 'created_at', 'updated_at']


class ReverseLookupSerializer(serializers.ModelSerializer):
    data_source_name = serializers.CharField(source='data_source.name', read_only=True, allow_null=True)

    class Meta:
        model = ReverseLookup
        fields = ['id', 'query', 'results', 'data_source', 'data_source_name', 'created_at']


class LookupSerializer(serializers.Serializer):
    query = serializers.CharField(max_length=500)
    data_type = serializers.CharField(max_length=100, required=False, allow_blank=True)
