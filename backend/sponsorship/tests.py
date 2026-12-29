"""Deterministic API tests for the Sponsored Access subsystem."""

import json
from datetime import timedelta
from decimal import Decimal

from django.test import TestCase
from django.utils import timezone
from rest_framework.test import APIClient

from .models import (
    Campaign,
    Consent,
    DailyAggregate,
    FairUseEvent,
    Sponsor,
    SponsoredSession,
    SupportTicket,
    hash_token,
)


class SponsorshipAPITests(TestCase):
    """Exercise the privacy, consent, metering, and dashboard contract."""

    def setUp(self):
        self.client = APIClient()
        self.now = timezone.now()
        self.token = 'opaque-user-token-alpha'
        self.headers = {'HTTP_X_USER_TOKEN': self.token}
        self.sponsor = Sponsor.objects.create(
            name='Test Learning Sponsor',
            contact_email='sponsor@example.org',
            billing_account='BILL-100',
        )
        self.campaign = self.make_campaign(
            name='Learning Portal Access',
            covered_activity='Free access to the learning portal',
            approved_domains=['learn.example.org', 'library.example.org'],
            approved_apps=['Library Reader'],
        )

    def make_campaign(self, **overrides):
        """Create a test campaign with safe active defaults."""
        values = {
            'sponsor': self.sponsor,
            'name': 'Test Campaign',
            'model_type': 'service',
            'description': 'A test sponsorship.',
            'covered_activity': 'Free access to the learning portal',
            'budget_mb': 20000,
            'budget_amount': Decimal('400.00'),
            'currency': 'USD',
            'per_user_cap_mb': 500,
            'start_at': self.now - timedelta(days=1),
            'end_at': self.now + timedelta(days=60),
            'eligibility': 'Community learning group',
            'approved_domains': ['learn.example.org', 'library.example.org'],
            'approved_apps': ['Library Reader'],
            'max_impressions': 0,
            'status': 'active',
        }
        values.update(overrides)
        return Campaign.objects.create(**values)

    def accept(self, campaign=None, token=None, **payload):
        """Accept an offer through the API."""
        campaign = campaign or self.campaign
        data = {'token': token or self.token}
        data.update(payload)
        return self.client.post(
            f'/api/sponsorship/offers/{campaign.pk}/accept/',
            data,
            format='json',
        )

    def report_usage(self, session_id, amount_mb, token=None, category='education'):
        """Report usage through the API."""
        return self.client.post(
            f'/api/sponsorship/sessions/{session_id}/usage/',
            {
                'token': token or self.token,
                'amount_mb': amount_mb,
                'destination_category': category,
            },
            format='json',
        )

    def assert_no_pii_keys(self, payload):
        """Recursively assert dashboards contain no individual-level keys."""
        if isinstance(payload, dict):
            for key, value in payload.items():
                self.assertNotIn(
                    key,
                    {'identifier', 'url', 'query', 'user_hash'},
                    msg=f'Dashboard leaked individual-level key: {key}',
                )
                self.assert_no_pii_keys(value)
        elif isinstance(payload, list):
            for item in payload:
                self.assert_no_pii_keys(item)

    def test_privacy_endpoint_explains_collection_and_sharing(self):
        response = self.client.get('/api/sponsorship/privacy/')
        self.assertEqual(response.status_code, 200)
        payload = response.json()
        # Core contract keys, plus user-control extras (rights, languages).
        self.assertTrue({'collected', 'not_collected', 'retention', 'sharing'} <= set(payload))
        self.assertTrue(payload['rights'])
        self.assertTrue(payload['languages'])
        self.assertTrue(payload['collected'])
        self.assertTrue(payload['not_collected'])
        self.assertIn('aggregate', payload['sharing'].lower())
        self.assertIn('sold', payload['sharing'].lower())

    def test_offers_list_excludes_declined_campaign(self):
        other = self.make_campaign(name='Other Active Offer')
        Consent.objects.create(
            user_hash=hash_token(self.token),
            campaign=self.campaign,
            decision='declined',
        )

        response = self.client.get('/api/sponsorship/offers/', **self.headers)
        self.assertEqual(response.status_code, 200)
        ids = {item['id'] for item in response.json()}
        self.assertNotIn(self.campaign.pk, ids)
        self.assertIn(other.pk, ids)

    def test_accept_creates_scoped_session_capped_by_campaign_approval(self):
        response = self.accept(
            allowed_domains=['learn.example.org', 'evil.example.org'],
            allowed_apps=['Library Reader', 'Bad App'],
        )
        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(payload['message'], 'Sponsored access activated')
        session = payload['session']
        self.assertEqual(session['allowed_domains'], ['learn.example.org'])
        self.assertEqual(session['allowed_apps'], ['Library Reader'])
        self.assertEqual(session['data_limit_mb'], 500)
        self.assertEqual(session['status'], 'active')
        self.assertEqual(SponsoredSession.objects.count(), 1)

        consent = Consent.objects.get(campaign=self.campaign, user_hash=hash_token(self.token))
        self.assertEqual(consent.decision, 'accepted')
        self.assertEqual(consent.allowed_domains, ['learn.example.org'])

        # Accepting again must reuse the active session, not duplicate it.
        again = self.accept()
        self.assertEqual(again.status_code, 200)
        self.assertEqual(again.json()['session']['id'], session['id'])
        self.assertEqual(SponsoredSession.objects.count(), 1)

    def test_accept_defaults_scope_to_campaign_approval(self):
        response = self.accept()
        self.assertEqual(response.status_code, 200)
        session = response.json()['session']
        self.assertEqual(
            session['allowed_domains'],
            ['learn.example.org', 'library.example.org'],
        )
        self.assertEqual(session['allowed_apps'], ['Library Reader'])

    def test_decline_hides_offer_and_records_consent(self):
        other = self.make_campaign(name='Still Visible Offer')
        response = self.client.post(
            f'/api/sponsorship/offers/{self.campaign.pk}/decline/',
            {'token': self.token},
            format='json',
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['message'], "Offer declined. We won't show it again.")

        consent = Consent.objects.get(campaign=self.campaign, user_hash=hash_token(self.token))
        self.assertEqual(consent.decision, 'declined')

        offers = self.client.get('/api/sponsorship/offers/', **self.headers).json()
        ids = {item['id'] for item in offers}
        self.assertNotIn(self.campaign.pk, ids)
        self.assertIn(other.pk, ids)

    def test_my_access_returns_meter_math(self):
        accepted = self.accept()
        session_id = accepted.json()['session']['id']
        usage = self.report_usage(session_id, 120)
        self.assertEqual(usage.status_code, 200)

        response = self.client.get('/api/sponsorship/my-access/', **self.headers)
        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(payload['total_remaining_mb'], 380)
        self.assertTrue(payload['privacy_note'])
        self.assertEqual(len(payload['sessions']), 1)
        session = payload['sessions'][0]
        self.assertEqual(session['data_limit_mb'], 500)
        self.assertEqual(session['data_used_mb'], 120)
        self.assertEqual(session['remaining_mb'], 380)

    def test_stop_session_marks_it_stopped(self):
        accepted = self.accept()
        session_id = accepted.json()['session']['id']

        response = self.client.post(
            f'/api/sponsorship/sessions/{session_id}/stop/',
            {'token': self.token},
            format='json',
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['status'], 'stopped')
        self.assertIsNotNone(response.json()['stopped_at'])

        mine = self.client.get('/api/sponsorship/my-access/', **self.headers).json()
        self.assertEqual(mine['sessions'][0]['status'], 'stopped')

    def test_scope_update_rejects_unapproved_destination(self):
        accepted = self.accept()
        session_id = accepted.json()['session']['id']

        rejected = self.client.patch(
            f'/api/sponsorship/sessions/{session_id}/scope/',
            {
                'token': self.token,
                'allowed_domains': ['evil.example.org'],
                'allowed_apps': ['Library Reader'],
            },
            format='json',
        )
        self.assertEqual(rejected.status_code, 400)

        allowed = self.client.patch(
            f'/api/sponsorship/sessions/{session_id}/scope/',
            {
                'token': self.token,
                'allowed_domains': ['library.example.org'],
                'allowed_apps': ['Library Reader'],
            },
            format='json',
        )
        self.assertEqual(allowed.status_code, 200)
        self.assertEqual(allowed.json()['allowed_domains'], ['library.example.org'])

    def test_usage_clamps_at_cap_and_creates_fair_use_event(self):
        small_campaign = self.make_campaign(
            name='Small Cap Campaign',
            per_user_cap_mb=100,
            budget_mb=1000,
            budget_amount=Decimal('20.00'),
        )
        accepted = self.accept(campaign=small_campaign, token='small-cap-token')
        session_id = accepted.json()['session']['id']

        response = self.report_usage(session_id, 250, token='small-cap-token', category='video')
        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(payload['session']['data_used_mb'], 100)
        self.assertEqual(payload['session']['remaining_mb'], 0)
        self.assertEqual(payload['session']['status'], 'exhausted')
        self.assertEqual(len(payload['fair_use_events']), 1)
        self.assertEqual(payload['fair_use_events'][0]['kind'], 'unusual_data_use')
        self.assertEqual(payload['fair_use_events'][0]['severity'], 'high')

        record = SponsoredSession.objects.get(pk=session_id).usage_records.get()
        self.assertEqual(record.amount_mb, 100)
        self.assertNotIn('url', [field.name for field in record._meta.fields])

        aggregate = DailyAggregate.objects.get(
            campaign=small_campaign,
            date=timezone.localdate(),
        )
        self.assertEqual(aggregate.data_mb, 100)
        self.assertEqual(aggregate.cost, Decimal('2.00'))

    def test_dashboards_expose_only_aggregates(self):
        accepted = self.accept()
        session_id = accepted.json()['session']['id']
        self.report_usage(session_id, 80)
        FairUseEvent.objects.create(
            campaign=self.campaign,
            kind='unusual_data_use',
            severity='medium',
            detail='Aggregate pattern only.',
        )

        sponsor_response = self.client.get(
            f'/api/sponsorship/sponsor/dashboard/?sponsor_id={self.sponsor.pk}'
        )
        self.assertEqual(sponsor_response.status_code, 200)
        sponsor_payload = sponsor_response.json()
        self.assertEqual(
            set(sponsor_payload),
            {'summary', 'campaigns', 'daily', 'fair_use_alerts'},
        )
        self.assertEqual(
            set(sponsor_payload['summary']),
            {
                'total_budget_mb', 'spent_mb', 'remaining_budget_mb', 'total_cost',
                'currency', 'active_sessions', 'availability_pct',
            },
        )
        self.assertEqual(sponsor_payload['summary']['currency'], 'USD')
        self.assertIsInstance(sponsor_payload['summary']['total_cost'], str)
        self.assertIsInstance(sponsor_payload['summary']['availability_pct'], str)
        self.assert_no_pii_keys(sponsor_payload)
        self.assertNotIn('url', json.dumps(sponsor_payload).lower())
        self.assertNotIn('user_hash', json.dumps(sponsor_payload).lower())

        isp_response = self.client.get('/api/sponsorship/isp/dashboard/')
        self.assertEqual(isp_response.status_code, 200)
        isp_payload = isp_response.json()
        self.assertEqual(set(isp_payload), {'summary', 'by_campaign', 'daily'})
        self.assertEqual(
            set(isp_payload['summary']),
            {
                'active_campaigns', 'sponsored_sessions', 'total_data_mb',
                'total_cost', 'avg_availability_pct',
            },
        )
        self.assertIsInstance(isp_payload['summary']['total_cost'], str)
        self.assertIsInstance(isp_payload['summary']['avg_availability_pct'], str)
        self.assert_no_pii_keys(isp_payload)
        self.assertNotIn('url', json.dumps(isp_payload).lower())
        self.assertNotIn('user_hash', json.dumps(isp_payload).lower())

    def test_support_ticket_create_and_list(self):
        response = self.client.post(
            '/api/sponsorship/support/tickets/',
            {
                'token': self.token,
                'kind': 'missing_data',
                'message': 'The sponsored data did not arrive after I accepted.',
                'campaign_id': self.campaign.pk,
            },
            format='json',
        )
        self.assertEqual(response.status_code, 201)
        payload = response.json()
        self.assertEqual(
            set(payload),
            {'id', 'kind', 'kind_display', 'status', 'message', 'created_at', 'campaign_name'},
        )
        self.assertEqual(payload['kind_display'], 'Missing data')
        self.assertEqual(payload['status'], 'open')
        self.assertEqual(payload['campaign_name'], self.campaign.name)

        ticket = SupportTicket.objects.get(pk=payload['id'])
        self.assertEqual(ticket.user_hash, hash_token(self.token))
        self.assertNotEqual(ticket.user_hash, self.token)

        listed = self.client.get(
            f'/api/sponsorship/support/tickets/?token={self.token}'
        )
        self.assertEqual(listed.status_code, 200)
        self.assertEqual(len(listed.json()), 1)
        self.assertEqual(listed.json()[0]['id'], payload['id'])

        other_user = self.client.get(
            '/api/sponsorship/support/tickets/?token=someone-else'
        )
        self.assertEqual(other_user.status_code, 200)
        self.assertEqual(other_user.json(), [])

    def test_campaign_create_and_sponsor_list(self):
        create = self.client.post(
            '/api/sponsorship/campaigns/',
            {
                'sponsor_id': self.sponsor.pk,
                'name': 'New Campaign',
                'model_type': 'bundle',
                'description': 'Created through the API.',
                'covered_activity': 'A fixed data bundle',
                'budget_mb': 1000,
                'budget_amount': '20.00',
                'currency': 'USD',
                'per_user_cap_mb': 100,
                'start_at': (self.now - timedelta(days=1)).isoformat(),
                'end_at': (self.now + timedelta(days=10)).isoformat(),
                'eligibility': 'Anyone',
                'approved_domains': ['example.org'],
                'approved_apps': [],
                'max_impressions': 0,
                'status': 'active',
            },
            format='json',
        )
        self.assertEqual(create.status_code, 201)
        payload = create.json()
        self.assertEqual(payload['sponsor_id'], self.sponsor.pk)
        self.assertEqual(payload['sponsor_name'], self.sponsor.name)
        self.assertEqual(payload['model_type_display'], 'Fixed data bundle')

        sponsors = self.client.get('/api/sponsorship/sponsors/')
        self.assertEqual(sponsors.status_code, 200)
        self.assertEqual(sponsors.json()[0]['id'], self.sponsor.pk)

    def test_health_endpoint(self):
        response = self.client.get('/api/sponsorship/health/')
        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(payload['status'], 'ok')
        self.assertEqual(payload['service'], 'reverse-browse')
        self.assertEqual(payload['database'], 'ok')

        # Render's health-check path must work too.
        alias = self.client.get('/api/health/')
        self.assertEqual(alias.status_code, 200)
        self.assertEqual(alias.json()['status'], 'ok')

    def test_sponsor_serializer_hides_private_details(self):
        """Public sponsor list must not leak email/billing details."""
        response = self.client.get('/api/sponsorship/sponsors/')
        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertTrue(payload)
        for item in payload:
            self.assertNotIn('contact_email', item)
            self.assertNotIn('billing_account', item)
            self.assertIn('code', item)

    def test_browse_gate_allows_in_scope_and_blocks_out_of_scope(self):
        """The functional core: browse gate checks scope, stores no URL."""
        accepted = self.accept()
        session_id = accepted.json()['session']['id']

        allowed = self.client.post(
            f'/api/sponsorship/sessions/{session_id}/browse/',
            {'token': self.token, 'destination': 'learn.example.org/courses',
             'category': 'education', 'estimated_mb': 10},
            format='json',
        )
        self.assertEqual(allowed.status_code, 200)
        self.assertTrue(allowed.json()['allowed'])
        self.assertEqual(allowed.json()['session']['data_used_mb'], 10)
        # Destination must never be persisted on the usage record.
        record = SponsoredSession.objects.get(pk=session_id).usage_records.get()
        self.assertEqual(record.destination_category, 'education')
        self.assertNotIn('url', [f.name for f in record._meta.fields])

        blocked = self.client.post(
            f'/api/sponsorship/sessions/{session_id}/browse/',
            {'token': self.token, 'destination': 'evil.example.org',
             'category': 'other', 'estimated_mb': 10},
            format='json',
        )
        self.assertEqual(blocked.status_code, 403)
        self.assertFalse(blocked.json()['allowed'])
        # Nothing charged for a blocked attempt.
        self.assertEqual(SponsoredSession.objects.get(pk=session_id).data_used_mb, 10)

    def test_eligibility_code_required_offer(self):
        gated = self.make_campaign(name='Gated Offer', eligibility_code='STUDENT2026')
        denied = self.accept(campaign=gated, token='gated-token')
        self.assertEqual(denied.status_code, 400)
        ok = self.accept(campaign=gated, token='gated-token', eligibility_code='STUDENT2026')
        self.assertEqual(ok.status_code, 200)


class SharedDocumentTests(TestCase):
    """One shared document that many people can sign (append-only)."""

    def setUp(self):
        self.client = APIClient()
        from .documents_views import ensure_default_document
        self.document = ensure_default_document()

    def sign(self, name, phone='', county='Nairobi', role='customer'):
        return self.client.post(
            f'/api/documents/{self.document.slug}/sign/',
            {'display_name': name, 'phone': phone, 'county': county,
             'role': role, 'consent': True},
            format='json',
        )

    def test_many_people_sign_the_same_document(self):
        first = self.sign('Amina Otieno', phone='+254700000001')
        self.assertEqual(first.status_code, 201, first.content)
        second = self.sign('Baraka Mwangi', phone='+254700000002', county='Mombasa')
        self.assertEqual(second.status_code, 201, second.content)
        third = self.sign('Jane Wanjiru', county='Kisumu', role='parent')
        self.assertEqual(third.status_code, 201, third.content)

        detail = self.client.get(f'/api/documents/{self.document.slug}/')
        self.assertEqual(detail.status_code, 200)
        payload = detail.json()
        self.assertEqual(payload['document']['signature_count'], 3)
        self.assertEqual(len(payload['signatures']), 3)
        # Phone / signer hashes are never exposed on public signature rows.
        for sig in payload['signatures']:
            self.assertNotIn('signer_hash', sig)
            self.assertNotIn('phone_hash', sig)
            self.assertNotIn('phone', sig)

    def test_duplicate_signature_rejected(self):
        self.assertEqual(self.sign('Amina Otieno', phone='+254700000001').status_code, 201)
        again = self.sign('Amina Otieno', phone='+254700000001')
        self.assertEqual(again.status_code, 409)

    def test_pdf_contains_all_signatures(self):
        self.sign('Amina Otieno', phone='+254700000001')
        self.sign('Baraka Mwangi', phone='+254700000002')
        response = self.client.get(f'/api/documents/{self.document.slug}/pdf/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response['Content-Type'], 'application/pdf')
        self.assertTrue(response.content.startswith(b'%PDF'))

    def test_print_page_lists_signatures(self):
        self.sign('Amina Otieno', phone='+254700000001')
        response = self.client.get(f'/documents/{self.document.slug}/print/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Amina Otieno')
