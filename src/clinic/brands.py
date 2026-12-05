"""Fill the three text-only brand tiles (Tom Ford, Prada, Blackfin) with campaign photos, like the other brand tiles.
Photos are cropped to 640x800 and kept in src/clinic/img (sources in IMAGE-CREDITS.md).
A Ray-Ban card is added at the start of every "Brands in store" row."""
import re

FILES = {'Tom Ford': 'brand-tom-ford-640', 'Prada': 'brand-prada-640', 'Blackfin': 'brand-blackfin-640'}
TILE = re.compile(r'<li class="bf-i bf-txt(?: bf-wide)?"><span class="bf-ph" aria-hidden="true"><span dir="ltr">'
                  r'(Tom Ford|Prada|Blackfin)</span></span>')


def fill(html, ar):
    def photo(m):
        name = m.group(1)
        f = '/theme/assets/img/' + FILES[name]
        alt = f'إطارات {name}.' if ar else f'{name} frames.'
        return (f'<li class="bf-i"><picture><source type="image/webp" srcset="{f}.webp">'
                f'<img src="{f}.jpg" width="640" height="800" alt="{alt}" loading="lazy" decoding="async"></picture>')
    html = TILE.sub(photo, html)
    f = '/theme/assets/img/rayban'
    name = '<span class="info-nb" dir="ltr">Ray-Ban</span>' if ar else 'Ray-Ban'
    sub = 'نظارات شمسية وإطارات' if ar else 'Sunglasses &amp; frames'
    alt = 'امرأة ترتدي نظارة شمسية Ray-Ban Wayfarer سوداء.' if ar else 'A woman wearing black Ray-Ban Wayfarer sunglasses.'
    rayban = (f'<li class="bf-i"><picture><source type="image/webp" srcset="{f}.webp"><img src="{f}.jpg" width="1280" '
              f'height="1600" alt="{alt}" loading="lazy" decoding="async"></picture><b class="bf-n">{name}</b>'
              f'<span class="bf-m">{sub}</span></li>')
    return html.replace('<ul class="bf-row">', '<ul class="bf-row">' + rayban)
