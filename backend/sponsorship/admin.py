"""Django admin registrations for sponsored access records."""

from django.contrib import admin

from .models import (
    Campaign,
    Consent,
    DailyAggregate,
    FairUseEvent,
    Sponsor,
    SponsoredSession,
    SupportTicket,
    UsageRecord,
)


@admin.register(Sponsor)
class SponsorAdmin(admin.ModelAdmin):
    list_display = ('name', 'contact_email', 'billing_account', 'created_at')
    search_fields = ('name', 'contact_email')
    list_filter = ('created_at',)


@admin.register(Campaign)
class CampaignAdmin(admin.ModelAdmin):
    list_display = (
        'name', 'sponsor', 'model_type', 'status', 'budget_mb',
        'per_user_cap_mb', 'start_at', 'end_at',
    )
    list_filter = ('status', 'model_type', 'currency', 'sponsor')
    search_fields = ('name', 'sponsor__name', 'covered_activity')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(Consent)
class ConsentAdmin(admin.ModelAdmin):
    list_display = ('campaign', 'decision', 'short_user_hash', 'created_at', 'updated_at')
    list_filter = ('decision', 'campaign')
    search_fields = ('campaign__name',)
    readonly_fields = ('created_at', 'updated_at')

    @admin.display(description='User hash')
    def short_user_hash(self, obj):
        return obj.user_hash[:12]


@admin.register(SponsoredSession)
class SponsoredSessionAdmin(admin.ModelAdmin):
    list_display = (
        'id', 'campaign', 'status', 'data_used_mb', 'data_limit_mb',
        'remaining_mb', 'started_at', 'ends_at',
    )
    list_filter = ('status', 'campaign')
    search_fields = ('campaign__name',)
    readonly_fields = ('started_at', 'remaining_mb', 'is_expired')


@admin.register(UsageRecord)
class UsageRecordAdmin(admin.ModelAdmin):
    list_display = ('session', 'amount_mb', 'destination_category', 'created_at')
    list_filter = ('destination_category', 'created_at')
    search_fields = ('session__campaign__name',)


@admin.register(FairUseEvent)
class FairUseEventAdmin(admin.ModelAdmin):
    list_display = ('kind', 'severity', 'campaign', 'resolved', 'created_at')
    list_filter = ('kind', 'severity', 'resolved', 'campaign')
    search_fields = ('detail', 'campaign__name')


@admin.register(SupportTicket)
class SupportTicketAdmin(admin.ModelAdmin):
    list_display = ('id', 'kind', 'status', 'campaign', 'created_at', 'updated_at')
    list_filter = ('kind', 'status', 'campaign')
    search_fields = ('message', 'resolution', 'campaign__name')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(DailyAggregate)
class DailyAggregateAdmin(admin.ModelAdmin):
    list_display = (
        'campaign', 'date', 'active_sessions', 'data_mb', 'cost',
        'impressions', 'availability_pct',
    )
    list_filter = ('date', 'campaign')
    search_fields = ('campaign__name',)
