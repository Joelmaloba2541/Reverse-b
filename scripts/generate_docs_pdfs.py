"""Regenerate every printable PDF in docs/ (and frontend/public/docs/).

Usage (from repo root, backend venv python):

    backend\\venv\\Scripts\\python.exe scripts\\generate_docs_pdfs.py

Renders the Markdown sources in docs/ to simple, print-ready PDFs and builds
the blank single-shared-document paper sheet via the backend's live document
PDF builder (same generator the app uses at /api/documents/<slug>/pdf/).
No new dependencies beyond fpdf2 (already in backend/requirements.txt).
"""

import re
import shutil
import sys
from pathlib import Path

from fpdf import FPDF

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / 'docs'
PUBLIC_DOCS = ROOT / 'frontend' / 'public' / 'docs'

# Markdown source -> PDF file name
MARKDOWN_PDFS = {
    'SAFARICOM_PROPOSAL.md': 'Safaricom-Reverse-Browse-Proposal.pdf',
    'CUSTOMER_CARE_HANDOUT.md': 'Safaricom-Customer-Care-Handout.pdf',
    'REPRESENTATION_PACK.md': 'Representation-Pack.pdf',
    'DEPLOYMENT_GUIDE.md': 'Deployment-Guide.pdf',
    'WILLING_USER_SIGNUP_FORM.md': 'Willing-User-Participation-Signup-Form.pdf',
}

REPLACEMENTS = {
    '—': '-', '–': '-', '’': "'", '‘': "'", '“': '"', '”': '"',
    '•': '-', '·': '.', '…': '...', '→': '->', '✓': '[x]', '×': 'x',
    '≥': '>=', '≤': '<=', '“': '"', '”': '"',
}


def safe(text):
    text = str(text)
    for src, dst in REPLACEMENTS.items():
        text = text.replace(src, dst)
    # Break unbreakable long tokens (URLs, codes) so fpdf can wrap them.
    def chunk(m):
        token = m.group(0)
        return ' '.join(token[i:i + 48] for i in range(0, len(token), 48))
    text = re.sub(r'\S{49,}', chunk, text)
    return text.encode('latin-1', 'replace').decode('latin-1')


def clean_inline(text):
    text = re.sub(r'\[([^\]]+)\]\([^)]*\)', r'\1', text)  # links -> label
    text = text.replace('**', '').replace('__', '').replace('`', '')
    text = text.replace('*', '')
    return text.strip()


def render_markdown_pdf(md_path: Path, pdf_path: Path, title: str):
    pdf = FPDF(format='A4')
    pdf.set_auto_page_break(auto=True, margin=18)
    pdf.set_margins(18, 16, 18)
    pdf.add_page()
    pdf.set_font('Helvetica', 'B', 16)
    pdf.set_text_color(0, 107, 63)
    pdf.set_x(pdf.l_margin); pdf.multi_cell(0, 8, safe(title), align='C')
    pdf.set_font('Helvetica', 'I', 8)
    pdf.set_text_color(120, 120, 120)
    pdf.cell(0, 5, safe(md_path.read_text(encoding='utf-8').count('\n') and
                        'Reverse Browse - Safaricom proposal simulation (not a live Safaricom service)'),
             new_x='LMARGIN', new_y='NEXT', align='C')
    pdf.ln(3)
    pdf.set_draw_color(0, 155, 77)
    pdf.line(18, pdf.get_y(), 192, pdf.get_y())
    pdf.ln(4)

    lines = md_path.read_text(encoding='utf-8').splitlines()
    in_table_sep = False
    for raw in lines:
        line = raw.rstrip()
        stripped = line.strip()
        if not stripped:
            pdf.ln(2)
            continue
        if stripped.startswith('>'):
            pdf.set_font('Helvetica', 'I', 9)
            pdf.set_text_color(70, 90, 70)
            pdf.set_x(pdf.l_margin); pdf.multi_cell(0, 5, safe(clean_inline(stripped.lstrip('> '))))
            pdf.ln(1)
            continue
        if stripped.startswith('#'):
            level = len(stripped) - len(stripped.lstrip('#'))
            text = clean_inline(stripped.lstrip('# '))
            if level == 1:
                continue  # title already rendered
            pdf.ln(2)
            pdf.set_font('Helvetica', 'B', 13 if level == 2 else 11)
            pdf.set_text_color(0, 107, 63)
            pdf.set_x(pdf.l_margin); pdf.multi_cell(0, 6, safe(text))
            pdf.set_font('Helvetica', '', 9.5)
            pdf.set_text_color(30, 30, 30)
            continue
        if stripped.startswith('---'):
            pdf.ln(1)
            pdf.set_draw_color(180, 180, 180)
            pdf.line(18, pdf.get_y(), 192, pdf.get_y())
            pdf.ln(3)
            continue
        if stripped.startswith('|'):
            cells = [clean_inline(c) for c in stripped.strip('|').split('|')]
            if all(set(c) <= {'-', ':', ' '} for c in cells):
                in_table_sep = True
                continue
            pdf.set_font('Helvetica', 'B' if not in_table_sep else '', 8.5)
            pdf.set_x(pdf.l_margin); pdf.multi_cell(0, 4.8, safe(' | '.join(cells)))
            continue
        in_table_sep = False
        if stripped.startswith(('- ', '* ')):
            pdf.set_font('Helvetica', '', 9.5)
            pdf.set_text_color(30, 30, 30)
            pdf.set_x(pdf.l_margin); pdf.multi_cell(0, 5, safe('- ' + clean_inline(stripped[2:])))
            continue
        if re.match(r'\d+\.\s', stripped):
            pdf.set_font('Helvetica', '', 9.5)
            pdf.set_text_color(30, 30, 30)
            pdf.set_x(pdf.l_margin); pdf.multi_cell(0, 5, safe(clean_inline(stripped)))
            continue
        pdf.set_font('Helvetica', '', 9.5)
        pdf.set_text_color(30, 30, 30)
        pdf.set_x(pdf.l_margin); pdf.multi_cell(0, 5, safe(clean_inline(stripped)))

    pdf.set_y(-16)
    pdf.set_font('Helvetica', 'I', 7.5)
    pdf.set_text_color(130, 130, 130)
    pdf.cell(0, 8, safe('Reverse Browse simulation - not a live Safaricom service | No browsing history is collected'),
             align='C')
    pdf_path.parent.mkdir(parents=True, exist_ok=True)
    pdf.output(str(pdf_path))
    return pdf_path


def build_single_document_sheet(pdf_path: Path):
    """Blank paper version of the ONE shared document (backend generator)."""
    sys.path.insert(0, str(ROOT / 'backend'))
    import os
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
    import django
    django.setup()
    from django.core.management import call_command
    call_command('migrate', '--noinput', verbosity=0)
    from sponsorship.documents_views import build_document_pdf, ensure_default_document
    document = ensure_default_document()
    pdf_path.parent.mkdir(parents=True, exist_ok=True)
    pdf_path.write_bytes(build_document_pdf(document))
    return pdf_path


def main():
    outputs = []
    titles = {
        'Safaricom-Reverse-Browse-Proposal.pdf': 'Reverse Browse - Safaricom Proposal',
        'Safaricom-Customer-Care-Handout.pdf': 'Reverse Browse - Customer Care Handout',
        'Representation-Pack.pdf': 'Safaricom Representation Pack - Shop Visit Kit',
        'Deployment-Guide.pdf': 'Reverse Browse - Deployment Guide',
        'Willing-User-Participation-Signup-Form.pdf': 'Reverse Browse - Willing User Sign-up (fallback)',
    }
    for md_name, pdf_name in MARKDOWN_PDFS.items():
        out = render_markdown_pdf(DOCS / md_name, DOCS / pdf_name, titles[pdf_name])
        outputs.append(out)
        print(f'generated {out}')
    out = build_single_document_sheet(DOCS / 'Single-Shared-Representation-Document.pdf')
    outputs.append(out)
    print(f'generated {out}')

    PUBLIC_DOCS.mkdir(parents=True, exist_ok=True)
    for path in outputs:
        shutil.copy2(path, PUBLIC_DOCS / path.name)
        print(f'copied -> {PUBLIC_DOCS / path.name}')


if __name__ == '__main__':
    main()
