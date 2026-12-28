"""Generate print-ready PDF reports for Safaricom Customer Care shop presentations.

Usage:
    python manage.py generate_pdfs [--output-dir DIR] [--sponsor-id ID]

Produces:
    - reverse_browse_full_report.pdf        (full simulation report)
    - reverse_browse_sponsor_report.pdf     (sponsor aggregate report)
    - reverse_browse_isp_report.pdf         (ISP/network aggregate report)

All reports are privacy-safe: campaign-level aggregates only, no browsing history.
"""

from django.core.management.base import BaseCommand
from django.conf import settings
from pathlib import Path

from sponsorship.pdf_report import (
    sponsor_report_pdf,
    isp_report_pdf,
    full_report_pdf,
)


class Command(BaseCommand):
    help = 'Generate print-ready PDF reports for Safaricom Customer Care shop presentations.'

    def add_arguments(self, parser):
        parser.add_argument(
            '--output-dir',
            type=str,
            default='docs/generated',
            help='Directory to write generated PDFs into (default: docs/generated).',
        )
        parser.add_argument(
            '--sponsor-id',
            type=int,
            default=None,
            help='Optional sponsor ID to scope the sponsor report.',
        )

    def handle(self, *args, **options):
        output_dir = Path(options['output_dir'])
        output_dir.mkdir(parents=True, exist_ok=True)

        sponsor_id = options['sponsor_id']

        files = []
        try:
            files.append(full_report_pdf(str(output_dir / 'reverse_browse_full_report.pdf')))
            self.stdout.write(self.style.SUCCESS(
                f'Generated {files[-1]}'
            ))
        except Exception as exc:  # pragma: no cover - defensive
            self.stderr.write(self.style.ERROR(f'Full report failed: {exc}'))

        try:
            files.append(sponsor_report_pdf(
                str(output_dir / 'reverse_browse_sponsor_report.pdf'),
                sponsor_id=sponsor_id,
            ))
            self.stdout.write(self.style.SUCCESS(
                f'Generated {files[-1]}'
            ))
        except Exception as exc:  # pragma: no cover - defensive
            self.stderr.write(self.style.ERROR(f'Sponsor report failed: {exc}'))

        try:
            files.append(isp_report_pdf(str(output_dir / 'reverse_browse_isp_report.pdf')))
            self.stdout.write(self.style.SUCCESS(
                f'Generated {files[-1]}'
            ))
        except Exception as exc:  # pragma: no cover - defensive
            self.stderr.write(self.style.ERROR(f'ISP report failed: {exc}'))

        self.stdout.write(self.style.SUCCESS(
            f'PDF reports written to {output_dir.resolve()}'
        ))
