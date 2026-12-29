"""DRF serializers for the Sponsored Access API.

All serializers are deliberately aggregate- or session-oriented.  None expose
browsing history, URLs, device identifiers, or raw tokens.
"""

from rest_framework import serializers

from .models import (
    Campaign,
    Consent,
    ConsentEvent,
    DailyAggregate,
    DataTransfer,
    DocumentSignature,
    EmergencyAccess,
    FairUseEvent,
    Sponsor,
    SponsorRequest,
    SponsorVoucher,
    SignatureDocument,
    SponsoredSession,
    SupportTicket,
    UsageRecord,
)


class SponsorSerializer(serializers.ModelSerializer):
    """Public sponsor information used by the lightweight pages.

    Deliberately excludes contact_email and billing_account: this endpoint is
    public, so sponsors' private contact/billing details must never leak.
    """

    class Meta:
        model = Sponsor
        fields = ['id', 'name', 'code', 'allow_requests']


class CampaignSerializer(serializers.ModelSerializer):
    """Serializer used when a sponsor creates a campaign."""

    sponsor_id = serializers.IntegerField(required=False)
    sponsor_name = serializers.CharField(source='sponsor.name', read_only=True)
    model_type_display = serializers.CharField(source='get_model_type_display', read_only=True)

    class Meta:
        model = Campaign
        fields = [
            'id', 'sponsor_id', 'sponsor_name', 'name', 'model_type',
            'model_type_display', 'description', 'covered_activity', 'budget_mb',
            'budget_amount', 'currency', 'per_user_cap_mb', 'start_at', 'end_at',
            'eligibility', 'eligibility_code', 'approved_domains', 'approved_apps', 'max_impressions',
            'status', 'created_at',
        ]
        read_only_fields = ['id', 'sponsor_name', 'model_type_display', 'created_at']

    def validate(self, attrs):
        attrs = super().validate(attrs)
        start = attrs.get('start_at', getattr(self.instance, 'start_at', None))
        end = attrs.get('end_at', getattr(self.instance, 'end_at', None))
        if start and end and end <= start:
            raise serializers.ValidationError({'end_at': 'End date must be after the start date.'})
        for key in ('approved_domains', 'approved_apps'):
            value = attrs.get(key)
            if value is not None and not isinstance(value, list):
                raise serializers.ValidationError({key: 'Must be a list of strings.'})
        return attrs

    def create(self, validated_data):
        sponsor_id = validated_data.pop('sponsor_id', None)
        if sponsor_id is None:
            raise serializers.ValidationError({'sponsor_id': 'A sponsor is required.'})
        try:
            sponsor = Sponsor.objects.get(pk=sponsor_id)
        except Sponsor.DoesNotExist:
            raise serializers.ValidationError({'sponsor_id': 'Sponsor not found.'})
        return Campaign.objects.create(sponsor=sponsor, **validated_data)


class OfferSerializer(serializers.ModelSerializer):
    """A campaign offer as shown to a prospective user."""

    sponsor_name = serializers.CharField(source='sponsor.name', read_only=True)
    campaign_name = serializers.CharField(source='name', read_only=True)
    model_type_display = serializers.CharField(source='get_model_type_display', read_only=True)
    data_limit_mb = serializers.SerializerMethodField()
    expires_at = serializers.DateTimeField(source='end_at', read_only=True)
    remaining_budget_mb = serializers.IntegerField(read_only=True)
    eligibility_required = serializers.SerializerMethodField()

    class Meta:
        model = Campaign
        fields = [
            'id', 'sponsor_name', 'campaign_name', 'model_type', 'model_type_display',
            'description', 'covered_activity', 'data_limit_mb', 'expires_at',
            'approved_domains', 'approved_apps', 'eligibility', 'eligibility_required',
            'remaining_budget_mb',
        ]

    def get_data_limit_mb(self, obj):
        return min(int(obj.per_user_cap_mb), max(0, int(obj.remaining_budget_mb)))

    def get_eligibility_required(self, obj):
        return bool(obj.eligibility_code)


class SessionSerializer(serializers.ModelSerializer):
    """The data meter and consent scope for one sponsored session."""

    campaign_id = serializers.IntegerField(source='campaign.id', read_only=True)
    campaign_name = serializers.CharField(source='campaign.name', read_only=True)
    sponsor_name = serializers.CharField(source='campaign.sponsor.name', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    remaining_mb = serializers.IntegerField(read_only=True)
    expires_at = serializers.DateTimeField(source='ends_at', read_only=True)

    class Meta:
        model = SponsoredSession
        fields = [
            'id', 'campaign_id', 'campaign_name', 'sponsor_name', 'covered_activity',
            'status', 'status_display', 'data_limit_mb', 'data_used_mb', 'remaining_mb',
            'expires_at', 'started_at', 'stopped_at', 'allowed_domains', 'allowed_apps',
        ]
        read_only_fields = fields


class ConsentSerializer(serializers.ModelSerializer):
    """Read-only consent decision, useful for audit and admin views."""

    class Meta:
        model = Consent
        fields = ['id', 'campaign', 'decision', 'allowed_domains', 'allowed_apps', 'created_at']
        read_only_fields = fields


class UsageRecordSerializer(serializers.ModelSerializer):
    """Aggregate usage record; intentionally has no URL or hostname field."""

    class Meta:
        model = UsageRecord
        fields = ['id', 'amount_mb', 'destination_category', 'created_at']
        read_only_fields = fields


class FairUseEventSerializer(serializers.ModelSerializer):
    """Full fair-use event representation for admin and internal use."""

    kind_display = serializers.CharField(source='get_kind_display', read_only=True)
    severity_display = serializers.CharField(source='get_severity_display', read_only=True)
    campaign_name = serializers.CharField(source='campaign.name', read_only=True)

    class Meta:
        model = FairUseEvent
        fields = [
            'id', 'kind', 'kind_display', 'severity', 'severity_display', 'detail',
            'campaign_name', 'created_at', 'resolved',
        ]
        read_only_fields = fields


class FairUseEventBriefSerializer(serializers.ModelSerializer):
    """Minimal event shape returned with a usage request."""

    class Meta:
        model = FairUseEvent
        fields = ['kind', 'severity', 'detail']
        read_only_fields = fields


class SupportTicketSerializer(serializers.ModelSerializer):
    """Support ticket data safe to show back to the submitting user."""

    kind_display = serializers.CharField(source='get_kind_display', read_only=True)
    campaign_name = serializers.CharField(source='campaign.name', read_only=True, allow_null=True)

    class Meta:
        model = SupportTicket
        fields = ['id', 'kind', 'kind_display', 'status', 'message', 'created_at', 'campaign_name']
        read_only_fields = fields


class DailyAggregateSerializer(serializers.ModelSerializer):
    """Aggregate-only daily row used by reporting views."""

    class Meta:
        model = DailyAggregate
        fields = ['date', 'active_sessions', 'data_mb', 'cost', 'impressions', 'availability_pct']
        read_only_fields = fields


class TokenSerializer(serializers.Serializer):
    """Optional token field; the view resolves header/query/body precedence."""

    token = serializers.CharField(max_length=200, required=False, allow_blank=True)


class ConsentEventSerializer(serializers.ModelSerializer):
    """Read-only consent event for audit trails."""

    action_display = serializers.CharField(source='get_action_display', read_only=True)

    class Meta:
        model = ConsentEvent
        fields = ['id', 'action', 'action_display', 'detail', 'created_at']
        read_only_fields = fields


class SponsorRequestSerializer(serializers.ModelSerializer):
    """A user's request for a sponsor to fund their access."""

    sponsor_name = serializers.CharField(source='sponsor.name', read_only=True)
    purpose_display = serializers.CharField(source='get_purpose_display', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)

    class Meta:
        model = SponsorRequest
        fields = [
            'id', 'sponsor', 'sponsor_name', 'campaign', 'purpose', 'purpose_display',
            'status', 'status_display', 'message', 'decided_at', 'created_at',
        ]
        read_only_fields = fields


class SponsorRequestCreateSerializer(serializers.Serializer):
    """Payload for creating a sponsor request (reverse data request).

    Users address a sponsor by their public code, never by an internal ID.
    """

    token = serializers.CharField(max_length=200, required=False, allow_blank=True)
    sponsor_code = serializers.CharField(max_length=32)
    purpose = serializers.ChoiceField(choices=SponsorRequest.PURPOSE_CHOICES, default='other')
    message = serializers.CharField(max_length=1000, required=False, allow_blank=True)


class SponsorRequestDecisionSerializer(serializers.Serializer):
    """Payload for a sponsor to approve or deny a request."""

    token = serializers.CharField(max_length=200, required=False, allow_blank=True)
    decision = serializers.ChoiceField(choices=[('approved', 'Approved'), ('denied', 'Denied')])


class SponsorVoucherSerializer(serializers.ModelSerializer):
    """A gift code granting a fixed data bundle."""

    sponsor_name = serializers.CharField(source='sponsor.name', read_only=True)
    is_redeemed = serializers.SerializerMethodField()

    class Meta:
        model = SponsorVoucher
        fields = [
            'id', 'sponsor', 'sponsor_name', 'campaign', 'code', 'bundle_mb',
            'label', 'count', 'is_redeemable', 'is_redeemed', 'expires_at',
            'redeemed_at', 'created_at',
        ]
        read_only_fields = fields

    def get_is_redeemed(self, obj):
        return bool(obj.redeemed_by_hash)


class SponsorVoucherCreateSerializer(serializers.Serializer):
    """Payload for creating gift vouchers."""

    campaign_id = serializers.IntegerField()
    bundle_mb = serializers.IntegerField(min_value=1)
    label = serializers.CharField(max_length=200, required=False, allow_blank=True)
    count = serializers.IntegerField(min_value=1, max_value=100, default=1)
    expires_at = serializers.DateTimeField()


class RedeemVoucherSerializer(TokenSerializer):
    """Payload for redeeming a gift code."""

    code = serializers.CharField(max_length=32)


class DataTransferSerializer(serializers.ModelSerializer):
    """A data transfer between two anonymous users.

    Raw user hashes are never exposed in API responses. The recipient is
    shown only as a short non-identifying label (first 8 hash characters),
    which is useless without the recipient's own token.
    """

    from_session_info = serializers.SerializerMethodField()
    to_session_info = serializers.SerializerMethodField()
    recipient_label = serializers.SerializerMethodField()

    class Meta:
        model = DataTransfer
        fields = [
            'id', 'from_session', 'to_session',
            'from_session_info', 'to_session_info', 'recipient_label',
            'amount_mb', 'status', 'created_at', 'completed_at',
        ]
        read_only_fields = fields

    def get_recipient_label(self, obj):
        return (obj.to_user_hash or '')[:8] + '…'

    def get_from_session_info(self, obj):
        return {
            'campaign': obj.from_session.campaign.name,
            'remaining_mb': obj.from_session.remaining_mb,
        }

    def get_to_session_info(self, obj):
        if obj.to_session:
            return {
                'campaign': obj.to_session.campaign.name,
                'remaining_mb': obj.to_session.remaining_mb,
            }
        return None


class DataTransferCreateSerializer(TokenSerializer):
    """Payload for creating a data transfer."""

    to_user_hash = serializers.CharField(max_length=64)
    from_session_id = serializers.IntegerField()
    amount_mb = serializers.IntegerField(min_value=1)


class EmergencyAccessSerializer(serializers.ModelSerializer):
    """Emergency access grant for critical services."""

    class Meta:
        model = EmergencyAccess
        fields = [
            'id', 'service_type', 'data_mb', 'used_mb',
            'status', 'expires_at', 'created_at',
        ]
        read_only_fields = fields


class EmergencyAccessCreateSerializer(TokenSerializer):
    """Payload for requesting emergency access."""

    service_type = serializers.CharField(max_length=50)
    data_mb = serializers.IntegerField(min_value=1, max_value=100, default=50)


class AvailabilityReportSerializer(serializers.Serializer):
    """ISP availability report payload."""

    availability_pct = serializers.DecimalField(max_digits=5, decimal_places=2, min_value=0, max_value=100)


class AcceptOfferSerializer(TokenSerializer):
    """Acceptance payload with optional user-selected scope and eligibility code."""

    allowed_domains = serializers.ListField(
        child=serializers.CharField(max_length=253),
        required=False,
    )
    allowed_apps = serializers.ListField(
        child=serializers.CharField(max_length=100),
        required=False,
    )
    eligibility_code = serializers.CharField(
        max_length=32, required=False, allow_blank=True,
    )


class ScopeSerializer(TokenSerializer):
    """Scope update payload; omitted lists leave the current scope unchanged."""

    allowed_domains = serializers.ListField(
        child=serializers.CharField(max_length=253),
        required=False,
    )
    allowed_apps = serializers.ListField(
        child=serializers.CharField(max_length=100),
        required=False,
    )


class UsageSerializer(TokenSerializer):
    """Usage report: data amount plus a coarse category, never a URL."""

    amount_mb = serializers.IntegerField(min_value=1)
    destination_category = serializers.CharField(
        max_length=50,
        required=False,
        default='unknown',
        allow_blank=True,
    )


class TicketCreateSerializer(TokenSerializer):
    """Support ticket creation payload."""

    kind = serializers.ChoiceField(choices=SupportTicket.KIND_CHOICES)
    message = serializers.CharField(min_length=5, max_length=2000)
    campaign_id = serializers.IntegerField(required=False, allow_null=True)


# ---------------------------------------------------------------------------
# Sponsored browsing gate & shared multi-signature documents
# ---------------------------------------------------------------------------

DESTINATION_CATEGORIES = [
    'education', 'health', 'government', 'news',
    'communication', 'entertainment', 'other',
]


class BrowseSerializer(TokenSerializer):
    """Validate a sponsored browsing request without storing the destination.

    The destination is used only in memory to check the session's approved
    scope; the API response returns a launch URL but nothing about the attempt
    is saved in the database.
    """

    destination = serializers.CharField(max_length=500)
    category = serializers.ChoiceField(choices=DESTINATION_CATEGORIES, default='other')
    app = serializers.CharField(max_length=100, required=False, allow_blank=True)
    estimated_mb = serializers.IntegerField(min_value=1, max_value=500, default=5)


class SignatureDocumentSerializer(serializers.ModelSerializer):
    """A single shared document with its signature count."""

    signature_count = serializers.IntegerField(read_only=True)
    progress_pct = serializers.SerializerMethodField()

    class Meta:
        model = SignatureDocument
        fields = [
            'slug', 'reference_code', 'title', 'subtitle', 'body',
            'call_to_action', 'goal_signatures', 'is_open',
            'signature_count', 'progress_pct', 'created_at', 'updated_at',
        ]
        read_only_fields = fields

    def get_progress_pct(self, obj):
        from .models import SignatureDocument
        goal = obj.goal_signatures or 1
        return min(100, round(100 * obj.signatures.count() / goal))


class DocumentSignatureSerializer(serializers.ModelSerializer):
    """Public, privacy-safe view of one signature on the shared document."""

    role_display = serializers.CharField(source='get_role_display', read_only=True)

    class Meta:
        model = DocumentSignature
        fields = ['id', 'display_name', 'county', 'role', 'role_display', 'signed_at']
        read_only_fields = fields


class SignDocumentSerializer(serializers.Serializer):
    """Payload to append one person's signature to the shared document."""

    display_name = serializers.CharField(min_length=2, max_length=120)
    phone = serializers.CharField(max_length=32, required=False, allow_blank=True)
    county = serializers.CharField(max_length=80, required=False, allow_blank=True)
    role = serializers.ChoiceField(
        choices=['customer', 'parent', 'sponsor', 'representative', 'other'],
        default='customer',
    )
    signature_data = serializers.CharField(
        max_length=100_000, required=False, allow_blank=True,
        help_text='Optional base64 PNG data URL of a drawn signature.',
    )
    consent = serializers.BooleanField()
