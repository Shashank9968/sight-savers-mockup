"""The Eaglet Eye ESP block on the keratoconus and scleral-lenses pages.

Layout follows the owner's Cosmos site (cosmosenterprises.in/eaglet-eye): a product card (name, maker line, text,
tags, links; the machine on a transparent cut-out), then what the scan measures, what it helps with, and key facts.
Content is from that page, rewritten in plain language for patients.
"""
import re

T = '/theme/assets/img/'
LTR = '<span class="info-nb" dir="ltr">{}</span>'.format
ICO = '<svg class="ico" aria-hidden="true" focusable="false"><use href="#{}"/></svg>'.format

TEXT = {
    'en': {
        'label': 'Diagnostic equipment',
        'name': 'Eaglet Eye ESP',
        'maker': 'Eye Surface Profiler, made by Eaglet Eye in the Netherlands',
        'body': 'One scan maps the whole front of your eye: the clear front (cornea) and the white of the eye (sclera). '
                'Most eye scanners only map the central 10 mm; the ESP measures out to where a scleral lens rests. '
                'Your lenses are designed from that map, so they fit the real shape of your eye.',
        'tags': ['Cornea + sclera map', 'Topography', 'CE marked'],
        'book': 'Book an assessment', 'more': 'Scleral lenses',
        'alt': 'Eaglet Eye ESP topographer',
        'root': '/',
        'feats_h': 'What the scan measures',
        'feats': [
            ('i-eye', 'The whole front of the eye', 'Cornea and sclera in a single capture, covering the full area a scleral lens sits on.'),
            ('i-scleral', 'Depth in every direction', 'How deep the front of your eye is, all the way round. This is the key number for how a scleral lens sits.'),
            ('i-lens', 'The tilt of the white of the eye', 'Whether the white of your eye is tilted or uneven, so the lens edge can follow its real shape.'),
            ('i-check', 'Fewer trial lenses', 'The map goes straight into the lens design software, so lenses are designed from data, not trial and error.'),
        ],
        'uses_h': 'Helps with',
        'uses': ['Keratoconus', 'After a cornea transplant', 'Irregular cornea after eye surgery', 'All scleral lens designs',
                 'Freeform scleral lenses', 'Checking a dry or damaged eye surface'],
        'facts_h': 'Key facts',
        'facts': [('Measures', 'Full cornea and sclera'), ('Gives', 'Height maps and depth profiles of the eye'),
                  ('Works with', 'EyePal and freeform scleral lens designs'), ('Made by', 'Eaglet Eye B.V., the Netherlands. CE marked')],
    },
    'ar': {
        'label': 'أجهزة التشخيص',
        'name': LTR('Eaglet Eye ESP'),
        'maker': 'جهاز مسح سطح العين، من صنع ' + LTR('Eaglet Eye') + ' في هولندا',
        'body': 'مسح واحد يرسم خريطة لمقدمة عينك كلها: الجزء الشفاف (القرنية) وبياض العين (الصلبة). '
                'معظم أجهزة المسح تقيس الـ 10 ملم الوسطى فقط، أما ' + LTR('ESP') + ' فيقيس حتى المنطقة التي تستقر عليها العدسة السكليرالية. '
                'تُصمَّم عدساتك من هذه الخريطة، فتناسب الشكل الحقيقي لعينك.',
        'tags': ['خريطة القرنية والصلبة', 'طبوغرافيا', 'حاصل على علامة ' + LTR('CE')],
        'book': 'احجز تقييماً', 'more': 'العدسات السكليرالية',
        'alt': 'جهاز طبوغرافيا Eaglet Eye ESP',
        'root': '/ar/',
        'feats_h': 'ماذا يقيس المسح',
        'feats': [
            ('i-eye', 'مقدمة العين كلها', 'القرنية والصلبة في التقاطة واحدة، تغطي كامل المنطقة التي تستقر عليها العدسة السكليرالية.'),
            ('i-scleral', 'العمق في كل اتجاه', 'مدى عمق مقدمة عينك من كل الجهات، وهو الرقم الأهم لطريقة استقرار العدسة السكليرالية.'),
            ('i-lens', 'ميلان بياض العين', 'هل بياض عينك مائل أو غير منتظم، لكي تتبع حافة العدسة شكله الحقيقي.'),
            ('i-check', 'عدسات تجريبية أقل', 'تنتقل الخريطة مباشرة إلى برنامج تصميم العدسات، فتُصمَّم العدسات من البيانات لا بالتجربة والخطأ.'),
        ],
        'uses_h': 'يساعد في',
        'uses': ['القرنية المخروطية', 'بعد زراعة القرنية', 'القرنية غير المنتظمة بعد جراحة العين', 'كل تصاميم العدسات السكليرالية',
                 'العدسات السكليرالية الحرة', 'متابعة سطح العين الجاف أو المتضرر'],
        'facts_h': 'معلومات أساسية',
        'facts': [('يقيس', 'القرنية والصلبة كاملتين'), ('يعطي', 'خرائط ارتفاع ومقاطع عمق للعين'),
                  ('يعمل مع', 'تصاميم ' + LTR('EyePal') + ' والعدسات السكليرالية الحرة'),
                  ('الصانع', LTR('Eaglet Eye B.V.') + '، هولندا. حاصل على علامة ' + LTR('CE'))],
    },
}

# keratoconus: figure + first detail box ("mapping") are replaced; the other boxes (lens options) stay below
OLD_KC = re.compile(r'<div class="cz-dg wf"><figure class="cz-dfig"><img[^>]*own-eaglet-esp\.jpg[^>]*>.*?</figure>'
                    r'<div class="cz-dbs"><div class="cz-db">.*?</div>', re.S)
# scleral lenses: the whole figure + single box is replaced
OLD_SC = re.compile(r'<div class="cz-dg wf"><figure class="cz-dfig"><img[^>]*own-eaglet-esp\.jpg[^>]*>.*?</figure>'
                    r'<div class="cz-dbs"><div class="cz-db">.*?</div></div></div>', re.S)


def card(t):
    tags = ''.join(f'<li>{x}</li>' for x in t['tags'])
    return (f'<article class="eg-card"><div class="eg-txt"><span class="mono">{t["label"]}</span>'
            f'<h3 class="eg-h">{t["name"]}</h3><p class="eg-maker">{t["maker"]}</p><p>{t["body"]}</p>'
            f'<ul class="eg-tags">{tags}</ul><div class="eg-links">'
            f'<a class="btn btn-book" href="{t["root"]}book.html?s=kc">{ICO("i-cal")} {t["book"]}</a>'
            f'<a class="lnk" href="{t["root"]}scleral-lenses.html">{t["more"]}</a>'
            f'</div></div><div class="eg-ph"><picture><source type="image/webp" srcset="{T}eaglet-esp-480.webp">'
            f'<img src="{T}eaglet-esp-480.png" width="480" height="600" alt="{t["alt"]}" loading="lazy" decoding="async">'
            f'</picture></div></article>')


def details(t):
    feats = ''.join(f'<li>{ICO(i)}<b>{h}</b><span>{p}</span></li>' for i, h, p in t['feats'])
    uses = ''.join(f'<li>{u}</li>' for u in t['uses'])
    facts = ''.join(f'<div><dt>{k}</dt><dd>{v}</dd></div>' for k, v in t['facts'])
    return (f'<div class="eg-more-info"><h3 class="eg-sub">{t["feats_h"]}</h3><ul class="eg-feats">{feats}</ul>'
            f'<div class="eg-foot"><div><h3 class="eg-sub">{t["uses_h"]}</h3><ul class="eg-uses">{uses}</ul></div>'
            f'<div><h3 class="eg-sub">{t["facts_h"]}</h3><dl class="eg-facts">{facts}</dl></div></div></div>')


def apply(html, ar, key):
    t = TEXT['ar' if ar else 'en']
    if key == 'keratoconus':
        m = OLD_KC.search(html)
        new = card(t) + details(t) + '<div class="eg-wrap"><div class="cz-dbs eg-more">'
    else:
        m = OLD_SC.search(html)
        new = card(t) + details(t)
    if not m:
        raise ValueError(f'{key}: Eaglet figure not found')
    return html[:m.start()] + new + html[m.end():]
