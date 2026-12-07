"""Real photos of our three stores (EN + AR), supplied by the store, in src/clinic/img/store-*.jpg.

BurJuman and DIP are cropped to 3:2, the shape of the photo slot on the store cards. Al Karama is the whole portrait
photo (user choice, 2026-12-07): its card is taller, class ph-tall (clinic.css section 30).

  Stores page cards  -> each store card shows its own storefront (Al Karama no longer says "photo coming soon")
  Stores menu card   -> the BurJuman storefront, in place of the older, smaller copy of the same photo
  Home store cards   -> each card's drawn map placeholder becomes its storefront (styles: clinic.css section 30)

apply() runs on every page after merge; check() stops the build if a store card lacks its photo.
"""
import re

T = '/theme/assets/img/'
PHOTOS = {   # store id: (file, width, height, alt EN, alt AR)
    'karama': ('store-karama.jpg', 1026, 1260, 'The Sight Savers Optics storefront in Al Karama.',
               'واجهة متجر سايت سيفرز للبصريات في الكرامة'),
    'burjuman': ('store-burjuman.jpg', 1494, 996, 'The Sight Savers Optics storefront at BurJuman.',
                 'واجهة متجر سايت سيفرز للبصريات في برجمان'),
    'dip': ('store-dip.jpg', 1360, 907, 'The Sight Savers Optics storefront at Dubai Investment Park.',
            'واجهة متجر سايت سيفرز للبصريات في مجمع دبي للاستثمار'),
}
OLD_MENU_PHOTO = '/theme/assets/about/storefront-800.jpg'
_HOME = re.compile(r'(<article class="gf-store">)<svg class="gf-map".*?</svg>(.*?store=(karama|burjuman|dip)")', re.S)
_CARD = re.compile(r'(<div class="s" id="(karama|burjuman|dip)">.*?<div class="store-ph">).*?(</div>)', re.S)


def _img(store, ar):
    f, w, h, alt_en, alt_ar = PHOTOS[store]
    tall = ' class="ph-tall"' if h > w else ''
    return (f'<img{tall} decoding="async" src="{T}{f}" width="{w}" height="{h}" alt="{alt_ar if ar else alt_en}" '
            'loading="lazy">')


def _home_img(store, ar):
    img = _img(store, ar)
    if img.startswith('<img class="ph-tall" '):
        return img.replace('<img class="ph-tall" ', '<img class="gf-map gf-ph ph-tall" ', 1)
    return img.replace('<img ', '<img class="gf-map gf-ph" ', 1)


def apply(html, rel):
    ar = rel.startswith('ar/')
    if rel.endswith('stores.html'):
        html = _CARD.sub(lambda m: m.group(1) + _img(m.group(2), ar) + m.group(3), html)
    if rel.endswith('index.html'):        # home "Three stores across Dubai": the photo replaces the drawn map
        html = _HOME.sub(lambda m: m.group(1) + _home_img(m.group(3), ar) + m.group(2), html)
    return html.replace(OLD_MENU_PHOTO, T + PHOTOS['burjuman'][0])


def check(html, rel):
    if OLD_MENU_PHOTO in html or 'store-np' in html or '<svg class="gf-map"' in html:
        raise ValueError(f'{rel}: old store photo, drawn map or "photo coming soon" panel left')
    if rel.endswith('stores.html'):
        for store, (f, *_rest) in PHOTOS.items():
            if not re.search(rf'<div class="s" id="{store}">.*?<div class="store-ph"><img [^>]*{f}', html, re.S):
                raise ValueError(f'{rel}: no photo on the {store} store card')
