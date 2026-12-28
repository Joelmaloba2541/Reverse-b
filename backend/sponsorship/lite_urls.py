from django.urls import path

from . import lite

app_name = 'sponsorship-lite'

urlpatterns = [
    path('', lite.lite_home, name='home'),
    path('ussd/', lite.ussd, name='ussd'),
]
