"""Create/refresh the single shared Safaricom representation document."""

from django.core.management.base import BaseCommand

from sponsorship.documents_views import ensure_default_document


class Command(BaseCommand):
    help = 'Ensure the single shared multi-signature document exists.'

    def handle(self, *args, **options):
        doc = ensure_default_document()
        self.stdout.write(self.style.SUCCESS(
            f'Ensured shared signature document: {doc.title} '
            f'({doc.signatures.count()} signature(s)).'
        ))
