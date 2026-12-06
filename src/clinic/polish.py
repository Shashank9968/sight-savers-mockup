"""UX fixes from the design review (EN + AR), applied to every page before links are made relative.

- Hero buttons: every photo hero has the same pair, Book (burgundy, the main action) then WhatsApp. "Visit a store"
  is dropped from heroes (stores are one tap away in the menu), and pages without a Book button get one.
- Contact lenses hero text shortened, so the buttons sit higher on a phone.
- Every page gets a meta description (what Google shows under the link).
- Reviews carousel: <ol>/<li> with region/group roles is not allowed by ARIA, so it becomes <div>s.
- Menu: the "Prescription lenses are added in store after a fitting" note is dropped (desktop menu and phone drawer).
- Eye tests page: the ET—01 / ET—02 / ET—03 codes above each test are dropped.
- Low vision: the related-row cards and menu card use the Ocutech device photo; the home “Glasses not enough?”
  section uses an eye examination photo (every option there starts with an exam).
- Contact lenses: the "(fitted) in store" labels are dropped (menu card, Contact lenses and Coloured hero labels);
  the home lens card says "Including toric and multifocal" instead.
"""
import html as htmllib
import re

ICO_CAL = '<svg class="ico" aria-hidden="true" focusable="false"><use href="#i-cal"/></svg>'

# pages whose hero has no Book button: (href, EN label, AR label)
BOOK = {
    'contact-lenses': ('book.html?s=cl', 'Book a lens exam', 'احجز فحص العدسات'),
    'coloured': ('book.html?s=cl', 'Book a lens exam', 'احجز فحص العدسات'),
    'eyewear': ('book.html', 'Book a visit', 'احجز زيارة'),
}

SUBS = {
    ('contact-lenses', False): (
        'Everyday lenses (daily or monthly), lenses for astigmatism (toric) or for near and far (multifocal), and '
        'coloured lenses, plus specialist lenses when glasses aren’t enough. Visit a store or ask us on WhatsApp.',
        'Daily, monthly, toric, multifocal and coloured lenses, plus specialist lenses. Start with a contact lens '
        'assessment by our optometrists.'),
    ('contact-lenses', True): (
        'عدسات يومية وشهرية وتوريك ومتعددة البؤر وملونة، إضافة إلى عدسات تخصصية عندما لا تكفي النظارات. زُر فرعاً أو اسألنا عبر واتساب.',
        'عدسات يومية وشهرية وتوريك ومتعددة البؤر وملونة، إضافة إلى العدسات التخصصية. ابدأ بتقييم للعدسات اللاصقة لدى أخصائيي البصريات لدينا.'),
}

HOME_DESC = {
    False: 'Sight Savers Optics, Dubai opticians since 2000: eye tests by licensed optometrists, contact lenses, '
           'frames and sunglasses, and specialty care for keratoconus, low vision and myopia.',
    True: 'سايت سيفرز للبصريات، أخصائيو بصريات في دبي منذ عام 2000: فحوصات نظر يجريها أخصائيو بصريات مرخّصون، وعدسات لاصقة، '
          'وإطارات ونظارات شمسية، ورعاية تخصصية للقرنية المخروطية وضعف البصر وقصر النظر.',
}

HERO = re.compile(r'<section class="shx-hero.*?</section>', re.S)
ROW = re.compile(r'<div class="shx-cta-row">(.*?)</div>', re.S)
BTN = re.compile(r'<a class="btn [^"]*".*?</a>', re.S)
WA_LABEL = re.compile(r'(</svg>)\s*[^<]*(</a>)$')


def hero_ctas(html, key, ar):
    hero = HERO.search(html)
    if not hero:
        return html
    row = ROW.search(hero.group(0))
    if not row:
        return html
    btns = BTN.findall(row.group(1))
    book = [b for b in btns if 'btn-book' in b]
    wa = [WA_LABEL.sub(r'\1 ' + ('واتساب' if ar else 'WhatsApp') + r'\2', b) for b in btns if 'btn-wa' in b]
    if not book:
        if key not in BOOK:
            raise ValueError(f'polish: {key} hero has no Book button and no default')
        href, en, ar_label = BOOK[key]
        book = [f'<a class="btn btn-book" href="{"/ar/" if ar else "/"}{href}">{ICO_CAL} {ar_label if ar else en}</a>']
    new_row = '<div class="shx-cta-row">' + book[0] + (wa[0] if wa else '') + '</div>'
    new_hero = hero.group(0).replace(row.group(0), new_row, 1)
    return html.replace(hero.group(0), new_hero, 1)


def hero_sub(html, key, ar):
    pair = SUBS.get((key, ar))
    if not pair:
        return html
    if pair[0] not in html:
        raise ValueError(f'polish: {key} hero text not found')
    return html.replace(pair[0], pair[1], 1)


def _text(fragment):
    t = re.sub(r'<[^>]+>', ' ', fragment)
    t = re.sub(r'\s+', ' ', htmllib.unescape(t)).strip()
    if len(t) > 160:
        t = t[:157].rsplit(' ', 1)[0].rstrip(',.;:·') + '…'
    return t


def meta_description(html, key, ar):
    if '<meta name="description"' in html:
        return html
    if key == 'index':
        text = HOME_DESC[ar]
    else:
        main = html[html.find('<main'):]
        m = (re.search(r'<p class="shx-sub">(.*?)</p>', main, re.S) or re.search(r'<p class="lead"[^>]*>(.*?)</p>', main, re.S)
             or re.search(r'<p[^>]*>(.*?)</p>', main, re.S))
        if not m:
            return html
        text = _text(m.group(1))
    tag = '<meta name="description" content="' + htmllib.escape(text, quote=True) + '">'
    return html.replace('</title>', '</title>\n' + tag, 1)


TRACK = re.compile(r'<ol class="rv-track"(.*?)</ol>', re.S)


def reviews(html):
    def fix(m):
        inner = m.group(1)
        if re.search(r'<(?:ol|ul)\b', inner):
            raise ValueError('polish: nested list inside the reviews track')
        inner = inner.replace('<li class="rv-s"', '<div class="rv-s"').replace('</li>', '</div>')
        return '<div class="rv-track"' + inner + '</div>'
    return TRACK.sub(fix, html)


MENU_NOTE = re.compile(r'<p class="(?:mega-note mono|mono acc-note)">[^<]*</p>\n?')
TEST_CODE = re.compile(r'<span class="mono">ET—0\d</span>')


def menu_note(html):
    return MENU_NOTE.sub('', html)


def test_codes(html, key):
    if key != 'eye-tests':
        return html
    out, n = TEST_CODE.subn('', html)
    if not n:
        raise ValueError('polish: eye-tests codes (ET—01 ...) not found')
    return out


# contact lens labels that say "(fitted) in store": menu card, Contact lenses and Coloured heroes, home lens card
LENS_LABELS = [
    (re.compile(r'(<span class="mono">(?:Contact lenses|العدسات اللاصقة)) · (?:in store|في الفرع)(</span>)'), r'\1\2'),
    (re.compile(r'(<span class="shx-eyebrow[^"]*">(?:Contact lenses|Coloured lenses|العدسات اللاصقة|العدسات الملونة))'
                r' · (?:fitted in store|in store|[^<]*في الفرع)(</span>)'), r'\1\2'),
    (re.compile(r'(<b>Daily &amp; monthly lenses</b>)Fitted in store'), r'\1Including toric and multifocal'),
    (re.compile(r'(<b>عدسات يومية وشهرية</b>)[^<]*في الفرع'), r'\1بما فيها التوريك ومتعددة البؤر'),
]
LENS_LEFT = re.compile(r'(?:Contact lenses|Coloured lenses|lenses</b>) · (?:fitted )?in store|lenses</b>Fitted in store'
                       r'|(?:العدسات اللاصقة|العدسات الملونة) · [^<]*في الفرع|وشهرية</b>[^<]*في الفرع', re.I)


def lens_labels(html):
    for pattern, repl in LENS_LABELS:
        html = pattern.sub(repl, html)
    m = LENS_LEFT.search(html)
    if m:
        raise ValueError(f'polish: contact lens "in store" label left: {m.group(0)!r}')
    return html


# "Low-vision aids" card in the related row: the Ocutech device photo (as on the low vision hero), not a stock portrait
LV_CARD = re.compile(r'(<a class="sp-rel" href="[^"]*low-vision\.html"><img [^>]*src=")[^"]*senior-760\.jpg(")')


LVA_HOME = re.compile(r'(<div class="sv2-ph"><img [^>]*src="[^"]*/)own-lva-reading\.jpg')
LVA_ALT = [('alt="Woman reading with a low vision aid"', 'alt="A patient having an eye examination at a slit lamp"'),
           ('alt="امرأة تقرأ بمساعدة معين ضعف البصر"', 'alt="مريض يخضع لفحص العين بالمصباح الشقي"')]


def lv_card(html):
    html = LV_CARD.sub(lambda m: m.group(1) + '/theme/assets/img/ocutech-falcon-760.jpg' + m.group(2), html)
    # the photo of a woman reading with a low vision aid (home "Glasses not enough?" section, menu card, related cards)
    html = LVA_HOME.sub(lambda m: m.group(1) + 'stock/patient-slit-lamp-1600.jpg', html)   # every option starts with an eye exam
    html = html.replace('own-lva-reading.jpg', 'ocutech-falcon-760.jpg')
    for old, new in LVA_ALT:
        html = html.replace(old, new)
    return html


def apply(html, key, ar):
    html = hero_sub(hero_ctas(html, key, ar), key, ar)
    return lv_card(lens_labels(test_codes(menu_note(reviews(meta_description(html, key, ar))), key)))
