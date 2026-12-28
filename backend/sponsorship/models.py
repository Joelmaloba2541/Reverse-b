"""Privacy-preserving models for the Sponsored Access subsystem.

Users are identified only by an opaque token supplied by the client.  The raw
token is never persisted; a SHA-256 hash is stored instead.  Usage records
contain only a data amount and a coarse destination category, never a URL,
hostname, device identifier, precise location, or personal information.
"""

import hashlib
import secrets
from datetime import timedelta
from decimal import Decimal

from django.db import models
from django.db.models import Sum
from django.utils import timezone


def hash_token(token):
    """Return a stable SHA-256 hash for an opaque client token."""
    if not token:
        return ''
    return hashlib.sha256(str(token).encode('utf-8')).hexdigest()


class Sponsor(models.Model):
    """An organisation that funds sponsored data access."""

    name = models.CharField(max_length=200)
    contact_email = models.EmailField()
    code = models.CharField(
        max_length=32, unique=True, blank=True,
        help_text='Short code users use to request sponsorship (e.g. LIBRARY, CLINIC).',
    )
    billing_account = models.CharField(
        max_length=100,
        help_text='Billing reference only; no personal browsing data.',
    )
    allow_requests = models.BooleanField(
        default=True,
        help_text='Allow customers to send "Please Browse Me" requests to this sponsor.',
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['name']

    def save(self, *args, **kwargs):
        if not self.code:
            import secrets
            self.code = f"SP{secrets.token_hex(3).upper()}"
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class Campaign(models.Model):
    """Sponsor rules, budgets, limits, and approved destinations."""

    MODEL_CHOICES = [
        ('service', 'Fund a specific service'),
        ('bundle', 'Fixed data bundle'),
        ('group', 'Access for a defined group'),
        ('ad', 'Pay per advertisement'),
    ]
    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('active', 'Active'),
        ('paused', 'Paused'),
        ('ended', 'Ended'),
    ]

    sponsor = models.ForeignKey(Sponsor, on_delete=models.CASCADE, related_name='campaigns')
    name = models.CharField(max_length=200)
    model_type = models.CharField(max_length=20, choices=MODEL_CHOICES, default='bundle')
    description = models.TextField(blank=True)
    covered_activity = models.CharField(
        max_length=300,
        help_text='What the sponsorship pays for, in plain language.',
    )
    budget_mb = models.PositiveIntegerField(help_text='Total sponsored data budget in MB.')
    budget_amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0,
        help_text='Total money budget for this campaign.',
    )
    currency = models.CharField(max_length=10, default='USD')
    per_user_cap_mb = models.PositiveIntegerField(default=500)
    start_at = models.DateTimeField(default=timezone.now)
    end_at = models.DateTimeField()
    eligibility = models.CharField(
        max_length=300,
        blank=True,
        help_text='Plain-language eligibility rules, e.g. "Community library members".',
    )
    eligibility_code = models.CharField(
        max_length=32,
        blank=True,
        help_text='Optional code a user must present to accept this offer (e.g. STUDENT2026).',
    )
    approved_domains = models.JSONField(default=list, blank=True)
    approved_apps = models.JSONField(default=list, blank=True)
    max_impressions = models.PositiveIntegerField(
        default=0,
        help_text='0 means no limit.',
    )
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='draft')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.name} ({self.sponsor.name})'

    def is_active_at(self, now=None):
        """Return whether this campaign is active at an optional instant."""
        now = now or timezone.now()
        return self.status == 'active' and self.start_at <= now <= self.end_at

    @property
    def is_active(self):
        """Convenience property delegating to :meth:`is_active_at`."""
        return self.is_active_at()

    @property
    def spent_mb(self):
        """Data already used across all sessions for this campaign."""
        return sum(self.sessions.values_list('data_used_mb', flat=True))

    @property
    def remaining_budget_mb(self):
        """Unused portion of the campaign data budget."""
        return max(0, int(self.budget_mb) - int(self.spent_mb))

    @property
    def cost_per_mb(self):
        """Approximate marginal cost used for aggregate reporting."""
        if not self.budget_mb:
            return Decimal('0')
        return self.budget_amount / self.budget_mb


class Consent(models.Model):
    """A user's explicit, revocable decision for one campaign."""

    DECISION_CHOICES = [
        ('accepted', 'Accepted'),
        ('declined', 'Declined'),
    ]

    user_hash = models.CharField(max_length=64, db_index=True)
    campaign = models.ForeignKey(Campaign, on_delete=models.CASCADE, related_name='consents')
    decision = models.CharField(max_length=10, choices=DECISION_CHOICES, default='accepted')
    allowed_domains = models.JSONField(default=list, blank=True)
    allowed_apps = models.JSONField(default=list, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('user_hash', 'campaign')

    def __str__(self):
        return f'{self.decision} - {self.campaign.name}'


class SponsoredSession(models.Model):
    """One grant of sponsored access to an anonymous user token."""

    STATUS_CHOICES = [
        ('active', 'Active'),
        ('stopped', 'Stopped'),
        ('expired', 'Expired'),
        ('exhausted', 'Data exhausted'),
    ]

    user_hash = models.CharField(max_length=64, db_index=True)
    campaign = models.ForeignKey(Campaign, on_delete=models.CASCADE, related_name='sessions')
    consent = models.ForeignKey(
        Consent,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='sessions',
    )
    source = models.CharField(
        max_length=20, default='app',
        help_text='How this session was created: app, voucher, ussd, lite, request, emergency, transfer',
    )
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='active')
    data_limit_mb = models.PositiveIntegerField()
    data_used_mb = models.PositiveIntegerField(default=0)
    covered_activity = models.CharField(max_length=300, blank=True)
    allowed_domains = models.JSONField(default=list, blank=True)
    allowed_apps = models.JSONField(default=list, blank=True)
    started_at = models.DateTimeField(auto_now_add=True)
    ends_at = models.DateTimeField()
    stopped_at = models.DateTimeField(null=True, blank=True)
    impressions = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['-started_at']

    def __str__(self):
        return f'Session #{self.pk} - {self.campaign.name}'

    @property
    def remaining_mb(self):
        """Data left in this session's allowance."""
        return max(0, int(self.data_limit_mb) - int(self.data_used_mb))

    @property
    def is_expired(self):
        """True when the time window has passed or the session was expired."""
        return self.ends_at < timezone.now() or self.status == 'expired'

    def refresh_status(self):
        """Mark a session expired when its time window has passed."""
        if self.status == 'active' and self.ends_at <= timezone.now():
            self.status = 'expired'
            self.save(update_fields=['status'])
        return self.status

    def stop(self):
        """Stop an active session and keep only the time of the user's action."""
        if self.status == 'active':
            self.status = 'stopped'
            self.stopped_at = timezone.now()
            self.save(update_fields=['status', 'stopped_at'])
        return self

    def record_usage(self, amount_mb, destination_category='unknown'):
        """Clamp usage to the allowance and return detected fair-use events.

        Detection uses the requested amount and aggregate counts only.  No URL,
        hostname, device identifier, or personal information is inspected or
        stored.  Returned FairUseEvent rows let the API explain automated
        protection decisions in plain language.
        """
        requested = max(0, int(amount_mb))
        self.refresh_status()
        if self.status != 'active':
            return []

        now = timezone.now()
        granted = min(requested, self.remaining_mb)
        self.data_used_mb += granted
        self.impressions += 1
        if self.remaining_mb == 0:
            self.status = 'exhausted'
        self.save(update_fields=['data_used_mb', 'impressions', 'status'])

        UsageRecord.objects.create(
            session=self,
            amount_mb=granted,
            destination_category=(destination_category or 'unknown')[:50],
        )
        DailyAggregate.record(
            self.campaign,
            granted,
            (self.campaign.cost_per_mb or Decimal('0')) * granted,
            impressions=1,
        )

        detected = []

        def add_event(kind, severity, detail):
            event = FairUseEvent.objects.create(
                session=self,
                campaign=self.campaign,
                kind=kind,
                severity=severity,
                detail=detail,
            )
            detected.append(event)

        # (a) One request above 40% of the per-user allowance.
        if requested * 5 > self.data_limit_mb * 2:
            add_event(
                'unusual_data_use',
                'high',
                'A single usage request was well above the usual data allowance.',
            )

        # (b) Three or more usage events for this token in the last minute.
        recent_events = UsageRecord.objects.filter(
            session__user_hash=self.user_hash,
            created_at__gte=now - timedelta(seconds=60),
        ).count()
        if recent_events >= 3:
            add_event(
                'automated_abuse',
                'medium',
                'Several usage events occurred within a short period.',
            )

        # (c) More than three simultaneous sessions for one token.
        active_sessions = SponsoredSession.objects.filter(
            user_hash=self.user_hash,
            status='active',
        ).count()
        if active_sessions > 3:
            add_event(
                'account_sharing',
                'high',
                'More active sessions than expected were seen for one access token.',
            )

        # (d) Campaign-wide impressions above the sponsor's agreed limit.
        if self.campaign.max_impressions > 0:
            total_impressions = SponsoredSession.objects.filter(
                campaign=self.campaign,
            ).aggregate(total=Sum('impressions'))['total'] or 0
            if total_impressions > self.campaign.max_impressions:
                add_event(
                    'fake_impression',
                    'medium',
                    'Campaign impressions exceeded the planned limit.',
                )

        return detected


class UsageRecord(models.Model):
    """Aggregate-only usage: no URLs, hostnames visited, or identifiers."""

    session = models.ForeignKey(
        SponsoredSession,
        on_delete=models.CASCADE,
        related_name='usage_records',
    )
    amount_mb = models.PositiveIntegerField()
    destination_category = models.CharField(max_length=50, default='unknown')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.amount_mb} MB ({self.destination_category})'


class FairUseEvent(models.Model):
    """Pattern-level fraud signal; never a judgement about an individual."""

    KIND_CHOICES = [
        ('automated_abuse', 'Automated abuse'),
        ('account_sharing', 'Account sharing'),
        ('fake_impression', 'Fake impression'),
        ('unusual_data_use', 'Unusual data use'),
        ('rapid_repeat', 'Rapid repeat sessions'),
    ]
    SEVERITY_CHOICES = [
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
    ]

    session = models.ForeignKey(
        SponsoredSession,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='fair_use_events',
    )
    campaign = models.ForeignKey(Campaign, on_delete=models.CASCADE, related_name='fair_use_events')
    kind = models.CharField(max_length=25, choices=KIND_CHOICES)
    severity = models.CharField(max_length=10, choices=SEVERITY_CHOICES, default='low')
    detail = models.CharField(max_length=300, help_text='Non-PII description of the detected pattern.')
    created_at = models.DateTimeField(auto_now_add=True)
    resolved = models.BooleanField(default=False)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.get_kind_display()} - {self.get_severity_display()}'


class SupportTicket(models.Model):
    """A user-initiated support or dispute request."""

    KIND_CHOICES = [
        ('missing_data', 'Missing data'),
        ('failed_session', 'Failed session'),
        ('unexpected_charge', 'Unexpected charge'),
        ('inappropriate_content', 'Inappropriate sponsor content'),
    ]
    STATUS_CHOICES = [
        ('open', 'Open'),
        ('in_review', 'In review'),
        ('resolved', 'Resolved'),
    ]

    user_hash = models.CharField(max_length=64, db_index=True)
    campaign = models.ForeignKey(
        Campaign,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='support_tickets',
    )
    kind = models.CharField(max_length=25, choices=KIND_CHOICES)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='open')
    message = models.TextField()
    resolution = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.get_kind_display()} - {self.get_status_display()}'


class DailyAggregate(models.Model):
    """Daily campaign totals used by sponsor and ISP dashboards only."""

    campaign = models.ForeignKey(
        Campaign,
        on_delete=models.CASCADE,
        related_name='daily_aggregates',
        null=True,
        blank=True,
        help_text='Campaign this row belongs to, or NULL for a network-wide row.',
    )
    date = models.DateField()
    active_sessions = models.PositiveIntegerField(default=0)
    data_mb = models.PositiveIntegerField(default=0)
    cost = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    impressions = models.PositiveIntegerField(default=0)
    availability_pct = models.DecimalField(max_digits=5, decimal_places=2, default=100)

    class Meta:
        unique_together = ('campaign', 'date')
        ordering = ['-date']

    def __str__(self):
        return f'{self.campaign.name} - {self.date}'

    @classmethod
    def record(cls, campaign, data_mb, cost, impressions=1):
        """Add a clamped usage event to today's aggregate row."""
        today = timezone.localdate()
        obj, _created = cls.objects.get_or_create(campaign=campaign, date=today)
        obj.data_mb += int(data_mb)
        obj.cost = ((obj.cost or Decimal('0')) + (cost or Decimal('0'))).quantize(Decimal('0.01'))
        obj.impressions += int(impressions)
        obj.active_sessions = campaign.sessions.filter(status='active').count()
        obj.save(update_fields=['data_mb', 'cost', 'impressions', 'active_sessions'])
        return obj


class ConsentEvent(models.Model):
    """Non-identifying audit trail of consent decisions."""

    ACTION_CHOICES = [
        ('accept', 'Accepted offer'),
        ('decline', 'Declined offer'),
        ('stop', 'Stopped session'),
        ('scope', 'Changed scope'),
        ('redeem', 'Redeemed voucher'),
        ('request', 'Requested sponsorship'),
        ('approve_request', 'Sponsor approved request'),
        ('deny_request', 'Sponsor denied request'),
        ('transfer', 'Transferred data'),
        ('emergency', 'Emergency access granted'),
    ]

    user_hash = models.CharField(max_length=64, db_index=True)
    campaign = models.ForeignKey(
        Campaign, on_delete=models.CASCADE, related_name='consent_events',
        null=True, blank=True,
    )
    action = models.CharField(max_length=30, choices=ACTION_CHOICES)
    detail = models.CharField(max_length=300, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.get_action_display()} - {self.user_hash[:12]}'


class SponsorRequest(models.Model):
    """A user asks a sponsor to fund their access (reverse data request)."""

    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('denied', 'Denied'),
    ]

    PURPOSE_CHOICES = [
        ('education', 'Education'),
        ('work', 'Work'),
        ('health', 'Health'),
        ('family', 'Family'),
        ('emergency', 'Emergency'),
        ('other', 'Other'),
    ]

    user_hash = models.CharField(max_length=64, db_index=True)
    sponsor = models.ForeignKey(
        Sponsor, on_delete=models.CASCADE, related_name='requests',
    )
    campaign = models.ForeignKey(
        Campaign, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='sponsor_requests',
    )
    purpose = models.CharField(max_length=20, choices=PURPOSE_CHOICES, default='other')
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')
    message = models.TextField(blank=True)
    session = models.ForeignKey(
        SponsoredSession, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='sponsor_requests',
    )
    decided_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.get_status_display()} - {self.sponsor.name}'


class SponsorVoucher(models.Model):
    """A gift code granting a fixed data bundle without collecting personal details."""

    sponsor = models.ForeignKey(
        Sponsor, on_delete=models.CASCADE, related_name='vouchers',
    )
    campaign = models.ForeignKey(
        Campaign, on_delete=models.CASCADE, related_name='vouchers',
    )
    code = models.CharField(max_length=32, unique=True, db_index=True)
    bundle_mb = models.PositiveIntegerField()
    label = models.CharField(max_length=200, blank=True)
    count = models.PositiveIntegerField(default=1, help_text='Number of codes generated in this batch.')
    is_redeemable = models.BooleanField(default=True)
    expires_at = models.DateTimeField()
    redeemed_by_hash = models.CharField(max_length=64, blank=True, db_index=True)
    redeemed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.code} ({self.bundle_mb} MB)'

    @property
    def is_valid(self):
        return self.is_redeemable and self.expires_at > timezone.now() and not self.redeemed_by_hash


class DataTransfer(models.Model):
    """A user transfers remaining sponsored data to another anonymous user."""

    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
        ('expired', 'Expired'),
    ]

    from_user_hash = models.CharField(max_length=64, db_index=True)
    to_user_hash = models.CharField(max_length=64, db_index=True)
    from_session = models.ForeignKey(
        SponsoredSession, on_delete=models.CASCADE, related_name='outgoing_transfers',
    )
    to_session = models.ForeignKey(
        SponsoredSession, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='incoming_transfers',
    )
    amount_mb = models.PositiveIntegerField()
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.amount_mb} MB from {self.from_user_hash[:8]} to {self.to_user_hash[:8]}'


class EmergencyAccess(models.Model):
    """Zero-data emergency access for critical services (health, education, etc.)."""

    STATUS_CHOICES = [
        ('active', 'Active'),
        ('used', 'Used'),
        ('expired', 'Expired'),
    ]

    user_hash = models.CharField(max_length=64, db_index=True)
    service_type = models.CharField(max_length=50, help_text='e.g. health, education, emergency')
    data_mb = models.PositiveIntegerField(default=50)
    used_mb = models.PositiveIntegerField(default=0)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='active')
    expires_at = models.DateTimeField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'Emergency {self.service_type} - {self.data_mb} MB'


class SignatureDocument(models.Model):
    """One shared document that any number of people can sign.

    Used for the single Safaricom Customer Care representation / participation
    petition. Digital signatures are appended to this one document; the printed
    PDF always contains the full text and every signature collected so far.
    """

    slug = models.SlugField(max_length=80, unique=True)
    reference_code = models.CharField(max_length=40, blank=True)
    title = models.CharField(max_length=220)
    subtitle = models.CharField(max_length=300, blank=True)
    body = models.TextField(help_text='Full text of the single shared document.')
    call_to_action = models.CharField(max_length=300, blank=True)
    goal_signatures = models.PositiveIntegerField(default=100)
    is_open = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['created_at']

    def __str__(self):
        return self.title

    @property
    def signature_count(self):
        return self.signatures.count()


class DocumentSignature(models.Model):
    """One person's signature on a shared :class:`SignatureDocument`.

    Phone numbers are hashed before storage. A drawn signature is stored as a
    small base64 PNG data URL. No browsing history or Safaricom account details
    are collected.
    """

    ROLE_CHOICES = [
        ('customer', 'Safaricom customer'),
        ('parent', 'Parent / guardian'),
        ('sponsor', 'Potential sponsor'),
        ('representative', 'Community / organisation representative'),
        ('other', 'Other interested person'),
    ]

    document = models.ForeignKey(
        SignatureDocument, on_delete=models.CASCADE, related_name='signatures',
    )
    display_name = models.CharField(max_length=120)
    signer_hash = models.CharField(max_length=64, db_index=True)
    phone_hash = models.CharField(max_length=64, blank=True, db_index=True)
    county = models.CharField(max_length=80, blank=True)
    role = models.CharField(max_length=25, choices=ROLE_CHOICES, default='customer')
    signature_data = models.TextField(blank=True, help_text='Optional small base64 PNG data URL.')
    consent = models.BooleanField(default=False)
    signed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('document', 'signer_hash')
        ordering = ['signed_at']

    def __str__(self):
        return f'{self.display_name} — {self.document.title}'
