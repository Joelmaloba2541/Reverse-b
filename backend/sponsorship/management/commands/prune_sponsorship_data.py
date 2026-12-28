"""Apply the retention periods published on the privacy page.

Suggested schedule (cron or Celery beat):
    python manage.py prune_sponsorship_data
"""

from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from sponsorship.models import (
    ConsentEvent,
    DailyAggregate,
    FairUseEvent,
    SponsorRequest,
    SponsoredSession,
    SupportTicket,
)


class Command(BaseCommand):
    help = 'Delete sponsored-access records older than the published retention periods'

    def add_arguments(self, parser):
        parser.add_argument('--dry-run', action='store_true', help='Report only, delete nothing')

    def handle(self, *args, **options):
        now = timezone.now()
        today = timezone.localdate()
        dry_run = options['dry_run']

        rules = [
            ('sessions', SponsoredSession.objects.filter(started_at__lt=now - timedelta(days=90))),
            ('consent events', ConsentEvent.objects.filter(created_at__lt=now - timedelta(days=90))),
            ('sponsor requests', SponsorRequest.objects.filter(created_at__lt=now - timedelta(days=90))),
            ('fair-use signals', FairUseEvent.objects.filter(created_at__lt=now - timedelta(days=365))),
            ('daily aggregates', DailyAggregate.objects.filter(date__lt=today - timedelta(days=365))),
            ('support tickets', SupportTicket.objects.filter(created_at__lt=now - timedelta(days=730))),
        ]

        for label, queryset in rules:
            count = queryset.count()
            if not dry_run:
                queryset.delete()
            prefix = 'Would delete' if dry_run else 'Deleted'
            self.stdout.write(f'{prefix} {count} {label} record(s).')

        self.stdout.write(self.style.SUCCESS('Retention run complete.'))
