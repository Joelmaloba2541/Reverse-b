"""Zero-JavaScript access page and USSD/text bootstrap.

These flows are designed to work when a person has little or no data, an old
phone, or a slow connection.  The page has no images, fonts or scripts, and the
USSD endpoint returns a few hundred bytes of plain text.
"""

import secrets

from django.conf import settings
from django.http import HttpResponse
from django.shortcuts import render
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods

from . import services
from .models import Campaign, Sponsor, SponsoredSession, hash_token

EN = {
    'title': 'Sponsored browsing',
    'tagline': 'Someone else can pay for this browsing session.',
    'who_pays': 'Who is paying',
    'access': 'Your sponsored access',
    'offers': 'Available offers',
    'no_offers': 'There are no offers available right now.',
    'accept': 'Accept and start',
    'decline': 'Not interested',
    'covered': 'What is covered',
    'remaining': 'Remaining data',
    'used': 'Used',
    'expires': 'Expires',
    'stop': 'Stop this session',
    'no_access': 'You have no sponsored access yet.',
    'gift_code': 'Gift code',
    'redeem': 'Claim gift data',
    'ask_sponsor': 'Ask a sponsor to pay',
    'sponsor_code': 'Sponsor code',
    'purpose': 'What do you need it for?',
    'send_request': 'Send request',
    'language': 'Language',
    'privacy': 'Privacy',
    'help': 'Help and support',
    'footer': 'No images, fonts or scripts. Works on slow connections and older phones.',
    'token_note': 'This page uses an anonymous code stored only on your device.',
    'forget': 'Forget me on this device',
}
SW = {
    'title': 'Uvinjari uliofadhiliwa',
    'tagline': 'Mtu mwingine anaweza kulipia kikao hiki cha uvinjari.',
    'who_pays': 'Nani analipa',
    'access': 'Ufikiaji wako uliofadhiliwa',
    'offers': 'Ofa zinazopatikana',
    'no_offers': 'Hakuna ofa kwa sasa.',
    'accept': 'Kubali na uanze',
    'decline': 'Sipendezwi',
    'covered': 'Kinacholipiwa',
    'remaining': 'Data iliyobaki',
    'used': 'Imetumika',
    'expires': 'Inaisha',
    'stop': 'Simamisha kikao hiki',
    'no_access': 'Bado huna ufikiaji uliofadhiliwa.',
    'gift_code': 'Msimbo wa zawadi',
    'redeem': 'Tumia data ya zawadi',
    'ask_sponsor': 'Omba mfadhili alipe',
    'sponsor_code': 'Msimbo wa mfadhili',
    'purpose': 'Unahitaji kwa ajili gani?',
    'send_request': 'Tuma ombi',
    'language': 'Lugha',
    'privacy': 'Faragha',
    'help': 'Msaada',
    'footer': 'Hakuna picha, fonti au script. Inafanya kazi kwenye mtandao wa polepole na simu za zamani.',
    'token_note': 'Ukurasa huu unatumia msimbo wa siri uliohifadhiwa kwenye kifaa chako tu.',
    'forget': 'Nifute kwenye kifaa hiki',
}
FR = {
    'title': 'Navigation sponsorisée',
    'tagline': "Quelqu'un d'autre peut payer cette session de navigation.",
    'who_pays': 'Qui paie',
    'access': 'Votre accès sponsorisé',
    'offers': 'Offres disponibles',
    'no_offers': "Aucune offre n'est disponible pour le moment.",
    'accept': 'Accepter et commencer',
    'decline': 'Pas intéressé',
    'covered': 'Ce qui est couvert',
    'remaining': 'Données restantes',
    'used': 'Utilisées',
    'expires': 'Expire',
    'stop': 'Arrêter cette session',
    'no_access': "Vous n'avez pas encore d'accès sponsorisé.",
    'gift_code': 'Code cadeau',
    'redeem': 'Utiliser les données cadeau',
    'ask_sponsor': 'Demander à un sponsor de payer',
    'sponsor_code': 'Code du sponsor',
    'purpose': 'Pour quel usage ?',
    'send_request': 'Envoyer la demande',
    'language': 'Langue',
    'privacy': 'Confidentialité',
    'help': 'Aide',
    'footer': 'Sans images, polices ni scripts. Fonctionne sur les connexions lentes et les téléphones anciens.',
    'token_note': 'Cette page utilise un code anonyme stocké uniquement sur votre appareil.',
    'forget': 'M\'oublier sur cet appareil',
}
AR = {
    'title': 'التصفح المدعوم',
    'tagline': 'يمكن لشخص آخر أن يدفع مقابل جلسة التصفح هذه.',
    'who_pays': 'من يدفع',
    'access': 'وصولك المدعوم',
    'offers': 'العروض المتاحة',
    'no_offers': 'لا توجد عروض متاحة الآن.',
    'accept': 'قبول والبدء',
    'decline': 'غير مهتم',
    'covered': 'ما يغطيه العرض',
    'remaining': 'البيانات المتبقية',
    'used': 'المستخدم',
    'expires': 'ينتهي',
    'stop': 'إيقاف هذه الجلسة',
    'no_access': 'ليس لديك وصول مدعوم بعد.',
    'gift_code': 'رمز الهدية',
    'redeem': 'استخدام بيانات الهدية',
    'ask_sponsor': 'اطلب من الراعي الدفع',
    'sponsor_code': 'رمز الراعي',
    'purpose': 'ما الغرض؟',
    'send_request': 'إرسال الطلب',
    'language': 'اللغة',
    'privacy': 'الخصوصية',
    'help': 'المساعدة',
    'footer': 'بدون صور أو خطوط أو نصوص برمجية. يعمل على الاتصالات البطيئة والهواتف القديمة.',
    'token_note': 'تستخدم هذه الصفحة رمزًا مجهولًا مخزنًا على جهازك فقط.',
    'forget': 'انسني على هذا الجهاز',
}
KI = {
    'title': 'Kũhũra na mũhũri',
    'tagline': 'Mũndũ ũngĩ no arĩhe kũhũra gũku.',
    'who_pays': 'Nũũ arĩha',
    'access': 'Ũhũri waku',
    'offers': 'Irio cia kũhota',
    'accept': 'Ĩkĩra na ũambĩrĩrie',
    'decline': 'Ndiĩ enda',
    'remaining': 'Data ĩrĩa ĩrĩho',
    'expires': 'Ĩgĩthira',
    'stop': 'Ũkĩrĩria gũku',
    'language': 'Rũthiomi',
    'privacy': 'Ũmenyeku',
    'help': 'Ũteithio',
}
LUO = {
    'title': 'Yor mar ng’eny',
    'tagline': 'Ng’ato manyalo chulo ne in e kinde mar yor.',
    'who_pays': 'Ng’ano ma chulo',
    'access': 'Yor mari e lwedo',
    'offers': 'Offer mosekore',
    'accept': 'Yie kendo chak',
    'decline': 'Ok adwar',
    'remaining': 'Data modong’',
    'expires': 'Rumo',
    'stop': 'Geng’ kindni',
    'language': 'Dhok',
    'privacy': 'Maling’ ling’',
    'help': 'Kony',
}
LANGUAGES = {'en': EN, 'sw': SW, 'ki': KI, 'luo': LUO, 'fr': FR, 'ar': AR}
LANGUAGE_NAMES = [('en', 'English'), ('sw', 'Kiswahili'), ('ki', 'Gikuyu'),
                  ('luo', 'Dholuo'), ('fr', 'Français'), ('ar', 'العربية')]


def _lang(request):
    code = request.GET.get('lang') or request.POST.get('lang') or request.COOKIES.get('rb_lang') or 'en'
    return code if code in LANGUAGES else 'en'


def _strings(code):
    return {**EN, **LANGUAGES.get(code, EN)}


def _token(request):
    return (request.POST.get('token') or request.COOKIES.get('rb_token') or '').strip()


def _lite_response(request, lang, token, message='', message_kind='info'):
    user_hash = hash_token(token)
    sessions = list(SponsoredSession.objects.filter(user_hash=user_hash).select_related(
        'campaign__sponsor')[:10])
    for session in sessions:
        session.refresh_status()
    context = {
        'strings': _strings(lang),
        'lang': lang,
        'languages': LANGUAGE_NAMES,
        'rtl': lang == 'ar',
        'token': token,
        'offers': services.visible_offers(user_hash),
        'sessions': sessions,
        'message': message,
        'message_kind': message_kind,
        'remaining': sum(session.remaining_mb for session in sessions
                         if session.status == 'active'),
        'privacy_note': 'Sponsors see totals only. Your browsing history is never shared.',
        'purposes': [
            ('education', 'Education / Elimu'),
            ('work', 'Work / Kazi'),
            ('health', 'Health / Afya'),
            ('family', 'Family / Familia'),
            ('other', 'Other / Nyingine'),
        ],
    }
    response = render(request, 'sponsorship/lite.html', context)
    response.set_cookie('rb_token', token, max_age=60 * 60 * 24 * 30, httponly=True, samesite='Lax')
    response.set_cookie('rb_lang', lang, max_age=60 * 60 * 24 * 365, samesite='Lax')
    return response


@require_http_methods(['GET', 'POST'])
def lite_home(request):
    """Tiny server-rendered page for claiming, checking and stopping access."""
    lang = _lang(request)
    token = _token(request)
    if not token:
        token = secrets.token_urlsafe(16)
    user_hash = hash_token(token)
    message = ''
    kind = 'info'

    if request.method == 'POST':
        action = request.POST.get('action')
        try:
            if action == 'accept':
                campaign = Campaign.objects.filter(pk=request.POST.get('campaign_id')).first()
                if campaign:
                    _session, message, _created = services.accept_offer(user_hash, campaign, source='lite')
                    kind = 'success' if _session else 'error'
                else:
                    message = 'That offer is no longer available.'
                    kind = 'error'
            elif action == 'decline':
                campaign = Campaign.objects.filter(pk=request.POST.get('campaign_id')).first()
                if campaign:
                    services.decline_offer(user_hash, campaign)
                    message = 'Offer declined. It will not be shown again.'
                    kind = 'success'
            elif action == 'stop':
                session = SponsoredSession.objects.filter(
                    pk=request.POST.get('session_id'), user_hash=user_hash).first()
                if session:
                    services.stop_session(user_hash, session)
                    message = 'Session stopped. No more data will be charged to the sponsor.'
                    kind = 'success'
                else:
                    message = 'Session not found.'
                    kind = 'error'
            elif action == 'redeem':
                _session, message = services.redeem_voucher(user_hash, request.POST.get('code', ''))
                kind = 'success' if _session else 'error'
            elif action == 'request':
                sponsor = Sponsor.objects.filter(code=request.POST.get('sponsor_code', '').strip()).first()
                if sponsor:
                    services.create_sponsor_request(
                        user_hash, sponsor, purpose=request.POST.get('purpose', 'other'))
                    message = f'Request sent to {sponsor.name}. You will be told when they decide.'
                    kind = 'success'
                else:
                    message = 'That sponsor code was not found.'
                    kind = 'error'
            elif action == 'forget':
                token = secrets.token_urlsafe(16)
                message = 'This device was forgotten. A new anonymous code was created.'
                kind = 'success'
        except Exception:  # keep the tiny page resilient; details go to server logs
            message = 'Something went wrong. Please try again or use the help page.'
            kind = 'error'

    return _lite_response(request, lang, token, message, kind)


@csrf_exempt
@require_http_methods(['GET', 'POST'])
def ussd(request):
    """Stateless USSD/text menu that needs no data connection.

    A gateway passes `msisdn` and the accumulated `text`, and receives a `CON`
    (continue) or `END` (finish) response.  The phone number is never stored;
    only a keyed hash is used for the duration of the session.
    """
    source = request.POST if request.method == 'POST' else request.GET
    text = (source.get('text') or '').strip()
    msisdn = (source.get('msisdn') or source.get('phone') or 'demo').strip()
    token = f'ussd:{settings.SECRET_KEY}:{msisdn}'
    user_hash = hash_token(token)
    parts = [part for part in text.split('*') if part != '']

    def reply(body, end=False):
        return HttpResponse(('END ' if end else 'CON ') + body,
                            content_type='text/plain; charset=utf-8')

    if not parts:
        return reply(
            'Sponsored browsing\n'
            '1. Claim an offer\n'
            '2. Check my data\n'
            '3. Ask a sponsor to pay\n'
            '4. Claim a gift code\n'
            '5. Stop my session\n'
            '6. Privacy and help'
        )

    if parts[0] == '1':
        if len(parts) == 1:
            offers = list(services.visible_offers(user_hash)[:5])
            if not offers:
                return reply('No offers are available right now.', end=True)
            lines = [f'{i + 1}. {o.name} ({o.per_user_cap_mb} MB)'
                     for i, o in enumerate(offers)]
            return reply('Choose an offer:\n' + '\n'.join(lines) + '\nReply 1*<number>')
        try:
            offers = list(services.visible_offers(user_hash)[:5])
            campaign = offers[int(parts[1]) - 1]
        except (ValueError, IndexError):
            return reply('That offer number is not valid.', end=True)
        session, message, _created = services.accept_offer(user_hash, campaign, source='ussd')
        if session is None:
            return reply(message, end=True)
        return reply(f'{message} {session.remaining_mb} MB ready. {session.campaign.sponsor.name} is paying.', end=True)

    if parts[0] == '2':
        sessions = SponsoredSession.objects.filter(user_hash=user_hash).select_related('campaign__sponsor')
        active = [s for s in sessions if s.status == 'active' and not s.is_expired]
        if not active:
            return reply('You have no active sponsored access.', end=True)
        lines = [f'{s.campaign.sponsor.name}: {s.remaining_mb} MB left, ends {s.ends_at:%d %b %H:%M}'
                 for s in active]
        return reply('\n'.join(lines), end=True)

    if parts[0] == '3':
        if len(parts) == 1:
            return reply('Enter the sponsor code, for example 3*SPONSOR.')
        sponsor = Sponsor.objects.filter(code=parts[1].strip().upper()).first()
        if not sponsor:
            return reply('Sponsor code not found.', end=True)
        services.create_sponsor_request(user_hash, sponsor, purpose='other')
        return reply(f'Request sent to {sponsor.name}. You will get a message when they decide.', end=True)

    if parts[0] == '4':
        if len(parts) == 1:
            return reply('Enter the gift code, for example 4*RB-ABC123.')
        session, message = services.redeem_voucher(user_hash, parts[1])
        if session is None:
            return reply(message, end=True)
        return reply(f'{message} {session.remaining_mb} MB ready.', end=True)

    if parts[0] == '5':
        sessions = list(SponsoredSession.objects.filter(user_hash=user_hash, status='active')[:5])
        if not sessions:
            return reply('You have no active session to stop.', end=True)
        if len(parts) == 1:
            lines = [f'{i + 1}. {s.campaign.name} ({s.remaining_mb} MB)' for i, s in enumerate(sessions)]
            return reply('Which session?\n' + '\n'.join(lines) + '\nReply 5*<number>')
        try:
            session = sessions[int(parts[1]) - 1]
        except (ValueError, IndexError):
            return reply('That session number is not valid.', end=True)
        services.stop_session(user_hash, session)
        return reply('Session stopped. No more sponsored data will be used.', end=True)

    if parts[0] == '6':
        return reply(
            'Sponsors see only total data and campaign results, never your browsing history. '
            'You can decline any offer, stop a session, and choose which apps or sites use sponsored data. '
            'For help, open the support page or contact your ISP.', end=True)

    return reply('Invalid choice. Dial again and choose 1-6.', end=True)
