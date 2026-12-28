from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db.models import Q
from .models import DataSource, DataRecord, ReverseLookup
from .serializers import (
    DataSourceSerializer,
    DataRecordSerializer,
    ReverseLookupSerializer,
    LookupSerializer
)


class DataSourceViewSet(viewsets.ModelViewSet):
    queryset = DataSource.objects.all()
    serializer_class = DataSourceSerializer

    @action(detail=True, methods=['get'])
    def records(self, request, pk=None):
        data_source = self.get_object()
        records = data_source.records.all()
        serializer = DataRecordSerializer(records, many=True)
        return Response(serializer.data)


class DataRecordViewSet(viewsets.ModelViewSet):
    queryset = DataRecord.objects.all()
    serializer_class = DataRecordSerializer

    def get_queryset(self):
        queryset = DataRecord.objects.all()
        data_source = self.request.query_params.get('data_source')
        search = self.request.query_params.get('search')

        if data_source:
            queryset = queryset.filter(data_source_id=data_source)

        if search:
            queryset = queryset.filter(identifier__icontains=search)

        return queryset


class ReverseLookupViewSet(viewsets.ModelViewSet):
    queryset = ReverseLookup.objects.all()
    serializer_class = ReverseLookupSerializer

    @action(detail=False, methods=['post'])
    def search(self, request):
        serializer = LookupSerializer(data=request.data)
        if serializer.is_valid():
            query = serializer.validated_data['query']
            data_type = serializer.validated_data.get('data_type', '')

            # Search in data records
            records = DataRecord.objects.filter(identifier__icontains=query)
            if data_type:
                records = records.filter(data_source__data_type__icontains=data_type)

            # Create a reverse lookup record
            lookup = ReverseLookup.objects.create(
                query=query,
                results={'count': records.count(), 'matches': [r.identifier for r in records[:10]]}
            )

            # Return results
            serializer = DataRecordSerializer(records[:50], many=True)
            return Response({
                'query': query,
                'total_count': records.count(),
                'results': serializer.data,
                'lookup_id': lookup.id
            })

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=False, methods=['get'])
    def history(self, request):
        lookups = ReverseLookup.objects.all()[:20]
        serializer = ReverseLookupSerializer(lookups, many=True)
        return Response(serializer.data)
