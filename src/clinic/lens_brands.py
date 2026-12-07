"""Frames & sunglasses page (EN + AR): the spectacle lens brands we offer, after "Our brands".

Each tile shows the maker's logo (src/clinic/img/lens-*.svg/png, sources in IMAGE-CREDITS-clinic.md) and one line
about it. Styles: clinic.css section 28.
"""
_LTR = '<span class="info-nb" dir="ltr">{}</span>'

# (file, name, width, height, line EN, line AR)
BRANDS = [
    ('lens-zeiss.svg', 'ZEISS', 567, 567, 'Precision lenses from Germany', 'عدسات دقيقة من ألمانيا'),
    ('lens-essilor.png', 'Essilor', 310, 310, 'Makers of Varilux and Crizal',
     'صانعة عدسات ' + _LTR.format('Varilux') + ' و' + _LTR.format('Crizal')),
    ('lens-rodenstock.svg', 'Rodenstock', 2044, 950, 'German lens maker since 1877', 'صانع عدسات ألماني منذ 1877'),
    ('lens-tokai.svg', 'Tokai', 50, 62, 'Japanese lens maker', 'صانع عدسات ياباني'),
    ('lens-nova.png', 'Nova', 400, 176, 'Digital lenses by Vision Rx Lab',
     'عدسات رقمية من ' + _LTR.format('Vision Rx Lab')),
]
TEXT = (('Spectacle lenses', 'Lenses from leading makers.',
         'Single vision, progressive and myopia control lenses, made to your prescription.'),
        ('عدسات النظارات', 'عدسات من كبرى الشركات المصنّعة.',
         'عدسات أحادية البؤرة ومتدرّجة وعدسات للسيطرة على قصر النظر، تُصنع وفق وصفتك.'))
AFTER = '<section class="hs hs-eyewear" id="brands">'


def section(ar):
    eyebrow, h2, lead = TEXT[ar]
    tiles = ''.join(
        f'<li class="lb-i"><span class="lb-logo"><img src="/theme/assets/img/{f}" width="{w}" height="{h}" '
        f'alt="{name}" loading="lazy" decoding="async"></span><span class="lb-m">{line_ar if ar else line_en}</span></li>'
        for f, name, w, h, line_en, line_ar in BRANDS)
    return (f'<section class="sec tight lb-sec" id="lens-brands" aria-labelledby="h-lens-brands"><div class="wrap">'
            f'<div class="sh"><div><span class="mono">{eyebrow}</span><h2 class="d2" id="h-lens-brands">{h2}</h2></div>'
            f'<p class="lead">{lead}</p></div><ul class="lb-grid">{tiles}</ul></div></section>')


def apply(html, rel):
    if not rel.endswith('eyewear.html'):
        return html
    a = html.find(AFTER)
    if a < 0:
        raise ValueError(f'{rel}: "Our brands" section not found for the lens brands')
    b = html.index('</section>', a) + len('</section>')
    return html[:b] + section(rel.startswith('ar/')) + html[b:]
