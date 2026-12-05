"""Page speed, applied to the finished HTML (links already relative).

- Photos over 120 KB get WebP copies at 640 / 1024 / 1600 px and a srcset, so a phone downloads a phone-sized file
  instead of a 2400 px original. Copies are cached in src/clinic/.imgcache and only remade when the photo changes.
- The page's stylesheets are joined, in their original order, into one minified file (assets/b-<hash>.css):
  one request instead of 18 before the page can paint.
- Images load lazily, except the first thing on screen (fetchpriority="high").
"""
import hashlib
import os
import re
import shutil

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, '.imgcache')
WIDTHS = (640, 1024, 1600)
MIN_BYTES = 120_000
WEBP_QUALITY = 78
SIZES_HERO = '100vw'
SIZES_OTHER = '(max-width:760px) 100vw, 50vw'

_variants_seen = {}
_bundles = {}


def _make(src, name, width, height, w):
    cached = os.path.join(CACHE, name)
    if not os.path.isfile(cached) or os.path.getmtime(cached) < os.path.getmtime(src):
        os.makedirs(CACHE, exist_ok=True)
        with Image.open(src) as im:
            im = im.convert('RGBA' if im.mode in ('RGBA', 'LA', 'P') else 'RGB')
            im.resize((w, round(height * w / width)), Image.LANCZOS).save(cached, 'WEBP', quality=WEBP_QUALITY, method=6)
    return cached


def variants(out, rel):
    """[(url relative to the site root, width)] for a big photo, or None."""
    if rel in _variants_seen:
        return _variants_seen[rel]
    src = os.path.join(out, rel)
    result = None
    if os.path.isfile(src) and os.path.getsize(src) >= MIN_BYTES:
        with Image.open(src) as im:
            width, height = im.size
        stem = os.path.splitext(rel[len('assets/'):])[0].replace('/', '_')
        result = []
        for w in sorted({min(x, width) for x in WIDTHS}):
            name = f'{stem}-{w}.webp'
            cached = _make(src, name, width, height, w)
            dst = os.path.join(out, 'assets', 'opt', name)
            if not os.path.isfile(dst):
                os.makedirs(os.path.dirname(dst), exist_ok=True)
                shutil.copy2(cached, dst)
            result.append((f'assets/opt/{name}', w))
    _variants_seen[rel] = result
    return result


IMG = re.compile(r'<img\b[^>]*>')
SOURCE_ONE = re.compile(r'<source srcset="((?:\.\./)*)(assets/[^"\s,]+\.(?:jpe?g|png|webp))"([^>]*)>')
SRC = re.compile(r'\bsrc="((?:\.\./)*)(assets/[^"]+\.(?:jpe?g|png|webp))"', re.I)


def _srcset(up, vs):
    return ', '.join(f'{up}{u} {w}w' for u, w in vs)


def images(html, out):
    def fix_img(m):
        tag = m.group(0)
        hero = 'fetchpriority="high"' in tag or 'class="bg"' in tag
        if 'srcset=' not in tag:
            s = SRC.search(tag)
            vs = s and variants(out, s.group(2))
            if vs:
                up = s.group(1)
                tag = tag.replace(s.group(0), f'src="{up}{vs[-1][0]}" srcset="{_srcset(up, vs)}" '
                                              f'sizes="{SIZES_HERO if hero else SIZES_OTHER}"', 1)
        if not hero:
            tag = tag.replace('loading="eager"', 'loading="lazy"')
            if 'loading=' not in tag:
                tag = tag.replace('<img', '<img loading="lazy"', 1)
        return tag

    def fix_source(m):
        vs = variants(out, m.group(2))
        if not vs:
            return m.group(0)
        return f'<source srcset="{_srcset(m.group(1), vs)}" sizes="{SIZES_HERO}"{m.group(3)}>'

    return IMG.sub(fix_img, SOURCE_ONE.sub(fix_source, html))


def minify(css):
    css = re.sub(r'/\*.*?\*/', '', css, flags=re.S)
    css = re.sub(r'\s*\n\s*', ' ', css)
    css = re.sub(r'[ \t]{2,}', ' ', css)
    return re.sub(r'\s*([{};])\s*', r'\1', css).strip()


LINK = re.compile(r'<link rel="stylesheet" href="((?:\.\./)*)assets/([\w.-]+\.css)(?:\?v=[\w]+)?">\n?')


def bundle_css(html, out):
    head_end = html.index('</head>')
    head = html[:head_end]
    links = LINK.findall(head)
    if len(links) < 2:
        return html
    up = links[0][0]
    names = tuple(n for _, n in links)
    if names not in _bundles:
        css = '\n'.join(minify(open(os.path.join(out, 'assets', n), encoding='utf-8').read()) for n in names)
        digest = hashlib.md5(css.encode('utf-8')).hexdigest()[:10]
        with open(os.path.join(out, 'assets', f'b-{digest}.css'), 'w', encoding='utf-8', newline='\n') as f:
            f.write(css)
        _bundles[names] = digest
    first = LINK.search(head)
    head = LINK.sub('', head)
    head = head[:first.start()] + f'<link rel="stylesheet" href="{up}assets/b-{_bundles[names]}.css">\n' + head[first.start():]
    return head + html[head_end:]


def apply(html, out):
    return bundle_css(images(html, out), out)
