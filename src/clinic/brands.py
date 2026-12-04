"""Fill the three text-only brand tiles (Tom Ford, Prada, Blackfin) with campaign photos, like the other brand tiles.
Photos are cropped to 640x800 and kept in src/clinic/img (sources in IMAGE-CREDITS.md)."""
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
    return TILE.sub(photo, html)
