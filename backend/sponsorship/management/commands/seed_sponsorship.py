"""Idempotent demo data for the Safaricom Reverse Browse simulation.

Creates Safaricom-branded sponsors/campaigns, aggregate daily rows, and a few
non-identifying fair-use examples. No user sessions or personal data are created.
"""

from datetime import timedelta
from decimal import Decimal

from django.core.management.base import BaseCommand
from django.utils import timezone

from sponsorship.models import (
    Campaign,
    DailyAggregate,
    FairUseEvent,
    Sponsor,
)


class Command(BaseCommand):
    help = 'Seed Safaricom Reverse Browse simulation sponsors/campaigns/aggregates.'

    def handle(self, *args, **options):
        now = timezone.now()

        # Look sponsors up by their unique public code (not name) so re-running
        # the seed is genuinely idempotent even if display names change.
        sponsors = {
            'Safaricom Foundation': Sponsor.objects.update_or_create(
                code='SAFARICOM',
                defaults={
                    'name': 'Safaricom Foundation',
                    'contact_email': 'foundation@safaricom.simulation',
                    'billing_account': 'SAF-SIM-FOUNDATION',
                    'allow_requests': True,
                },
            )[0],
            'M-PESA Partner (Health)': Sponsor.objects.update_or_create(
                code='HEALTH',
                defaults={
                    'name': 'M-PESA Partner (Health)',
                    'contact_email': 'health-partner@safaricom.simulation',
                    'billing_account': 'SAF-SIM-HEALTH',
                    'allow_requests': True,
                },
            )[0],
            'Education Sponsor': Sponsor.objects.update_or_create(
                code='LIBRARY',
                defaults={
                    'name': 'Education Sponsor',
                    'contact_email': 'education@safaricom.simulation',
                    'billing_account': 'SAF-SIM-EDU',
                    'allow_requests': True,
                },
            )[0],
        }

        campaign_defaults = [
            {
                'sponsor': sponsors['Safaricom Foundation'],
                'name': 'Reverse Browse - Essential Services Bundle',
                'model_type': 'bundle',
                'description': 'Safaricom simulation: sponsored data for essential services when a customer has no bundle.',
                'covered_activity': 'Essential services (government, health info, education, support)',
                'budget_mb': 50000,
                'budget_amount': Decimal('0.00'),
                'currency': 'KES',
                'per_user_cap_mb': 200,
                'start_at': now - timedelta(days=7),
                'end_at': now + timedelta(days=60),
                'eligibility': 'Safaricom customers with zero data balance (simulation)',
                'eligibility_code': '',
                'approved_domains': ['safaricom.com', 'ecitizen.go.ke', 'khanacademy.org', 'health.go.ke'],
                'approved_apps': ['MySafaricom', 'Browser', 'WhatsApp (text)'],
                'max_impressions': 0,
                'status': 'active',
            },
            {
                'sponsor': sponsors['Education Sponsor'],
                'name': 'Please Browse Me - Student Study Pack',
                'model_type': 'service',
                'description': 'A sponsor pays for a student to access approved learning sites (Reverse Browse request).',
                'covered_activity': 'Learning portals and exam resources',
                'budget_mb': 20000,
                'budget_amount': Decimal('0.00'),
                'currency': 'KES',
                'per_user_cap_mb': 500,
                'start_at': now - timedelta(days=3),
                'end_at': now + timedelta(days=90),
                'eligibility': 'Students/pilot participants (simulation)',
                'eligibility_code': 'STUDENT2026',
                'approved_domains': ['khanacademy.org', 'wikipedia.org', 'ecitizen.go.ke'],
                'approved_apps': ['Browser', 'Library Reader'],
                'max_impressions': 0,
                'status': 'active',
            },
            {
                'sponsor': sponsors['M-PESA Partner (Health)'],
                'name': 'Health Info Zero-Data Access',
                'model_type': 'service',
                'description': 'Sponsored access to approved health information sites; no browsing history stored.',
                'covered_activity': 'Approved health information websites',
                'budget_mb': 15000,
                'budget_amount': Decimal('0.00'),
                'currency': 'KES',
                'per_user_cap_mb': 150,
                'start_at': now - timedelta(days=1),
                'end_at': now + timedelta(days=45),
                'eligibility': 'All pilot users (simulation)',
                'eligibility_code': '',
                'approved_domains': ['health.go.ke', 'who.int'],
                'approved_apps': ['Browser'],
                'max_impressions': 0,
                'status': 'active',
            },
            {
                'sponsor': sponsors['Safaricom Foundation'],
                'name': 'Ad-Sponsored News Bundle',
                'model_type': 'ad',
                'description': 'A small ad-sponsored bundle for local news and public information.',
                'covered_activity': 'Local news headlines (approved sites)',
                'budget_mb': 8000,
                'budget_amount': Decimal('0.00'),
                'currency': 'KES',
                'per_user_cap_mb': 100,
                'start_at': now - timedelta(days=2),
                'end_at': now + timedelta(days=30),
                'eligibility': 'All users',
                'eligibility_code': '',
                'approved_domains': ['nation.africa', 'standardmedia.co.ke'],
                'approved_apps': ['Browser'],
                'max_impressions': 5000,
                'status': 'active',
            },
        ]

        campaigns = []
        for defaults in campaign_defaults:
            name = defaults.pop('name')
            campaign, _created = Campaign.objects.update_or_create(
                name=name,
                sponsor=defaults['sponsor'],
                defaults=defaults,
            )
            campaigns.append(campaign)

        # Aggregate rows (no personal data) for dashboard charts.
        for campaign_index, campaign in enumerate(campaigns[:3]):
            for day_offset in range(7):
                day = timezone.localdate() - timedelta(days=6 - day_offset)
                data_mb = 250 + (day_offset * 40) + (campaign_index * 30)
                cost = (Decimal(data_mb) * campaign.cost_per_mb).quantize(Decimal('0.01'))
                DailyAggregate.objects.update_or_create(
                    campaign=campaign,
                    date=day,
                    defaults={
                        'active_sessions': 8 + day_offset + campaign_index,
                        'data_mb': data_mb,
                        'cost': cost,
                        'impressions': 40 + (day_offset * 5),
                        'availability_pct': Decimal('99.70') - (Decimal(day_offset) * Decimal('0.05')),
                    },
                )

        active = campaigns[0]
        FairUseEvent.objects.get_or_create(
            campaign=active,
            kind='unusual_data_use',
            detail='Aggregate usage rose above the usual campaign pattern (simulation).',
            defaults={'severity': 'medium', 'session': None},
        )
        FairUseEvent.objects.get_or_create(
            campaign=active,
            kind='rapid_repeat',
            detail='Rapid repeat sessions detected by coarse signal; no personal data stored.',
            defaults={'severity': 'low', 'session': None},
        )

        self.stdout.write(self.style.SUCCESS(
            f'Seeded {len(sponsors)} sponsors, {len(campaigns)} Safaricom simulation campaigns, daily aggregates, and fair-use examples.'
        ))
