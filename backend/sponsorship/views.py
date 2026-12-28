"""API views for the Sponsored Access subsystem.

Privacy rules enforced here:
* Users are represented only by a SHA-256 hash of an opaque client token.
* Usage accepts a data amount and a coarse category, never a URL or hostname.
* Sponsor and ISP dashboards expose aggregates only.
"""

import csv
import secrets
import uuid
from decimal import Decimal
from urllib.parse import urlparse

from django.conf import settings
from django.db import connection
from django.db.models import Avg, Sum
from django.http import HttpResponse
from django.utils import timezone
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response

from . import services
from .models import (
    Campaign,
    Consent,
    ConsentEvent,
    DailyAggregate,
    DataTransfer,
    EmergencyAccess,
    FairUseEvent,
    Sponsor,
    SponsoredSession,
    SponsorRequest,
    SponsorVoucher,
    SupportTicket,
    hash_token,
)
from .serializers import (
    AcceptOfferSerializer,
    AvailabilityReportSerializer,
    BrowseSerializer,
    CampaignSerializer,
    FairUseEventBriefSerializer,
    OfferSerializer,
    RedeemVoucherSerializer,
    ScopeSerializer,
    SessionSerializer,
    SponsorRequestCreateSerializer,
    SponsorRequestDecisionSerializer,
    SponsorRequestSerializer,
    SponsorSerializer,
    SponsorVoucherCreateSerializer,
    SponsorVoucherSerializer,
    SupportTicketSerializer,
    TicketCreateSerializer,
    UsageSerializer,
    DataTransferSerializer,
    EmergencyAccessSerializer,
    DataTransferCreateSerializer,
    EmergencyAccessCreateSerializer,
)


def _generate_voucher_code():
    """Return a unique, gift-code-style voucher code (e.g. RB-K7P2M9)."""
    while True:
        code = 'RB-' + secrets.token_urlsafe(6).upper()
        if not SponsorVoucher.objects.filter(code=code).exists():
            return code

PRIVACY_INFO = {
    'collected': [
        'A hashed, anonymous access token (the original token is never stored).',
        'Which campaign you accepted or declined and the apps/sites you allowed.',
        'How much sponsored data you used, in megabytes, and session start/end times.',
        'A coarse destination category such as "education" or "video" - never a URL or hostname.',
        'Support messages you choose to send.',
    ],
    'not_collected': [
        'Your browsing history, page titles, URLs, or hostnames.',
        'Precise location, contacts, photos, device identifiers, or personal details.',
        'Any data sold to advertisers, sponsors, ISPs, or data brokers.',
    ],
    'retention': (
        'Session records are kept for 90 days, aggregate campaign totals for 12 months, '
        'and support tickets for 24 months. Personal information is not required.'
    ),
    'sharing': (
        'Sponsors and ISPs receive only aggregate campaign totals and service availability. '
        'They never receive individual browsing activity, and nothing is sold.'
    ),
    'rights': [
        'You can decline any offer and it will stop being shown.',
        'You can stop a sponsored session at any time.',
        'You can choose which approved apps and sites may use sponsored data.',
        'You can report a problem or dispute a charge without revealing browsing history.',
        'On the shared Safaricom representation document, you choose whether to sign and '
        'only your displayed name, county, role and signature are visible to other signers.',
    ],
    'languages': [
        {'code': 'en', 'name': 'English'},
        {'code': 'sw', 'name': 'Kiswahili'},
        {'code': 'fr', 'name': 'Français'},
        {'code': 'ar', 'name': 'العربية'},
        {'code': 'es', 'name': 'Español'},
    ],
}

PRIVACY_NOTE = (
    'Only a hashed token, data amounts, coarse usage categories, and your consent choices '
    'are stored. Sponsors and ISPs see aggregates only - never your browsing history.'
)


def _token_from_request(request):
    """Return a token from the body, ``X-User-Token`` header, or query string."""
    token = ''
    if request.method in ('POST', 'PUT', 'PATCH'):
        data = getattr(request, 'data', None) or {}
        if hasattr(data, 'get'):
            token = data.get('token') or ''
    token = token or request.headers.get('X-User-Token') or request.query_params.get('token') or ''
    return str(token).strip() if token else ''


def _required_user_hash(request):
    """Resolve a mandatory token to its stored hash, or raise 400."""
    token = _token_from_request(request)
    if not token:
        raise ValidationError({'token': 'A user token is required.'})
    return hash_token(token)


def _optional_user_hash(request):
    """Resolve a token, or use a harmless random anonymous hash when absent."""
    token = _token_from_request(request)
    return hash_token(token or str(uuid.uuid4()))


def _intersect_scope(selected, approved):
    """Keep only user-selected destinations that the sponsor approved."""
    return [item for item in (selected or []) if item in (approved or [])]


def _money(value):
    """Format a decimal money value for JSON responses."""
    return str(Decimal(value or 0).quantize(Decimal('0.01')))


def _percent(value):
    """Format a percentage for JSON responses."""
    return str(Decimal(value if value is not None else 100).quantize(Decimal('0.01')))


def _campaign_metrics(campaign, now):
    """Return aggregate-only metrics for one campaign.

    Usage updates both sessions and DailyAggregate.  Taking the larger of the
    two keeps dashboards useful for seeded aggregate data while remaining
    correct for live API usage.  No individual activity is exposed.
    """
    session_total = campaign.sessions.aggregate(total=Sum('data_used_mb'))['total'] or 0
    daily_total = campaign.daily_aggregates.aggregate(total=Sum('data_mb'))['total'] or 0
    data_mb = int(max(session_total, daily_total))
    cost = Decimal(data_mb) * (campaign.cost_per_mb or Decimal('0'))
    avg_availability = campaign.daily_aggregates.aggregate(
        value=Avg('availability_pct'),
    )['value']
    return {
        'data_mb': data_mb,
        'cost': _money(cost),
        'sessions': campaign.sessions.count(),
        'active_sessions': campaign.sessions.filter(
            status='active',
            ends_at__gte=now,
        ).count(),
        'fair_use_events': campaign.fair_use_events.count(),
        'availability_pct': _percent(avg_availability),
    }


def _daily_rows(campaign_ids):
    """Group daily aggregates by date across the selected campaigns."""
    return (
        DailyAggregate.objects.filter(campaign_id__in=campaign_ids)
        .values('date')
        .annotate(
            data_mb=Sum('data_mb'),
            cost=Sum('cost'),
            sessions=Sum('active_sessions'),
            availability_pct=Avg('availability_pct'),
        )
        .order_by('date')
    )


def _serialize_daily(rows):
    """Convert grouped rows into dashboard-safe daily dictionaries."""
    return [
        {
            'date': row['date'].isoformat(),
            'data_mb': int(row['data_mb'] or 0),
            'cost': _money(row['cost']),
            'sessions': int(row['sessions'] or 0),
            'availability_pct': _percent(row['availability_pct']),
        }
        for row in rows
    ]


def _fair_use_alerts(campaign_ids, limit=10):
    """Return non-identifying fair-use alerts for dashboard display."""
    events = (
        FairUseEvent.objects.filter(campaign_id__in=campaign_ids)
        .select_related('campaign')
        .order_by('-created_at')[:limit]
    )
    return [
        {
            'kind': event.kind,
            'severity': event.severity,
            'campaign_name': event.campaign.name,
            'created_at': event.created_at.isoformat(),
        }
        for event in events
    ]


@api_view(['GET'])
def privacy(request):
    """Explain, in plain language, what is and is not collected."""
    return Response(PRIVACY_INFO)


@api_view(['GET'])
def offers(request):
    """List currently available campaigns the user has not declined."""
    user_hash = _optional_user_hash(request)
    declined_ids = Consent.objects.filter(
        user_hash=user_hash,
        decision='declined',
    ).values_list('campaign_id', flat=True)
    now = timezone.now()
    campaigns = (
        Campaign.objects.select_related('sponsor')
        .filter(status='active', start_at__lte=now, end_at__gte=now)
        .exclude(id__in=declined_ids)
    )
    return Response(OfferSerializer(campaigns, many=True).data)


@api_view(['POST'])
def accept_offer(request, pk):
    """Accept an offer and open a scoped, capped sponsored session."""
    campaign = Campaign.objects.select_related('sponsor').filter(pk=pk).first()
    if campaign is None:
        return Response({'detail': 'Offer not found.'}, status=status.HTTP_404_NOT_FOUND)

    serializer = AcceptOfferSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    user_hash = _required_user_hash(request)

    session, message, _created = services.accept_offer(
        user_hash,
        campaign,
        allowed_domains=serializer.validated_data.get('allowed_domains'),
        allowed_apps=serializer.validated_data.get('allowed_apps'),
        eligibility_code=serializer.validated_data.get('eligibility_code'),
    )
    if session is None:
        return Response({'detail': message}, status=status.HTTP_400_BAD_REQUEST)
    return Response({
        'session': SessionSerializer(session).data,
        'message': 'Sponsored access activated',
    })


@api_view(['POST'])
def decline_offer(request, pk):
    """Record that the user does not want to see this offer again."""
    campaign = Campaign.objects.filter(pk=pk).first()
    if campaign is None:
        return Response({'detail': 'Offer not found.'}, status=status.HTTP_404_NOT_FOUND)

    user_hash = _required_user_hash(request)
    Consent.objects.update_or_create(
        user_hash=user_hash,
        campaign=campaign,
        defaults={'decision': 'declined'},
    )
    return Response({'message': "Offer declined. We won't show it again."})


@api_view(['GET'])
def my_access(request):
    """Return the user's data meter and the last 20 sessions."""
    user_hash = _optional_user_hash(request)
    sessions = list(
        SponsoredSession.objects.select_related('campaign', 'campaign__sponsor')
        .filter(user_hash=user_hash)
        .order_by('-started_at')[:20]
    )
    for session in sessions:
        session.refresh_status()

    total_remaining = sum(
        session.remaining_mb
        for session in sessions
        if session.status == 'active' and not session.is_expired
    )
    return Response({
        'sessions': SessionSerializer(sessions, many=True).data,
        'total_remaining_mb': int(total_remaining),
        'privacy_note': PRIVACY_NOTE,
    })


@api_view(['POST'])
def stop_session(request, pk):
    """Stop a session owned by the requesting token."""
    user_hash = _required_user_hash(request)
    session = SponsoredSession.objects.select_related(
        'campaign', 'campaign__sponsor',
    ).filter(pk=pk, user_hash=user_hash).first()
    if session is None:
        return Response({'detail': 'Session not found.'}, status=status.HTTP_404_NOT_FOUND)

    session.stop()
    return Response(SessionSerializer(session).data)


@api_view(['PATCH'])
def update_scope(request, pk):
    """Update allowed sites/apps, rejecting anything the sponsor did not approve."""
    user_hash = _required_user_hash(request)
    session = SponsoredSession.objects.select_related(
        'campaign', 'campaign__sponsor',
    ).filter(pk=pk, user_hash=user_hash).first()
    if session is None:
        return Response({'detail': 'Session not found.'}, status=status.HTTP_404_NOT_FOUND)

    serializer = ScopeSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    approved_domains = session.campaign.approved_domains or []
    approved_apps = session.campaign.approved_apps or []

    if 'allowed_domains' in serializer.validated_data:
        requested_domains = serializer.validated_data.get('allowed_domains') or []
        if any(domain not in approved_domains for domain in requested_domains):
            return Response(
                {'detail': 'Scope includes domains not approved by the campaign.'},
                status=status.HTTP_400_BAD_REQUEST,
            )
        session.allowed_domains = requested_domains

    if 'allowed_apps' in serializer.validated_data:
        requested_apps = serializer.validated_data.get('allowed_apps') or []
        if any(app not in approved_apps for app in requested_apps):
            return Response(
                {'detail': 'Scope includes apps not approved by the campaign.'},
                status=status.HTTP_400_BAD_REQUEST,
            )
        session.allowed_apps = requested_apps

    session.save(update_fields=['allowed_domains', 'allowed_apps'])
    return Response(SessionSerializer(session).data)


@api_view(['POST'])
def record_usage(request, pk):
    """Record coarse usage, clamp at the cap, and report fair-use events."""
    user_hash = _optional_user_hash(request)
    session = SponsoredSession.objects.select_related(
        'campaign', 'campaign__sponsor',
    ).filter(pk=pk, user_hash=user_hash).first()
    if session is None:
        return Response({'detail': 'Session not found.'}, status=status.HTTP_404_NOT_FOUND)

    serializer = UsageSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    amount_mb = serializer.validated_data['amount_mb']
    destination_category = serializer.validated_data.get('destination_category') or 'unknown'

    events = session.record_usage(amount_mb, destination_category)
    return Response({
        'session': SessionSerializer(session).data,
        'fair_use_events': FairUseEventBriefSerializer(events, many=True).data,
    })


def _guard_demo_mode(request):
    """In pilot mode (DEMO_MODE=False), require a staff login for mutations."""
    if not settings.DEMO_MODE and not request.user.is_active:
        return Response(
            {'detail': 'Staff authentication is required in this deployment.'},
            status=status.HTTP_403_FORBIDDEN,
        )
    if not settings.DEMO_MODE and not request.user.is_staff:
        return Response(
            {'detail': 'Staff privileges are required for this action.'},
            status=status.HTTP_403_FORBIDDEN,
        )
    return None


@api_view(['GET', 'POST'])
def campaigns(request):
    """List campaigns or create a new campaign for an existing sponsor."""
    if request.method == 'GET':
        qs = Campaign.objects.select_related('sponsor').order_by('-created_at')
        sponsor_id = request.query_params.get('sponsor_id')
        if sponsor_id:
            qs = qs.filter(sponsor_id=sponsor_id)
        return Response(CampaignSerializer(qs, many=True).data)

    denied = _guard_demo_mode(request)
    if denied is not None:
        return denied
    serializer = CampaignSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    campaign = serializer.save()
    return Response(
        CampaignSerializer(campaign).data,
        status=status.HTTP_201_CREATED,
    )


@api_view(['GET'])
def sponsors(request):
    """List sponsors for pickers and lightweight admin pages."""
    return Response(SponsorSerializer(Sponsor.objects.all(), many=True).data)


@api_view(['GET'])
def sponsor_dashboard(request):
    """Aggregate-only sponsor dashboard; no individual activity is exposed."""
    sponsor_id = request.query_params.get('sponsor_id')
    campaigns_qs = Campaign.objects.select_related('sponsor').order_by('-created_at')
    if sponsor_id:
        try:
            sponsor_pk = int(sponsor_id)
        except (TypeError, ValueError):
            return Response(
                {'detail': 'sponsor_id must be an integer.'},
                status=status.HTTP_400_BAD_REQUEST,
            )
        if not Sponsor.objects.filter(pk=sponsor_pk).exists():
            return Response({'detail': 'Sponsor not found.'}, status=status.HTTP_404_NOT_FOUND)
        campaigns_qs = campaigns_qs.filter(sponsor_id=sponsor_pk)

    now = timezone.now()
    campaign_list = list(campaigns_qs)
    campaign_ids = [campaign.pk for campaign in campaign_list]
    metrics = {campaign.pk: _campaign_metrics(campaign, now) for campaign in campaign_list}

    total_budget_mb = sum(int(campaign.budget_mb) for campaign in campaign_list)
    spent_mb = sum(item['data_mb'] for item in metrics.values())
    total_cost = sum(
        Decimal(item['cost']) for item in metrics.values()
    ) if metrics else Decimal('0')
    active_sessions = sum(item['active_sessions'] for item in metrics.values())
    availability = _percent(
        DailyAggregate.objects.filter(campaign_id__in=campaign_ids)
        .aggregate(value=Avg('availability_pct'))['value']
    )

    campaign_rows = []
    for campaign in campaign_list:
        item = metrics[campaign.pk]
        campaign_rows.append({
            'id': campaign.pk,
            'name': campaign.name,
            'status': campaign.status,
            'model_type': campaign.model_type,
            'budget_mb': int(campaign.budget_mb),
            'spent_mb': item['data_mb'],
            'remaining_mb': max(0, int(campaign.budget_mb) - item['data_mb']),
            'sessions': item['sessions'],
            'data_mb': item['data_mb'],
            'cost': item['cost'],
            'fair_use_events': item['fair_use_events'],
        })

    currency = campaign_list[0].currency if campaign_list else 'USD'
    return Response({
        'summary': {
            'total_budget_mb': int(total_budget_mb),
            'spent_mb': int(spent_mb),
            'remaining_budget_mb': max(0, int(total_budget_mb) - int(spent_mb)),
            'total_cost': _money(total_cost),
            'currency': currency,
            'active_sessions': int(active_sessions),
            'availability_pct': availability,
        },
        'campaigns': campaign_rows,
        'daily': _serialize_daily(_daily_rows(campaign_ids)),
        'fair_use_alerts': _fair_use_alerts(campaign_ids),
    })


@api_view(['GET'])
def isp_dashboard(request):
    """Aggregate-only connectivity dashboard for ISPs and network operators."""
    now = timezone.now()
    campaign_list = list(Campaign.objects.select_related('sponsor'))
    campaign_ids = [campaign.pk for campaign in campaign_list]
    metrics = {campaign.pk: _campaign_metrics(campaign, now) for campaign in campaign_list}

    daily_rows = list(_daily_rows(campaign_ids))
    total_data_mb = sum(int(row['data_mb'] or 0) for row in daily_rows)
    if total_data_mb == 0:
        total_data_mb = sum(item['data_mb'] for item in metrics.values())
    total_cost = sum(Decimal(item['cost']) for item in metrics.values()) if metrics else Decimal('0')

    by_campaign = [
        {
            'id': campaign.pk,
            'name': campaign.name,
            'sponsor_name': campaign.sponsor.name,
            'data_mb': metrics[campaign.pk]['data_mb'],
            'sessions': metrics[campaign.pk]['sessions'],
            'availability_pct': metrics[campaign.pk]['availability_pct'],
            'cost': metrics[campaign.pk]['cost'],
        }
        for campaign in campaign_list
    ]

    return Response({
        'summary': {
            'active_campaigns': sum(1 for campaign in campaign_list if campaign.is_active_at(now)),
            'sponsored_sessions': SponsoredSession.objects.count(),
            'total_data_mb': int(total_data_mb),
            'total_cost': _money(total_cost),
            'avg_availability_pct': _percent(
                DailyAggregate.objects.aggregate(value=Avg('availability_pct'))['value']
            ),
        },
        'by_campaign': by_campaign,
        'daily': _serialize_daily(daily_rows),
    })


@api_view(['GET', 'POST'])
def support_tickets(request):
    """Create a support/dispute ticket or list the token's own tickets."""
    if request.method == 'POST':
        serializer = TicketCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user_hash = _optional_user_hash(request)

        campaign = None
        campaign_id = serializer.validated_data.get('campaign_id')
        if campaign_id:
            campaign = Campaign.objects.filter(pk=campaign_id).first()
            if campaign is None:
                return Response(
                    {'campaign_id': 'Campaign not found.'},
                    status=status.HTTP_400_BAD_REQUEST,
                )

        ticket = SupportTicket.objects.create(
            user_hash=user_hash,
            campaign=campaign,
            kind=serializer.validated_data['kind'],
            message=serializer.validated_data['message'],
        )
        return Response(
            SupportTicketSerializer(ticket).data,
            status=status.HTTP_201_CREATED,
        )

    user_hash = _optional_user_hash(request)
    tickets = SupportTicket.objects.select_related('campaign').filter(
        user_hash=user_hash,
    ).order_by('-created_at')[:50]
    return Response(SupportTicketSerializer(tickets, many=True).data)


@api_view(['GET'])
def health(request):
    """Readiness endpoint used by Render health checks and monitors."""
    try:
        with connection.cursor() as cursor:
            cursor.execute('SELECT 1')
    except Exception:
        return Response(
            {'status': 'error', 'service': 'reverse-browse', 'database': 'unavailable'},
            status=status.HTTP_503_SERVICE_UNAVAILABLE,
        )
    return Response({
        'status': 'ok',
        'service': 'reverse-browse',
        'database': 'ok',
        'demo_mode': settings.DEMO_MODE,
    })


@api_view(['POST'])
def browse(request, pk):
    """Gate one browsing attempt on an active sponsored session.

    This is the functional core of reverse browsing: the destination is checked
    against the sponsor-approved scope and the session's remaining data, and
    only the amount of data and a coarse category are recorded. The URL or
    hostname is never persisted, logged to the database, or shared with the
    sponsor or ISP.
    """
    user_hash = _required_user_hash(request)
    session = SponsoredSession.objects.select_related(
        'campaign', 'campaign__sponsor',
    ).filter(pk=pk, user_hash=user_hash).first()
    if session is None:
        return Response({'detail': 'Session not found.'}, status=status.HTTP_404_NOT_FOUND)

    serializer = BrowseSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    session.refresh_status()
    if session.status != 'active':
        return Response(
            {'allowed': False, 'detail': f'This session is {session.status}.'},
            status=status.HTTP_403_FORBIDDEN,
        )
    if session.remaining_mb <= 0:
        return Response(
            {'allowed': False, 'detail': 'No sponsored data remaining in this session.'},
            status=status.HTTP_403_FORBIDDEN,
        )

    raw = serializer.validated_data['destination'].strip()
    candidate = raw if '://' in raw else 'https://' + raw
    parsed = urlparse(candidate)
    host = (parsed.hostname or '').lower()
    if parsed.scheme not in ('http', 'https') or not host or '.' not in host:
        return Response(
            {'allowed': False, 'detail': 'Enter a valid website address (for example learn.example.org).'},
            status=status.HTTP_400_BAD_REQUEST,
        )

    app = serializer.validated_data.get('app', '').strip()
    allowed_apps = session.allowed_apps or []
    if app and allowed_apps and app not in allowed_apps:
        return Response(
            {'allowed': False, 'detail': 'This app is not approved for sponsored data.'},
            status=status.HTTP_403_FORBIDDEN,
        )

    allowed_domains = session.allowed_domains or []
    if not services.domain_allowed(host, allowed_domains):
        return Response(
            {
                'allowed': False,
                'detail': 'This destination is outside the approved sponsored scope.',
                'approved_domains': allowed_domains,
            },
            status=status.HTTP_403_FORBIDDEN,
        )

    requested_mb = min(
        int(serializer.validated_data['estimated_mb']),
        session.remaining_mb,
    )
    events = session.record_usage(
        requested_mb,
        serializer.validated_data['category'],
    )
    launch_url = f'{parsed.scheme}://{parsed.netloc}{parsed.path or ""}'
    if parsed.query:
        launch_url += '?' + parsed.query
    return Response({
        'allowed': True,
        'launch_url': launch_url,
        'message': f'Sponsored browsing approved. {requested_mb} MB charged to {session.campaign.sponsor.name}.',
        'session': SessionSerializer(session).data,
        'fair_use_events': FairUseEventBriefSerializer(events, many=True).data,
    })


@api_view(['GET', 'POST'])
def vouchers(request):
    """List gift vouchers, or create a batch of codes for a campaign.

    Codes are fixed data bundles a sponsor can hand out without collecting any
    personal details from the redeeming user.
    """
    if request.method == 'POST':
        denied = _guard_demo_mode(request)
        if denied is not None:
            return denied
        serializer = SponsorVoucherCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        campaign = Campaign.objects.filter(
            pk=serializer.validated_data['campaign_id'],
        ).first()
        if campaign is None:
            return Response(
                {'campaign_id': 'Campaign not found.'},
                status=status.HTTP_400_BAD_REQUEST,
            )
        count = max(1, min(int(serializer.validated_data.get('count', 1) or 1), 100))
        codes = []
        for _ in range(count):
            code = _generate_voucher_code()
            SponsorVoucher.objects.create(
                sponsor=campaign.sponsor,
                campaign=campaign,
                code=code,
                bundle_mb=serializer.validated_data['bundle_mb'],
                label=serializer.validated_data.get('label', '') or '',
                expires_at=serializer.validated_data['expires_at'],
            )
            codes.append(code)
        return Response(
            {'codes': codes, 'message': f'{count} gift code(s) created.'},
            status=status.HTTP_201_CREATED,
        )

    voucher_list = SponsorVoucher.objects.select_related(
        'sponsor', 'campaign',
    ).order_by('-created_at')[:50]
    return Response(SponsorVoucherSerializer(voucher_list, many=True).data)


@api_view(['POST'])
def redeem_voucher_view(request):
    """Redeem a gift code and grant its data bundle to the anonymous user."""
    serializer = RedeemVoucherSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    user_hash = _optional_user_hash(request)
    session, message = services.redeem_voucher(user_hash, serializer.validated_data['code'])
    if session is None:
        return Response({'detail': message}, status=status.HTTP_400_BAD_REQUEST)
    return Response({
        'session': SessionSerializer(session).data,
        'message': message,
    })


@api_view(['GET', 'POST'])
def sponsor_requests(request):
    """Create or list sponsorship requests (users ask a sponsor to fund access)."""
    if request.method == 'POST':
        serializer = SponsorRequestCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user_hash = _optional_user_hash(request)
        sponsor = Sponsor.objects.filter(
            code__iexact=serializer.validated_data['sponsor_code'],
        ).first()
        if sponsor is None:
            return Response(
                {'sponsor_code': 'Sponsor code not found.'},
                status=status.HTTP_400_BAD_REQUEST,
            )
        request_obj = services.create_sponsor_request(
            user_hash,
            sponsor,
            purpose=serializer.validated_data.get('purpose', 'other'),
        )
        message = serializer.validated_data.get('message') or ''
        if message:
            request_obj.message = message
            request_obj.save(update_fields=['message'])
        return Response(
            SponsorRequestSerializer(request_obj).data,
            status=status.HTTP_201_CREATED,
        )

    # Sponsors can view the incoming request queue with ?all=1 (demo mode or
    # authenticated staff). Otherwise users only see their own requests.
    show_all = request.query_params.get('all') in ('1', 'true', 'yes')
    if show_all and (settings.DEMO_MODE or request.user.is_staff):
        requests_qs = SponsorRequest.objects.select_related(
            'sponsor', 'campaign',
        ).order_by('-created_at')[:100]
    else:
        user_hash = _optional_user_hash(request)
        requests_qs = SponsorRequest.objects.select_related(
            'sponsor', 'campaign',
        ).filter(user_hash=user_hash).order_by('-created_at')[:50]
    return Response(SponsorRequestSerializer(requests_qs, many=True).data)


@api_view(['POST'])
def decide_sponsor_request(request, pk):
    """Approve or deny a pending sponsorship request."""
    denied = _guard_demo_mode(request)
    if denied is not None:
        return denied
    serializer = SponsorRequestDecisionSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    request_obj = SponsorRequest.objects.filter(pk=pk).first()
    if request_obj is None:
        return Response({'detail': 'Request not found.'}, status=status.HTTP_404_NOT_FOUND)
    if request_obj.status != 'pending':
        return Response(
            {'detail': 'This request has already been decided.'},
            status=status.HTTP_400_BAD_REQUEST,
        )
    request_obj, _message = services.decide_sponsor_request(
        request_obj, serializer.validated_data['decision'],
    )
    return Response(SponsorRequestSerializer(request_obj).data)


@api_view(['POST'])
def report_availability(request):
    """ISP records a network-wide service availability sample for today.

    Stored as a network-wide aggregate row - never linked to an individual user.
    """
    denied = _guard_demo_mode(request)
    if denied is not None:
        return denied
    serializer = AvailabilityReportSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    today = timezone.localdate()
    value = serializer.validated_data['availability_pct']
    row, _created = DailyAggregate.objects.update_or_create(
        campaign=None,
        date=today,
        defaults={
            'availability_pct': value,
            'data_mb': 0,
            'cost': Decimal('0.00'),
            'impressions': 0,
            'active_sessions': 0,
        },
    )
    return Response({'message': 'Availability sample recorded for today.'})


# ---------------------------------------------------------------------------
# Data Transfer — person-to-person sponsored data sharing
# ---------------------------------------------------------------------------

@api_view(['GET', 'POST'])
def data_transfers(request):
    """List the token's data transfers, or create a new one.

    A user can transfer a portion of remaining sponsored data from one of their
    active sessions to another anonymous user. No browsing history or PII is
    exchanged — only an opaque token hash and a data amount.
    """
    if request.method == 'POST':
        serializer = DataTransferCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user_hash = _optional_user_hash(request)

        from_session = SponsoredSession.objects.filter(
            pk=serializer.validated_data['from_session_id'],
            user_hash=user_hash,
            status='active',
        ).select_related('campaign').first()
        if from_session is None:
            return Response({'detail': 'Source session not found or not active.'},
                            status=status.HTTP_404_NOT_FOUND)

        amount = serializer.validated_data['amount_mb']
        if amount > from_session.remaining_mb:
            return Response({'amount_mb': 'Not enough remaining data in this session.'},
                            status=status.HTTP_400_BAD_REQUEST)

        to_user_hash = serializer.validated_data['to_user_hash']
        transfer = DataTransfer.objects.create(
            from_user_hash=user_hash,
            to_user_hash=to_user_hash,
            from_session=from_session,
            amount_mb=amount,
        )
        transfer, message = services.complete_data_transfer(transfer)
        return Response(
            {**DataTransferSerializer(transfer).data, 'message': message},
            status=status.HTTP_201_CREATED,
        )

    user_hash = _optional_user_hash(request)
    transfers = (DataTransfer.objects.select_related('from_session__campaign')
                 .filter(from_user_hash=user_hash).order_by('-created_at')[:50])
    return Response(DataTransferSerializer(transfers, many=True).data)


# ---------------------------------------------------------------------------
# Emergency Access — zero-data access for critical services
# ---------------------------------------------------------------------------

@api_view(['GET', 'POST'])
def emergency_access(request):
    """List the token's emergency grants, or request a new one.

    Emergency access provides a small fixed bundle for critical services
    (health, education, government) when a customer has zero data.
    """
    if request.method == 'POST':
        serializer = EmergencyAccessCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user_hash = _optional_user_hash(request)

        grant = EmergencyAccess.objects.create(
            user_hash=user_hash,
            service_type=serializer.validated_data['service_type'],
            data_mb=serializer.validated_data['data_mb'],
            expires_at=timezone.now() + timezone.timedelta(days=1),
        )
        ConsentEvent.objects.create(
            user_hash=user_hash, campaign=None, action='emergency',
            detail=f'Emergency access: {grant.service_type} ({grant.data_mb} MB)',
        )
        return Response(EmergencyAccessSerializer(grant).data,
                        status=status.HTTP_201_CREATED)

    user_hash = _optional_user_hash(request)
    grants = EmergencyAccess.objects.filter(user_hash=user_hash).order_by('-created_at')[:50]
    return Response(EmergencyAccessSerializer(grants, many=True).data)


# ---------------------------------------------------------------------------
# CSV export — aggregate-only reporting for sponsors / ISPs
# ---------------------------------------------------------------------------

@api_view(['GET'])
def export_csv(request):
    """Export aggregate campaign usage as CSV.

    Intended for sponsor/ISP reporting. Contains only campaign-level totals —
    no individual browsing activity, URLs, or user identifiers.
    """
    campaign_id = request.query_params.get('campaign_id')
    qs = DailyAggregate.objects.all()
    if campaign_id:
        qs = qs.filter(campaign_id=campaign_id)
    qs = qs.select_related('campaign').order_by('-date')

    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="reverse_browse_aggregate.csv"'
    writer = csv.writer(response)
    writer.writerow(['date', 'campaign', 'sponsor', 'active_sessions', 'data_mb',
                     'cost', 'impressions', 'availability_pct'])
    for row in qs:
        writer.writerow([
            row.date.isoformat(),
            row.campaign.name if row.campaign else 'network-wide',
            row.campaign.sponsor.name if (row.campaign and row.campaign.sponsor) else '',
            row.active_sessions,
            row.data_mb,
            row.cost,
            row.impressions,
            row.availability_pct,
        ])
    return response
