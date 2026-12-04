"""Keratoconus page: show the Eaglet Eye ESP as a product card, laid out like the owner's Cosmos site
(name, maker line, short text, tags, links on one side; the machine on a transparent background on the other)."""
import re

T = '/theme/assets/img/'
LTR = '<span class="info-nb" dir="ltr">{}</span>'

TEXT = {
    'en': {
        'label': 'Diagnostic equipment',
        'name': 'Eaglet Eye ESP',
        'maker': 'Eye Surface Profiler, made by Eaglet Eye in the Netherlands',
        'body': 'One scan maps the whole front of your eye: the clear front (cornea) and the white of the eye (sclera). '
                'Your lenses are designed from that map, so they fit the real shape of your eye.',
        'tags': ['Cornea + sclera map', 'Topography', 'CE marked'],
        'book': 'Book an assessment', 'more': 'Scleral lenses',
        'alt': 'Eaglet Eye ESP topographer',
        'root': '/',
    },
    'ar': {
        'label': 'أجهزة التشخيص',
        'name': LTR.format('Eaglet Eye ESP'),
        'maker': 'جهاز مسح سطح العين، من صنع ' + LTR.format('Eaglet Eye') + ' في هولندا',
        'body': 'مسح واحد يرسم خريطة لمقدمة عينك كلها: الجزء الشفاف (القرنية) وبياض العين (الصلبة). '
                'تُصمَّم عدساتك من هذه الخريطة، فتناسب الشكل الحقيقي لعينك.',
        'tags': ['خريطة القرنية والصلبة', 'طبوغرافيا', 'حاصل على علامة ' + LTR.format('CE')],
        'book': 'احجز تقييماً', 'more': 'العدسات السكليرالية',
        'alt': 'جهاز طبوغرافيا Eaglet Eye ESP',
        'root': '/ar/',
    },
}

# figure + the first detail box ("mapping"), which the card replaces; the other boxes stay, below the card
OLD = re.compile(r'<div class="cz-dg wf"><figure class="cz-dfig"><img[^>]*own-eaglet-esp\.jpg[^>]*>.*?</figure>'
                 r'<div class="cz-dbs"><div class="cz-db">.*?</div>', re.S)


def card(lang):
    t = TEXT[lang]
    tags = ''.join(f'<li>{x}</li>' for x in t['tags'])
    return (f'<article class="eg-card"><div class="eg-txt"><span class="mono">{t["label"]}</span>'
            f'<h3 class="eg-h">{t["name"]}</h3><p class="eg-maker">{t["maker"]}</p><p>{t["body"]}</p>'
            f'<ul class="eg-tags">{tags}</ul><div class="eg-links">'
            f'<a class="btn btn-book" href="{t["root"]}book.html?s=kc"><svg class="ico" aria-hidden="true" focusable="false">'
            f'<use href="#i-cal"/></svg> {t["book"]}</a>'
            f'<a class="lnk" href="{t["root"]}scleral-lenses.html">{t["more"]}</a>'
            f'</div></div><div class="eg-ph"><picture><source type="image/webp" srcset="{T}eaglet-esp-480.webp">'
            f'<img src="{T}eaglet-esp-480.png" width="480" height="600" alt="{t["alt"]}" loading="lazy" decoding="async">'
            f'</picture></div></article>')


def apply(html, ar):
    m = OLD.search(html)
    if not m:
        raise ValueError('keratoconus Eaglet figure not found')
    new = card('ar' if ar else 'en') + '<div class="eg-wrap"><div class="cz-dbs eg-more">'
    return html[:m.start()] + new + html[m.end():]
