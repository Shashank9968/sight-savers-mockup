"""Build clinic/: the information site (no online store) in the oct17 design.

Content comes from the v1.3.0-1 theme zip, rendered to static HTML with render.py. The home page follows oct17/index.html.
Every inner page with a photo gets a light hero: dark text on the sky-blue gradient, photo beside it (clinic.css section 2).
No breadcrumb trail; the three stores are named only where they matter (trim_stores.py).

Usage: python build.py <rendered_site_dir> <zip_theme_assets_dir> <repo_dir>
"""
import hashlib
import os
import re
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import home_en  # noqa: E402
import home_ar  # noqa: E402
import heroes  # noqa: E402
import port_hero  # noqa: E402
import flatten  # noqa: E402
import eaglet  # noqa: E402
import brands  # noqa: E402
import trim_stores  # noqa: E402
import cl_page  # noqa: E402
import polish  # noqa: E402
import perf  # noqa: E402
import fonts  # noqa: E402
import no_uae  # noqa: E402
import wording  # noqa: E402
import no_clinic  # noqa: E402
import contact_cards  # noqa: E402
import merge  # noqa: E402
import vision_care  # noqa: E402
import care_copy  # noqa: E402
import lens_brands  # noqa: E402
import store_photos  # noqa: E402
import booking_live  # noqa: E402
import text_size  # noqa: E402
import json  # noqa: E402
from functools import lru_cache  # noqa: E402

SITE, ZASSETS, REPO = sys.argv[1], sys.argv[2], sys.argv[3]
O17 = os.path.join(REPO, 'oct17')
OUT = os.path.join(REPO, 'clinic')
HERE = os.path.dirname(os.path.abspath(__file__))
SKIP_ASSETS = {'wp-shim.js'}
# oct17 photos used on the new home page (not in the zip)
O17_IMAGES = ['man-studio.jpg', 'man-studio.webp', 'clinic-exam-wide.jpg', 'kid.jpg', 'phoropter.jpg', 'lens-hand.jpg',
              'framewall.jpg', 'tryon.jpg', 'contacts.jpg', 'colour-eye-blue.jpg', 'lens-essentials.jpg',
              'lens-flatlay.jpg', 'colour-portrait.jpg', 'redframes.jpg', 'sunglasses-wall.jpg', 'lens-solution.jpg']
CSS_V = ''


def copy_assets():
    dst = os.path.join(OUT, 'assets')
    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    shutil.copytree(ZASSETS, dst, ignore=lambda d, names: [n for n in names if n in SKIP_ASSETS])
    for name in O17_IMAGES:
        src = os.path.join(O17, 'assets', 'img', name)
        if not os.path.isfile(src):
            raise FileNotFoundError(src)
        shutil.copy2(src, os.path.join(dst, 'img', name))
    for f in os.listdir(dst):
        if f.endswith('.css'):
            use_tokens(os.path.join(dst, f))
    tokens = read(os.path.join(HERE, 'tokens.css'))              # fonts and colours: the one place to change them
    hero_css = fonts.tokenise(port_hero.port(read(os.path.join(O17, 'assets', 'cosmos.css'))))
    own_css = read(os.path.join(HERE, 'clinic.css'))
    fonts.check(hero_css, 'oct17 hero CSS')
    fonts.check(own_css, 'src/clinic/clinic.css')
    header = '/* oct17 home hero, from oct17/assets/cosmos.css (body.hiq -> body.h17) */\n'
    with open(os.path.join(dst, 'clinic.css'), 'w', encoding='utf-8', newline='\n') as f:
        f.write(tokens + '\n\n' + header + hero_css + '\n\n' + own_css)
    global CSS_V
    CSS_V = hashlib.md5((tokens + hero_css + own_css).encode('utf-8')).hexdigest()[:8]
    credits = open(os.path.join(O17, 'IMAGE-CREDITS.md'), encoding='utf-8').read()
    credits += open(os.path.join(HERE, 'IMAGE-CREDITS-clinic.md'), encoding='utf-8').read()
    with open(os.path.join(OUT, 'IMAGE-CREDITS.md'), 'w', encoding='utf-8', newline='\n') as f:
        f.write(credits)
    for name in os.listdir(os.path.join(HERE, 'img')):               # our own images (Eaglet cut-out, brand photos)
        shutil.copy2(os.path.join(HERE, 'img', name), os.path.join(dst, 'img', name))
    for name in os.listdir(os.path.join(HERE, 'fonts')):             # heading font, Cormorant Garamond (SIL OFL)
        shutil.copy2(os.path.join(HERE, 'fonts', name),
                     os.path.join(dst, 'fonts', 'OFL-cormorant.txt' if name == 'OFL.txt' else name))


def read(path):
    with open(path, encoding='utf-8') as f:
        return f.read()


def use_tokens(path):
    """Theme stylesheet: fonts only through the tokens.css variables (see fonts.py)."""
    css = fonts.tokenise(read(path))
    fonts.check(css, os.path.relpath(path, OUT))
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        f.write(css)


def relink(html, depth):
    """Root-relative theme URLs -> paths relative to the page (depth 0 = clinic/, 1 = clinic/ar/)."""
    up = '../' * depth
    html = html.replace('/theme/assets/', up + 'assets/')
    html = re.sub(r'((?:href|action|src)=")/(?!/)', lambda m: m.group(1) + up, html)
    if depth:
        html = html.replace('href="../ar/', 'href="')
        html = html.replace('action="../ar/', 'action="')
    html = html.replace(' data-root="/theme/"', ' data-root="' + up + '"')
    return html


def clean(html):
    html = re.sub(r'<script>window\.SSO_WP=.*?</script>\n?', '', html, flags=re.S)
    html = re.sub(r'<script src="[^"]*wp-shim\.js"></script>\n?', '', html)
    html = html.replace('."" target=', '." target=')           # stray quote in two data-wa attributes
    html = html.replace('?"" target=', '?" target=')
    return html


# store-760.jpg and store1.jpg are stock photos. Where they stand for "our stores" (menu card, "Our story" link),
# show the real storefront. The stores page itself is handled in heroes.fix_store_photos.
STOCK_STORE = re.compile(r'/theme/assets/img/store(?:-760|1)\.jpg')


def real_store_photos(html):
    return STOCK_STORE.sub('/theme/assets/about/storefront-800.jpg', html)


CRUMB = re.compile(r'<nav class="crumb[^"]*"[^>]*>.*?</nav>\s?', re.S)
# the small "Who it's for / Where" strip under the hero is dropped; its points are covered in the page sections
GLANCE = re.compile(r'<section class="sp-glance-sec"[^>]*>.*?</section>\s?', re.S)


def add_css(html, depth):
    """Same stylesheets on every page: the scleral hero styles go in after quiz.css, clinic.css goes last."""
    up = '../' * depth
    if 'scleral-hero.css' not in html:
        html = html.replace(f'<link rel="stylesheet" href="{up}assets/quiz.css">\n',
                            f'<link rel="stylesheet" href="{up}assets/quiz.css">\n'
                            f'<link rel="stylesheet" href="{up}assets/scleral-hero.css">\n', 1)
    # ?v= changes whenever clinic.css changes, so browsers do not keep using an old copy
    return html.replace('</head>', f'<link rel="stylesheet" href="{up}assets/clinic.css?v={CSS_V}">\n</head>', 1)


def set_body(html, cls):
    return re.sub(r'<body class="[^"]*">', f'<body class="{cls}">', html, count=1)


def replace_main(html, main):
    a, b = html.index('<main'), html.index('</main>') + len('</main>')
    return html[:a] + main + html[b:]


def o17_main(name):
    s = open(os.path.join(O17, name), encoding='utf-8').read()
    return s[s.index('<main'):s.index('</main>') + 7]


@lru_cache(maxsize=None)
def home_main(depth):
    """The new home page <main> (0 = English, 1 = Arabic)."""
    en_zip = open(os.path.join(SITE, 'index.html'), encoding='utf-8').read()
    en = home_en.build(o17_main('index.html'), en_zip)
    if depth == 0:
        return en
    return home_ar.build(en, open(os.path.join(SITE, 'ar', 'index.html'), encoding='utf-8').read())


def page(rel):
    src = os.path.join(SITE, rel)
    depth = rel.count('/')
    html = clean(open(src, encoding='utf-8').read())
    key = os.path.basename(rel)[:-5]
    body = [c for c in re.search(r'<body class="([^"]*)">', html).group(1).split() if c != 'ohero']
    if key == 'index':
        html = replace_main(html, home_main(depth))
        body += ['ohero', 'h17']
    else:
        html = flatten.flatten(heroes.convert(html, key, depth))
        if key in ('keratoconus', 'scleral-lenses'):
            html = eaglet.apply(html, depth > 0, key)
    html = GLANCE.sub('', CRUMB.sub('', trim_stores.apply(html, key, depth > 0)))
    if key == 'contact-lenses':
        html = cl_page.apply(html, depth > 0)              # redesigned page body
    html = polish.apply(html, key, depth > 0)                # design-review fixes (hero buttons, meta, ARIA)
    html = no_uae.apply(html)                                # no "only in the UAE" claim anywhere
    no_uae.check(html, rel)
    html = set_body(brands.fill(real_store_photos(html), depth > 0), ' '.join(body))
    html = wording.apply(html)                               # professional wording, no "in store" tags
    wording.check(html, rel)
    html = no_clinic.apply(html)                             # no "clinic" / "specialist" claims (DHA)
    no_clinic.check(html, rel)
    html = vision_care.apply(html)                           # "Vision care", not "specialty" (DHA)
    vision_care.check(html, rel)
    return contact_cards.apply(html, key, depth > 0)         # no phone numbers in the page content


def write(rel, html):
    depth = rel.count('/')
    contact_cards.check(html, rel, os.path.basename(rel)[:-5])
    html = perf.apply(add_css(relink(html, depth), depth), OUT)   # smaller images, one stylesheet, lazy images
    dst = os.path.join(OUT, rel)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    open(dst, 'w', encoding='utf-8', newline='\n').write(html)


def fix_search_index(assets):
    path = os.path.join(assets, 'search-index.json')
    data = care_copy.fix_index(vision_care.fix_index(merge.fix_index(json.load(open(path, encoding='utf-8')))))
    json.dump(data, open(path, 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, separators=(',', ':'))


def main():
    copy_assets()
    no_clinic.patch_assets(os.path.join(OUT, 'assets'))
    care_copy.patch_assets(os.path.join(OUT, 'assets'))       # booking: "message or call" to confirm
    booking_live.patch_assets(os.path.join(OUT, 'assets'))    # live booking: sends requests, Dubai-time days
    text_size.patch_assets(os.path.join(OUT, 'assets'))       # easier reading: 16px text, 14px labels
    fix_search_index(os.path.join(OUT, 'assets'))
    pages = {}
    for root, _, files in os.walk(SITE):
        for f in sorted(files):
            if f.endswith('.html'):
                rel = os.path.relpath(os.path.join(root, f), SITE).replace(os.sep, '/')
                pages[rel] = page(rel)
    done = merge.apply(pages)                                # fewer pages: merged topics, placeholder removed
    # finder, vision therapy, no prices (care_copy); lens brands; real store photos; live booking form
    done = {rel: booking_live.apply(store_photos.apply(lens_brands.apply(care_copy.apply(html, rel), rel), rel), rel)
            for rel, html in done.items()}
    for rel, html in done.items():
        care_copy.check(html, rel)
        store_photos.check(html, rel)
    for rel, html in done.items():
        write(rel, html)
    for rel, html in merge.stubs().items():                  # old addresses forward to the new sections
        open(os.path.join(OUT, rel), 'w', encoding='utf-8', newline='\n').write(html)
    missing = wording.unused() + no_clinic.unused() + vision_care.unused() + care_copy.unused()
    if missing:
        raise ValueError(f'wording: not found on any page: {missing}')
    print('built', len(done), 'pages into', OUT)


if __name__ == '__main__':
    main()
