"""Single shared document that many people can sign (digital + paper).

One ``SignatureDocument`` row represents the Safaricom Customer Care
representation / participation petition. Every signer appends a
``DocumentSignature`` to that same document. The printable HTML and PDF always
show the full document text plus all signatures collected, and include blank
signature rows for people who prefer to sign the printed sheet.

Privacy: phone numbers are never stored raw (SHA-256 hash only); no browsing
history, ID numbers, M-PESA PINs or account credentials are requested.
"""

import base64
import binascii
import re

from django.conf import settings
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, render
from fpdf import FPDF
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response

from .models import DocumentSignature, SignatureDocument, hash_token
from .serializers import (
    DocumentSignatureSerializer,
    SignatureDocumentSerializer,
    SignDocumentSerializer,
)

DOCUMENT_SLUG = 'safaricom-reverse-browse-representation'

DEFAULT_DOCUMENT = {
    'slug': DOCUMENT_SLUG,
    'reference_code': 'RB-SAF-REP-2026-01',
    'title': 'Safaricom Reverse Browse — Customer Representation & Pilot Support Document',
    'subtitle': 'One shared document for customers, parents, sponsors and community representatives',
    'body': (
        'To: Safaricom Customer Care / Product Innovation Team\n\n'
        'Subject: Request to consider and pilot "Reverse Browse" (reverse-charged mobile data)\n\n'
        'We, the undersigned, are Safaricom customers, parents, guardians, sponsors and community '
        'representatives who occasionally run out of mobile data before completing essential online '
        'activities such as school work, health information, government services, job applications '
        'and family communication.\n\n'
        'We respectfully ask Safaricom to consider a service similar to Reverse Call, but for data: '
        '"Reverse Browse". A customer with zero data would be able to request or accept a small, '
        'scoped data session paid for by another person, a sponsor, an institution or an approved '
        'community programme. Before browsing starts, the customer would clearly see who is paying, '
        'which sites or apps are covered, how much data remains and when it expires, and would be '
        'able to decline or stop the session at any time.\n\n'
        'We support a privacy-first design: no browsing history, URLs, search terms, precise '
        'location or personal identifiers should be shared with sponsors or the ISP; sponsors and '
        'the network should receive aggregate totals only. We support a low-data / USSD access path '
        'so feature-phone users and people on slow connections are not excluded.\n\n'
        'By signing this single shared document, we express our interest in a Safaricom-approved '
        'pilot and ask that our representation be recorded and forwarded for consideration. '
        'This document is a customer expression of interest, not a live Safaricom service or a '
        'binding billing agreement.\n\n'
        'Privacy of this signature sheet: only your displayed name, county, role, date and optional '
        'drawn signature appear on the shared document. A phone number, if given, is stored only as '
        'a one-way hash for duplicate prevention and is never shown publicly.'
    ),
    'call_to_action': (
        'Sign this one document digitally below, or print it and add your signature to the same '
        'sheet. Many people sign the same document; one signature per person.'
    ),
    'goal_signatures': 100,
}


def ensure_default_document():
    """Create or refresh the single shared representation document (idempotent)."""
    obj, _created = SignatureDocument.objects.update_or_create(
        slug=DEFAULT_DOCUMENT['slug'],
        defaults=DEFAULT_DOCUMENT,
    )
    return obj


def _normalize_phone(value):
    digits = re.sub(r'\D', '', str(value or ''))
    return digits[-12:] if digits else ''


def _safe_text(text):
    """Convert text to characters renderable by the built-in PDF font."""
    replacements = {
        '—': '-', '–': '-', '’': "'", '‘': "'",
        '“': '"', '”': '"', '•': '-', '·': '.', '…': '...',
        'é': 'e', 'è': 'e', 'ê': 'e', 'à': 'a', 'ç': 'c',
    }
    for src, dst in replacements.items():
        text = str(text).replace(src, dst)
    return text.encode('latin-1', 'replace').decode('latin-1')


def _valid_png_data_url(value):
    """Return True for a small base64-encoded PNG signature image."""
    prefix = 'data:image/png;base64,'
    if not value or not value.startswith(prefix):
        return False
    payload = value[len(prefix):]
    if len(payload) > 90_000:
        return False
    try:
        raw = base64.b64decode(payload, validate=True)
    except (binascii.Error, ValueError):
        return False
    return raw.startswith(b'\x89PNG\r\n\x1a\n') and len(raw) <= 65_000


def build_document_pdf(document):
    """Create a print-ready PDF of the single document with every signature."""
    pdf = FPDF(format='A4')
    pdf.set_auto_page_break(auto=True, margin=18)
    pdf.set_margins(18, 16, 18)
    pdf.add_page()

    pdf.set_font('Helvetica', 'B', 15)
    pdf.set_text_color(0, 107, 63)
    pdf.multi_cell(0, 7, _safe_text(document.title), align='C')
    pdf.set_font('Helvetica', '', 9)
    pdf.set_text_color(90, 90, 90)
    pdf.cell(0, 5, _safe_text(
        f"Ref: {document.reference_code}  |  One shared document  |  "
        f"{document.signatures.count()} signature(s)  |  Generated "
        + document.updated_at.strftime('%d %b %Y %H:%M UTC')
    ), new_x='LMARGIN', new_y='NEXT', align='C')
    if document.subtitle:
        pdf.set_text_color(40, 40, 40)
        pdf.multi_cell(0, 5, _safe_text(document.subtitle), align='C')
    pdf.ln(3)
    pdf.set_draw_color(0, 155, 77)
    pdf.line(18, pdf.get_y(), 192, pdf.get_y())
    pdf.ln(4)

    pdf.set_font('Helvetica', '', 9.5)
    pdf.set_text_color(30, 30, 30)
    for paragraph in document.body.split('\n'):
        if paragraph.strip():
            pdf.multi_cell(0, 5, _safe_text(paragraph))
        else:
            pdf.ln(2)
    pdf.ln(3)

    if document.call_to_action:
        pdf.set_font('Helvetica', 'B', 9.5)
        pdf.set_text_color(0, 107, 63)
        pdf.multi_cell(0, 5, _safe_text(document.call_to_action))
        pdf.ln(3)

    # Signature table
    signatures = list(document.signatures.all())
    pdf.set_font('Helvetica', 'B', 11)
    pdf.set_text_color(0, 107, 63)
    pdf.cell(0, 7, 'Signatures on this single document', new_x='LMARGIN', new_y='NEXT')
    pdf.ln(1)

    pdf.set_font('Helvetica', 'B', 8.5)
    pdf.set_text_color(255, 255, 255)
    pdf.set_fill_color(0, 107, 63)
    widths = [10, 54, 34, 46, 30]
    headers = ['#', 'Name', 'County', 'Role', 'Date']
    for width, header in zip(widths, headers):
        pdf.cell(width, 7, header, border=1, fill=True)
    pdf.ln()

    pdf.set_font('Helvetica', '', 8.5)
    pdf.set_text_color(30, 30, 30)
    if not signatures:
        pdf.cell(sum(widths), 7, 'No digital signatures yet. Use the blank rows below for paper signatures.',
                 border=1, align='C')
        pdf.ln()
    for index, sig in enumerate(signatures, start=1):
        row = [
            str(index),
            sig.display_name,
            sig.county or '-',
            sig.get_role_display(),
            sig.signed_at.strftime('%d %b %Y'),
        ]
        for width, value in zip(widths, row):
            pdf.cell(width, 7, _safe_text(value)[:38], border=1)
        pdf.ln()

    # Blank paper signature rows on the same document
    pdf.add_page()
    pdf.set_font('Helvetica', 'B', 12)
    pdf.set_text_color(0, 107, 63)
    pdf.cell(0, 8, 'Paper signature sheet - same single document', new_x='LMARGIN', new_y='NEXT')
    pdf.set_font('Helvetica', '', 8.5)
    pdf.set_text_color(80, 80, 80)
    pdf.multi_cell(0, 5, _safe_text(
        'Add your name, phone (optional), county, role, signature and date on one row. '
        'Do not write ID numbers, M-PESA PINs or passwords. Many people may sign this same sheet.'
    ))
    pdf.ln(2)
    pdf.set_font('Helvetica', 'B', 8.5)
    pdf.set_fill_color(230, 244, 236)
    pdf.set_text_color(0, 70, 40)
    for width, label in zip([9, 40, 32, 30, 45, 18],
                            ['#', 'Full name', 'Phone (optional)', 'County', 'Signature', 'Date']):
        pdf.cell(width, 7, label, border=1, fill=True)
    pdf.ln()
    pdf.set_font('Helvetica', '', 8.5)
    pdf.set_text_color(30, 30, 30)
    for number in range(1, 19):
        for width in [9, 40, 32, 30, 45, 18]:
            pdf.cell(width, 9, str(number) if width == 9 else '', border=1)
        pdf.ln()

    pdf.set_y(-16)
    pdf.set_font('Helvetica', 'I', 7.5)
    pdf.set_text_color(130, 130, 130)
    pdf.cell(0, 8, _safe_text(
        f'{document.reference_code} | Simulation / customer expression of interest - not a live Safaricom service'
    ), align='C')
    return bytes(pdf.output())


@api_view(['GET'])
def document_list(request):
    """List shared documents available for signing."""
    if not SignatureDocument.objects.exists():
        ensure_default_document()
    docs = SignatureDocument.objects.all()
    return Response(SignatureDocumentSerializer(docs, many=True).data)


@api_view(['GET'])
def document_detail(request, slug):
    """Return one shared document and all of its public signatures."""
    document = get_object_or_404(SignatureDocument, slug=slug)
    return Response({
        'document': SignatureDocumentSerializer(document).data,
        'signatures': DocumentSignatureSerializer(
            document.signatures.all()[:500], many=True,
        ).data,
    })


@api_view(['POST'])
def sign_document(request, slug):
    """Append one person's signature to the single shared document."""
    document = get_object_or_404(SignatureDocument, slug=slug)
    if not document.is_open:
        return Response(
            {'detail': 'This document is no longer accepting signatures.'},
            status=status.HTTP_403_FORBIDDEN,
        )
    serializer = SignDocumentSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    data = serializer.validated_data

    if not data['consent']:
        return Response(
            {'consent': 'You must consent to appear on the shared document.'},
            status=status.HTTP_400_BAD_REQUEST,
        )
    signature_image = data.get('signature_data', '').strip()
    if signature_image and not _valid_png_data_url(signature_image):
        return Response(
            {'signature_data': 'Signature image must be a small PNG data URL.'},
            status=status.HTTP_400_BAD_REQUEST,
        )

    phone_hash = ''
    normalized_phone = _normalize_phone(data.get('phone'))
    if normalized_phone:
        phone_hash = hash_token('phone:' + normalized_phone)
    name_key = re.sub(r'\s+', ' ', data['display_name'].strip().lower())
    signer_hash = phone_hash or hash_token(
        'name:' + name_key + '|' + (data.get('county') or '').strip().lower()
    )

    if DocumentSignature.objects.filter(document=document, signer_hash=signer_hash).exists():
        return Response(
            {'detail': 'This document has already been signed by you. Thank you!'},
            status=status.HTTP_409_CONFLICT,
        )

    signature = DocumentSignature.objects.create(
        document=document,
        display_name=data['display_name'].strip(),
        signer_hash=signer_hash,
        phone_hash=phone_hash,
        county=(data.get('county') or '').strip(),
        role=data.get('role', 'customer'),
        signature_data=signature_image,
        consent=True,
    )
    return Response({
        'message': 'Thank you. Your signature has been added to the single shared document.',
        'signature': DocumentSignatureSerializer(signature).data,
        'signature_count': document.signatures.count(),
    }, status=status.HTTP_201_CREATED)


@api_view(['GET'])
def document_pdf(request, slug):
    """Download the single document as a PDF with all current signatures."""
    document = get_object_or_404(SignatureDocument, slug=slug)
    pdf_bytes = build_document_pdf(document)
    response = HttpResponse(pdf_bytes, content_type='application/pdf')
    response['Content-Disposition'] = (
        f'attachment; filename="{document.slug}.pdf"'
    )
    return response


def document_print(request, slug):
    """Print-friendly HTML view of the single shared document + all signatures."""
    document = get_object_or_404(SignatureDocument, slug=slug)
    return render(request, 'documents/print.html', {
        'document': document,
        'signatures': list(document.signatures.all()[:500]),
        'signature_count': document.signatures.count(),
        'paper_rows': range(1, 19),
        'demo_mode': settings.DEMO_MODE,
    })
