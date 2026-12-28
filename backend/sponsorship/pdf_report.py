"""PDF report generator for the Reverse Browse simulation.

Uses fpdf2 (already available as `from fpdf import FPDF`) to produce print-ready,
privacy-safe aggregate reports for Safaricom Customer Care shop presentations,
sponsor dashboards, and ISP dashboards. No individual browsing data, URLs, or
user identifiers are ever included — only campaign-level aggregates.
"""

from __future__ import annotations

from typing import Dict, List

from django.utils import timezone

from fpdf import FPDF

from .models import Campaign, Sponsor


class ReverseBrowsePDF(FPDF):
    """Base PDF with Safaricom-flavoured header/footer and helper methods."""

    def header(self):
        self.set_font('Helvetica', 'B', 14)
        self.set_text_color(0, 128, 64)  # Safaricom green
        self.cell(0, 10, 'Reverse Browse — Safaricom Simulation', new_x='LMARGIN', new_y='NEXT', align='C')
        self.set_font('Helvetica', '', 9)
        self.set_text_color(100, 100, 100)
        self.cell(0, 6, 'Privacy-safe aggregate report · No browsing history stored · '
                        'Generated ' + timezone.now().strftime('%d %b %Y %H:%M UTC'),
                  new_x='LMARGIN', new_y='NEXT', align='C')
        self.ln(4)

    def footer(self):
        self.set_y(-15)
        self.set_font('Helvetica', 'I', 7)
        self.set_text_color(150, 150, 150)
        self.cell(0, 10, f'Page {self.page_no()}  |  Simulation only — not a live Safaricom service',
                  new_x='LMARGIN', new_y='NEXT', align='C')

    def section_title(self, text: str):
        self.set_font('Helvetica', 'B', 12)
        self.set_text_color(0, 128, 64)
        self.cell(0, 8, text, new_x='LMARGIN', new_y='NEXT')
        self.ln(2)

    def subsection(self, text: str):
        self.set_font('Helvetica', 'B', 10)
        self.set_text_color(60, 60, 60)
        self.cell(0, 6, text, new_x='LMARGIN', new_y='NEXT')
        self.ln(1)

    def body(self, text: str, size: int = 9):
        self.set_font('Helvetica', '', size)
        self.set_text_color(40, 40, 40)
        self.multi_cell(0, 5.5, text)
        self.ln(1)

    def kv_row(self, label: str, value: str, label_w: float = 55):
        self.set_font('Helvetica', 'B', 9)
        self.set_text_color(60, 60, 60)
        self.cell(label_w, 6, label, border=0)
        self.set_font('Helvetica', '', 9)
        self.set_text_color(40, 40, 40)
        self.cell(0, 6, value, new_x='LMARGIN', new_y='NEXT')

    def table(self, headers: List[str], rows: List[List[str]], col_widths: List[float] | None = None,
              font_size: int = 8):
        if not col_widths:
            col_widths = [self.w / len(headers)] * len(headers)
        self.set_font('Helvetica', 'B', font_size)
        self.set_text_color(255, 255, 255)
        self.set_fill_color(0, 128, 64)
        for h, w in zip(headers, col_widths):
            self.cell(w, 7, h, border=1, fill=True, align='C')
        self.ln()
        self.set_font('Helvetica', '', font_size)
        self.set_text_color(40, 40, 40)
        fill = False
        for row in rows:
            for cell_text, w in zip(row, col_widths):
                self.cell(w, 6, str(cell_text), border=1, fill=fill)
            self.ln()
            fill = not fill
        self.ln(4)
def _campaign_summary(campaign: Campaign) -> Dict:
    sessions = campaign.sessions.all()
    used = sum(int(s.data_used_mb) for s in sessions)
    remaining = sum(int(s.remaining_mb) for s in sessions if s.status == 'active')
    active = sum(1 for s in sessions if s.status == 'active')
    return {
        'name': campaign.name,
        'sponsor': campaign.sponsor.name,
        'model_type': campaign.get_model_type_display(),
        'budget_mb': int(campaign.budget_mb),
        'used_mb': used,
        'remaining_mb': remaining,
        'sessions': sessions.count(),
        'active_sessions': active,
        'fair_use_events': campaign.fair_use_events.count(),
        'currency': campaign.currency,
    }


def sponsor_report_pdf(path: str, sponsor_id: int | None = None) -> str:
    """Generate a sponsor-focused aggregate PDF report."""
    qs = Campaign.objects.select_related('sponsor').order_by('-created_at')
    if sponsor_id:
        qs = qs.filter(sponsor_id=sponsor_id)
    campaigns = list(qs)

    pdf = ReverseBrowsePDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()

    pdf.section_title('Sponsor Aggregate Report')
    pdf.body(
        'This report contains only campaign-level aggregates. No individual browsing '
        'history, URLs, hostnames, device identifiers, or personal information is included.'
    )

    total_budget = sum(int(c.budget_mb) for c in campaigns)
    total_used = sum(int(s.data_used_mb) for c in campaigns for s in c.sessions.all())
    total_sessions = sum(c.sessions.count() for c in campaigns)
    total_active = sum(1 for c in campaigns for s in c.sessions.all() if s.status == 'active')

    pdf.subsection('Sponsor Summary')
    pdf.kv_row('Total campaigns', str(len(campaigns)))
    pdf.kv_row('Total budget (MB)', str(total_budget))
    pdf.kv_row('Total data used (MB)', str(total_used))
    pdf.kv_row('Total sessions', str(total_sessions))
    pdf.kv_row('Active sessions', str(total_active))

    pdf.subsection('Campaign Details')
    headers = ['Campaign', 'Sponsor', 'Type', 'Budget (MB)', 'Used (MB)',
               'Remaining (MB)', 'Sessions', 'Active', 'Fair-use events']
    rows = []
    for c in campaigns:
        summ = _campaign_summary(c)
        rows.append([
            summ['name'], summ['sponsor'], summ['model_type'], str(summ['budget_mb']),
            str(summ['used_mb']), str(summ['remaining_mb']), str(summ['sessions']),
            str(summ['active_sessions']), str(summ['fair_use_events']),
        ])
    pdf.table(headers, rows, col_widths=[30, 22, 16, 14, 14, 16, 14, 14, 18])

    pdf.output(path)
    return path


def isp_report_pdf(path: str) -> str:
    """Generate an ISP/network-focused aggregate PDF report."""
    campaigns = list(Campaign.objects.select_related('sponsor').order_by('-created_at'))
    now = timezone.now()

    pdf = ReverseBrowsePDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()

    pdf.section_title('ISP / Network Aggregate Report')
    pdf.body(
        'Network-wide sponsored traffic and availability aggregates. Privacy-safe: '
        'no individual browsing activity is exposed.'
    )

    total_sessions = sum(c.sessions.count() for c in campaigns)
    total_active = sum(1 for c in campaigns for s in c.sessions.all()
                       if s.status == 'active' and not s.is_expired)
    total_data = sum(int(s.data_used_mb) for c in campaigns for s in c.sessions.all())
    active_campaigns = sum(1 for c in campaigns if c.is_active_at(now))

    pdf.subsection('Network Summary')
    pdf.kv_row('Active campaigns', str(active_campaigns))
    pdf.kv_row('Total sponsored sessions', str(total_sessions))
    pdf.kv_row('Active sessions', str(total_active))
    pdf.kv_row('Total sponsored data (MB)', str(total_data))

    pdf.subsection('By Campaign')
    headers = ['Campaign', 'Sponsor', 'Data (MB)', 'Sessions', 'Availability (%)']
    rows = []
    for c in campaigns:
        used = sum(int(s.data_used_mb) for s in c.sessions.all())
        avail = (c.daily_aggregates.aggregate(
            avg=models.Avg('availability_pct'))['avg'] or 100)
        rows.append([
            c.name, c.sponsor.name, str(used), str(c.sessions.count()),
            f'{float(avail):.1f}',
        ])
    pdf.table(headers, rows, col_widths=[40, 30, 20, 18, 24])

    pdf.output(path)
    return path


def full_report_pdf(path: str) -> str:
    """Generate the complete proposal/simulation report PDF."""
    campaigns = list(Campaign.objects.select_related('sponsor').order_by('-created_at'))
    sponsors = list(Sponsor.objects.order_by('name'))

    pdf = ReverseBrowsePDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()

    pdf.section_title('Reverse Browse — Full Simulation Report')
    pdf.body(
        'Working simulation of a Safaricom-style "reverse browsing" product: a customer '
        'browses on the charge of another person or sponsor, like Reverse Call but for data.'
    )

    pdf.subsection('Overview')
    pdf.kv_row('Campaigns', str(len(campaigns)))
    pdf.kv_row('Sponsors', str(len(sponsors)))
    total_budget = sum(int(c.budget_mb) for c in campaigns)
    pdf.kv_row('Total sponsored budget (MB)', str(total_budget))

    pdf.subsection('Sponsors')
    for s in sponsors:
        pdf.body(f'• {s.name} (code: {s.code})', size=9)

    pdf.subsection('Campaigns')
    headers = ['Campaign', 'Sponsor', 'Type', 'Budget (MB)', 'Cap per user (MB)',
               'Status', 'Approved domains']
    rows = []
    for c in campaigns:
        rows.append([
            c.name, c.sponsor.name, c.get_model_type_display(), str(c.budget_mb),
            str(c.per_user_cap_mb), c.status, ', '.join(c.approved_domains or []),
        ])
    pdf.table(headers, rows, col_widths=[34, 22, 14, 14, 18, 12, 30])

    pdf.output(path)
    return path


from django.db import models  # noqa: E402

