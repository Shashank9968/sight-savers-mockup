"""Give every inner page the home page's hero: a full-width photo, dark on the text side, white text, one italic word.

The scleral page itself already has it (class shx-hero). Other pages use lhero (text over a dark photo), sv2-hero
(specialty), ph-head (stores, coloured) or none (book, search, page: those are forms and stay as they are).
"""
import re

T = '/theme/assets/'


def shx(img, eyebrow, h1, sub, ctas, extra='', pos=None):
    style = f' style="--shx-pos:{pos}"' if pos else ''
    return (f'<section class="shx-hero shx-std" aria-labelledby="h1"{style}><div class="shx-media">{img}</div>'
            '<div class="shx-scrim" aria-hidden="true"></div><div class="shx-wrap">'
            f'<span class="shx-eyebrow shx-e-eyebrow">{eyebrow}</span>{extra}<h1 id="h1" class="shx-h1">{h1}</h1>'
            f'<p class="shx-sub">{sub}</p><div class="shx-cta-row">{ctas}</div></div></section>')


# Better hero photos where the zip's photo crops badly at full width or repeats another page's hero.
IMG = {'eye-tests': ('img/clinic-exam-wide.jpg', 'An optometrist checking a child’s eyes with a phoropter.',
                     'أخصائية بصريات تفحص عيني طفلة بجهاز فحص النظر.'),
       'low-vision': ('img/ocutech-falcon.jpg', 'Ocutech VES Falcon telescope mounted on glasses, with its battery case.',
                      'منظار Ocutech VES Falcon مثبّت على نظارة، مع علبة البطارية.')}


def from_lhero(html, pos, swap=None, ar=False):
    m = re.search(r'<section class="lhero[^"]*"[^>]*>(<img[^>]*>)<div class="lwrap"><span class="mono">(.*?)</span>'
                  r'(<span class="cz-only[^"]*">.*?</span>)?<h1 id="h1">(.*?)</h1><p class="lead">(.*?)</p>'
                  r'<div class="ctas[^"]*">(.*?)</div></div></section>', html, re.S)
    if not m:
        raise ValueError('lhero not found')
    img, eb, only, h1, lead, ctas = m.groups()
    img = re.sub(r'\s(sizes|srcset)="[^"]*"', '', img)
    if swap:
        img = (f'<img decoding="async" src="{T}{swap[0]}" alt="{swap[2] if ar else swap[1]}" fetchpriority="high">')
    new = shx(img, eb, h1, lead, ctas, extra=only or '', pos=pos)
    return html[:m.start()] + new + html[m.end():]


def from_sv2(html):
    m = re.search(r'<section class="sv2-hero"[^>]*><div class="wrap sv2-g"><div><span class="sv2-eb">(.*?)</span>'
                  r'<h1 id="h1" class="h-disp">(.*?)</h1>\s*<p class="sv2-lead">(.*?)</p><div class="sv2-cta">(.*?)</div>\s*'
                  r'<div class="sv2-chips">(.*?)</div></div>\s*<div class="sv2-ph">(<img[^>]*>)</div></div></section>', html, re.S)
    if not m:
        raise ValueError('sv2-hero not found')
    eb, h1, lead, ctas, chips, img = m.groups()
    ctas = ctas.replace(' btn-lg', '')
    new = shx(img, eb, h1, lead, ctas) + f'<div class="wrap shx-chips">{chips}</div>'
    return html[:m.start()] + new + html[m.end():]


def stores(html, ar):
    m = re.search(r'<section class="ph-head"><div class="wrap"><div class="grid"><div><span class="mono">(.*?)</span>'
                  r'<h1 class="d2">(.*?)</h1></div><p class="lead">(.*?)</p></div></div></section>', html, re.S)
    if not m:
        raise ValueError('stores ph-head not found')
    eb, h1, lead = m.groups()
    img = (f'<img src="{T}about/storefront-interior-6x5.jpg" width="1200" height="1000" fetchpriority="high" decoding="async" '
           + ('alt="داخل متجر سايت سيفرز للبصريات">' if ar else 'alt="Inside a Sight Savers Optics store">'))
    book = 'احجز زيارة' if ar else 'Book a visit'
    ctas = (f'<a class="btn btn-book" href="{"/ar" if ar else ""}/book.html"><svg class="ico" aria-hidden="true" focusable="false">'
            f'<use href="#i-cal"/></svg> {book}</a>')
    html = html[:m.start()] + shx(img, eb, h1, lead, ctas) + html[m.end():]
    html = fix_store_photos(html, ar)
    return html


def fix_store_photos(html, ar):
    """store.jpg and store1.jpg are stock photos, not our stores: use the real BurJuman storefront, and a
    'photo coming soon' panel for Al Karama, which has no real photo yet."""
    soon = 'صورة المتجر قريبًا' if ar else 'Store photo coming soon'
    html = re.sub(r'<img[^>]*src="/theme/assets/img/store\.jpg"[^>]*>',
                  '<span class="store-np"><svg class="ico" aria-hidden="true" focusable="false"><use href="#i-pin"/></svg>'
                  f'{soon}</span>', html)
    alt = 'واجهة متجر سايت سيفرز للبصريات في برجمان' if ar else 'The Sight Savers Optics storefront at BurJuman.'
    html = re.sub(r'<img[^>]*src="/theme/assets/img/store1\.jpg"[^>]*>',
                  f'<img decoding="async" src="{T}about/storefront-800.jpg" width="800" height="533" alt="{alt}" loading="lazy">', html)
    # the stores page used a mock button for directions; link to Google Maps instead
    names = {'karama': 'Al+Karama', 'burjuman': 'BurJuman', 'dip': 'Dubai+Investment+Park'}

    def maps(m):
        block = m.group(0)
        key = m.group(1)
        return re.sub(r'<button class="lnk" type="button" data-mock="[^"]*"( aria-label="[^"]*")>(.*?)</button>',
                      lambda b: f'<a class="lnk" href="https://www.google.com/maps/search/?api=1&amp;query=Sight+Savers+Optics+'
                                f'{names[key]}+Dubai" target="_blank" rel="noopener"{b.group(1)}>{b.group(2)}</a>', block)
    return re.sub(r'<div class="s" id="(karama|burjuman|dip)">.*?</div></div>', maps, html, flags=re.S)


def coloured(html):
    m = re.search(r'<section class="ph-head cl-head">\s*<div class="wrap cl-hero[^"]*">\s*<div class="cl-hero-text">\s*'
                  r'<span class="mono">(.*?)</span>\s*<h1 class="d2">(.*?)</h1>\s*<p class="lead">(.*?)</p>\s*</div>\s*'
                  r'<figure class="cl-photo"><picture>(<img[^>]*>)</picture></figure>\s*</div>\s*</section>', html, re.S)
    if not m:
        raise ValueError('coloured hero not found')
    eb, h1, lead, img = m.groups()
    img = re.sub(r'\s(sizes|srcset)="[^"]*"', '', img).replace('cl-colour-800', 'cl-colour-1200')
    wa = re.search(r'<a class="btn btn-wa".*?</a>', html, re.S).group(0)
    html = html[:m.start()] + shx(img, eb, h1, lead, wa, pos='50% 22%') + html[m.end():]
    return html


# Where the subject sits in each hero photo, so the text column does not cover it.
POS = {'eye-tests': '55% 45%', 'eyewear': '60% 50%', 'about': '62% 40%', 'contact-lenses': '50% 40%',
       'keratoconus': '55% 50%', 'low-vision': '50% 55%', 'revitalvision': '60% 50%', 'myopia-control': '50% 30%',
       'ortho-k': '50% 30%', 'vision-therapy': '50% 50%'}


def _convert(html, key, depth):
    ar = depth > 0
    if 'class="shx-hero"' in html:
        return html                                   # scleral lenses: already the reference hero
    if '<section class="lhero' in html:
        return from_lhero(html, POS.get(key), IMG.get(key), ar)
    if '<section class="sv2-hero"' in html:
        return from_sv2(html)
    if key == 'stores':
        return stores(html, ar)
    if key == 'coloured':
        return coloured(html)
    return html                                       # book, search, page: forms and notices, no photo hero


# The word or phrase set in italics in each page title, like "Every eye deserves a *specialist*." on the home page.
ACCENT = {
    'about': ('since 2000', 'منذ عام 2000'),
    'coloured': ('your eye', 'على عينك'),
    'contact-lenses': ('fitted properly', 'بشكل صحيح'),
    'eye-tests': ('optometrist', 'أخصائي'),
    'eyewear': ('tried in person', 'شخصياً'),
    'keratoconus': ('keratoconus', 'للقرنية المخروطية'),
    'low-vision': ('aids', 'معينات'),
    'myopia-control': ('children', 'لدى الأطفال'),
    'ortho-k': ('overnight', 'الليلية'),
    'scleral-lenses': ('blurry', 'ضبابياً'),
    'stores': ('One standard.', 'معيار واحد.'),
    'vision-therapy': ('therapy', 'العلاج'),
}
H1 = re.compile(r'(<h1 id="h1" class="shx-h1">)(.*?)(</h1>)', re.S)


def accent(html, key, ar):
    if key not in ACCENT:
        return html
    word = ACCENT[key][1 if ar else 0]
    m = H1.search(html)
    if not m or word not in m.group(2):
        raise ValueError(f'{key}: accent "{word}" not in the page title')
    title = m.group(2).replace(word, f'<em>{word}</em>', 1)
    return html[:m.start(2)] + title + html[m.end(2):]


def convert(html, key, depth):
    html = _convert(html, key, depth)
    if 'class="shx-hero' not in html:
        return html
    html = html.replace('<section class="shx-hero shx-std"', '<section class="shx-hero shx-std shx-photo"', 1)
    html = html.replace('<section class="shx-hero"', '<section class="shx-hero shx-photo"', 1)   # scleral lenses
    return accent(html, key, depth > 0)
