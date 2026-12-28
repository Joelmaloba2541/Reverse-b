from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import DataSourceViewSet, DataRecordViewSet, ReverseLookupViewSet

router = DefaultRouter()
router.register(r'datasources', DataSourceViewSet)
router.register(r'records', DataRecordViewSet)
router.register(r'lookups', ReverseLookupViewSet, basename='reverselookup')

urlpatterns = [
    path('', include(router.urls)),
]
