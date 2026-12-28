"""Shared, privacy-preserving operations for Reverse Browse.

The JSON API, the low-data /lite/ page and the USSD/text flow all call these
functions so users get identical behaviour on every channel. Consent changes
are written to a non-identifying audit trail so disputes can be resolved
without storing browsing history.
"""

from django.db import transaction
from django.utils import timezone

from . import models
from .models import (
    Campaign,
    Consent,
    ConsentEvent,
    DataTransfer,
    SponsorRequest,
    SponsorVoucher,
    SponsoredSession,
)


def intersect_scope(selected, approved):
    """Keep only user-selected destinations that the sponsor approved."""
    return [item for item in (selected or []) if item in (approved or [])]


def visible_offers(user_hash):
    """Active offers that the user has not declined."""
    declined = Consent.objects.filter(
        user_hash=user_hash, decision='declined',
    ).values_list('campaign_id', flat=True)
    now = timezone.now()
    return Campaign.objects.filter(
        status='active', start_at__lte=now, end_at__gte=now,
    ).exclude(id__in=declined).select_related('sponsor')


def accept_offer(user_hash, campaign, allowed_domains=None, allowed_apps=None,
                 source='app', limit_mb=None, event_action='accept',
                 eligibility_code=None):
    """Record consent and activate (or reuse) a sponsored session.

    Returns ``(session, message, created)``. On failure ``session`` is None.
    """
    if not campaign.is_active_at():
        return None, 'This offer is not currently available.', False
    if campaign.eligibility_code and (
        str(eligibility_code or '').strip().upper() != campaign.eligibility_code.strip().upper()
    ):
        return None, 'This offer requires a valid eligibility code.', False
    if campaign.remaining_budget_mb <= 0:
        return None, 'This campaign has no sponsored data remaining.', False

    domains = (list(campaign.approved_domains or []) if allowed_domains is None
               else intersect_scope(allowed_domains, campaign.approved_domains))
    apps = (list(campaign.approved_apps or []) if allowed_apps is None
            else intersect_scope(allowed_apps, campaign.approved_apps))

    consent, _created = Consent.objects.update_or_create(
        user_hash=user_hash,
        campaign=campaign,
        defaults={
            'decision': 'accepted',
            'allowed_domains': domains,
            'allowed_apps': apps,
        },
    )

    existing = SponsoredSession.objects.filter(
        user_hash=user_hash, campaign=campaign, status='active',
    ).first()
    if existing is not None:
        existing.refresh_status()
        if existing.status == 'active':
            return existing, 'Sponsored access activated', False

    limit = min(
        int(limit_mb or campaign.per_user_cap_mb),
        int(campaign.remaining_budget_mb),
    )
    if limit <= 0:
        return None, 'This campaign has no sponsored data remaining.', False

    session = SponsoredSession.objects.create(
        user_hash=user_hash,
        campaign=campaign,
        consent=consent,
        source=source,
        data_limit_mb=limit,
        covered_activity=campaign.covered_activity,
        allowed_domains=domains,
        allowed_apps=apps,
        ends_at=campaign.end_at,
    )
    ConsentEvent.objects.create(
        user_hash=user_hash, campaign=campaign, action=event_action,
    )
    return session, 'Sponsored access activated. You can stop it at any time.', True


def decline_offer(user_hash, campaign):
    """Opt out and stop any active session so billing cannot continue."""
    Consent.objects.update_or_create(
        user_hash=user_hash,
        campaign=campaign,
        defaults={'decision': 'declined', 'allowed_domains': [], 'allowed_apps': []},
    )
    for session in SponsoredSession.objects.filter(
        user_hash=user_hash, campaign=campaign, status='active'
    ):
        session.stop()
    ConsentEvent.objects.create(user_hash=user_hash, campaign=campaign, action='decline')


def stop_session(user_hash, session):
    """Stop a session owned by the anonymous user token."""
    session.stop()
    ConsentEvent.objects.create(user_hash=user_hash, campaign=session.campaign, action='stop')
    return session


def update_scope(user_hash, session, allowed_domains=None, allowed_apps=None):
    """Restrict a session to a subset of sponsor-approved sites/apps."""
    approved_domains = session.campaign.approved_domains or []
    approved_apps = session.campaign.approved_apps or []

    if allowed_domains is not None:
        if any(item not in approved_domains for item in allowed_domains):
            return None, 'Scope includes domains not approved by the campaign.'
        session.allowed_domains = list(allowed_domains)
    if allowed_apps is not None:
        if any(item not in approved_apps for item in allowed_apps):
            return None, 'Scope includes apps not approved by the campaign.'
        session.allowed_apps = list(allowed_apps)

    if not session.allowed_domains and not session.allowed_apps:
        if approved_domains or approved_apps:
            return None, 'Choose at least one approved app or site.'

    session.save(update_fields=['allowed_domains', 'allowed_apps'])
    if session.consent:
        session.consent.allowed_domains = session.allowed_domains
        session.consent.allowed_apps = session.allowed_apps
        session.consent.save(update_fields=['allowed_domains', 'allowed_apps', 'updated_at'])
    ConsentEvent.objects.create(user_hash=user_hash, campaign=session.campaign, action='scope')
    return session, ''


def redeem_voucher(user_hash, code):
    """Validate a gift code and grant its bundle. Returns (session, message)."""
    code = (code or '').strip().upper()
    voucher = SponsorVoucher.objects.filter(code__iexact=code).select_related(
        'campaign__sponsor').first()
    if not voucher:
        return None, 'That code was not recognised.'
    if not voucher.is_valid:
        return None, 'That code has expired or has already been used.'

    with transaction.atomic():
        # Re-check inside a transaction so two simultaneous redemptions cannot
        # both claim the same code.
        locked = SponsorVoucher.objects.select_for_update().filter(pk=voucher.pk).first()
        if not locked or not locked.is_valid:
            return None, 'That code has expired or has already been used.'
        session, message, _created = accept_offer(
            user_hash, locked.campaign, source='voucher',
            limit_mb=locked.bundle_mb, event_action='redeem',
        )
        if session is None:
            return None, message
        locked.redeemed_by_hash = user_hash
        locked.redeemed_at = timezone.now()
        locked.is_redeemable = False
        locked.save(update_fields=['redeemed_by_hash', 'redeemed_at', 'is_redeemable'])
    return session, message


def create_sponsor_request(user_hash, sponsor, campaign=None, purpose='other', message=''):
    obj = SponsorRequest.objects.create(
        user_hash=user_hash, sponsor=sponsor, campaign=campaign,
        purpose=purpose, message=message or '',
    )
    ConsentEvent.objects.create(
        user_hash=user_hash, campaign=campaign, action='request',
        detail=f'Requested sponsorship from {sponsor.name}',
    )
    return obj


def decide_sponsor_request(obj, decision):
    """Apply a sponsor decision, opening a session when approved."""
    if obj.status != 'pending':
        return obj, 'This request has already been decided.'
    obj.status = 'approved' if decision == 'approved' else 'denied'
    obj.decided_at = timezone.now()
    if obj.status == 'approved':
        campaign = obj.campaign
        if campaign is None:
            campaign = Campaign.objects.filter(
                sponsor=obj.sponsor, status='active',
            ).order_by('-start_at').first()
        if campaign and campaign.is_active_at():
            session, _message, _created = accept_offer(
                obj.user_hash, campaign, source='request',
            )
            obj.session = session
            obj.campaign = campaign
    obj.save(update_fields=['status', 'decided_at', 'session', 'campaign'])
    action = 'approve_request' if obj.status == 'approved' else 'deny_request'
    ConsentEvent.objects.create(user_hash=obj.user_hash, campaign=obj.campaign, action=action)
    return obj, ''


def complete_data_transfer(transfer):
    """Deduct MB from the sender and create a scoped grant for the recipient.

    Returns ``(transfer, message)``. Only anonymous hashes and data amounts are
    involved; no URL, device ID, or personal detail is exchanged.
    """
    with transaction.atomic():
        locked = DataTransfer.objects.select_for_update().filter(pk=transfer.pk).first()
        if locked is None or locked.status != 'pending':
            return transfer, 'This transfer has already been processed.'
        source = SponsoredSession.objects.select_for_update().filter(
            pk=locked.from_session_id,
        ).first()
        if source is None or source.status != 'active':
            return transfer, 'The source session is no longer active.'
        if locked.amount_mb > source.remaining_mb:
            return transfer, 'Not enough remaining data in the source session.'

        source.data_used_mb += locked.amount_mb
        if source.remaining_mb == 0:
            source.status = 'exhausted'
        source.save(update_fields=['data_used_mb', 'status'])

        now = timezone.now()
        ends_at = min(source.ends_at, now + timezone.timedelta(days=30))
        recipient = SponsoredSession.objects.create(
            user_hash=locked.to_user_hash,
            campaign=source.campaign,
            source='transfer',
            data_limit_mb=locked.amount_mb,
            covered_activity='Shared sponsored data from another user',
            allowed_domains=list(source.allowed_domains or []),
            allowed_apps=list(source.allowed_apps or []),
            ends_at=ends_at,
        )
        locked.to_session = recipient
        locked.status = 'completed'
        locked.completed_at = now
        locked.save(update_fields=['to_session', 'status', 'completed_at'])
        ConsentEvent.objects.create(
            user_hash=locked.from_user_hash,
            campaign=source.campaign,
            action='transfer',
            detail=f'Shared {locked.amount_mb} MB with another anonymous user',
        )
    return locked, 'Data shared. The recipient now has a sponsored session.'


def domain_allowed(destination, allowed_domains):
    """Return True when a hostname matches one of the session's approved domains.

    Matching is exact or subdomain-only (``sub.example.org`` matches
    ``example.org``). No lookup of the destination is logged or persisted.
    """
    host = str(destination or '').strip().lower().rstrip('.')
    if not host:
        return False
    for approved in allowed_domains or []:
        pattern = str(approved).strip().lower().lstrip('.').rstrip('.')
        if pattern and (host == pattern or host.endswith('.' + pattern)):
            return True
    return False
