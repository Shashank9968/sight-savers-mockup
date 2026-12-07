"""Fewer pages, nothing lost (EN + AR). Runs once every page is built, before links are made relative.

- Coloured lenses   -> Contact lenses   #coloured       (the exam note and the Book button move into its section)
- Scleral lenses    -> Keratoconus      #scleral        (what they are, the interactive figure, who they help,
                                                          the fitting steps, our lenses, the FAQs)
- RevitalVision     -> dropped: the address forwards to Vision therapy (vision_therapy.py rewrites that page)
- Ortho-K           -> Myopia control   #ortho-k        (what it is, who it suits, the overnight simulator, details,
                                                          the fitting steps, the FAQs)
- the "Coming soon" placeholder (page.html) is removed, with the menu and footer links that pointed to it.

Sections both pages had (team, corneal mapping, urgent care, related, next step) are kept once. Every link to a
removed page now goes to its new section, and the old addresses still work: stub() writes a small page that forwards
visitors there.
"""
import re

MOVED = {                                   # removed page -> (page it now lives on, section id)
    'coloured': ('contact-lenses', 'coloured'),
    'scleral-lenses': ('keratoconus', 'scleral'),
    'ortho-k': ('myopia-control', 'ortho-k'),
}
GONE = 'page'                               # "Coming soon" placeholder -> home page
DROPPED = {'revitalvision': 'vision-therapy'}   # removed page -> page its links and old address now open

# source page -> (prefix for its ids, target section the moved ones follow, moved sections in order)
SECTIONS = {
    'scleral-lenses': ('scl-', 'id="options"', ['id="what"', 'pr-sec', 'id="who"', 'h-proc', 'id="brands"']),
    'ortho-k': ('ok-', 'id="visit"', ['id="what"', 'id="signs"', 'id="vision"', 'id="detail"', 'id="visit"']),
}

_OK = '<span class="info-nb" dir="ltr">Ortho-K</span>'
# headings of moved sections that only made sense on their own page: source page -> {heading id: (EN, AR)}
RETITLE = {
    'ortho-k': {'h-what': ('Ortho-K overnight lenses', f'عدسات {_OK} الليلية'),
                'h-signs': ('Who Ortho-K can suit', f'لمن تناسب عدسات {_OK}'),
                'h-vis': ('How Ortho-K works overnight', f'كيف تعمل عدسات {_OK} أثناء النوم'),
                'h-visit': ('Your Ortho-K fitting, step by step', f'تركيب عدسات {_OK}، خطوة بخطوة')},
}
# small label above a moved heading: source page -> {heading id: (EN, AR)}
EYEBROW = {}

# page titles and headings of the pages that now hold two topics
TITLES = {
    'keratoconus': ('Keratoconus & scleral lenses in Dubai · Sight Savers Optics',
                    'القرنية المخروطية والعدسات السكليرالية في دبي · Sight Savers Optics'),
    'myopia-control': ('Myopia control & Ortho-K in Dubai · Sight Savers Optics',
                       'السيطرة على قصر النظر وعدسات Ortho-K في دبي · Sight Savers Optics'),
}
H1 = {
    'myopia-control': ('Myopia control &amp; <em>Ortho-K</em>.', f'السيطرة على قصر النظر و<em>{_OK}</em>.'),
}
BOOK_LENS_EXAM = ('Book a lens exam', 'احجز فحص العدسات')
STUB_TEXT = ('This page has moved.', 'نُقلت هذه الصفحة.')

_SEC = re.compile(r'<(/?)section\b[^>]*>')
_REFS = re.compile(r'\b(aria-labelledby|aria-controls|aria-describedby|for|headers)="([^"]*)"')


def _main(html):
    return html.index('<main'), html.index('</main>')


def sections(html):
    """Top-level <section> blocks of <main>, as (start, end) offsets into html."""
    a, b = _main(html)
    out, depth, start = [], 0, None
    for m in _SEC.finditer(html, a, b):
        if m.group(1):
            depth -= 1
            if depth == 0:
                out.append((start, m.end()))
        else:
            if depth == 0:
                start = m.start()
            depth += 1
    return out


def _find(html, marker):
    """The top-level section whose opening tag contains marker."""
    hits = [(s, e) for s, e in sections(html) if marker in html[s:html.index('>', s)]]
    if len(hits) != 1:
        raise ValueError(f'merge: {len(hits)} sections match {marker!r}')
    return hits[0]


def _rename_ids(block, taken, prefix):
    """Give ids in a moved block a prefix where the target page already uses them; fix references to match."""
    ren = {}
    for i in re.findall(r'\bid="([^"]+)"', block):
        if i in taken:
            ren[i] = prefix + i
    if not ren:
        return block
    block = re.sub(r'\bid="([^"]+)"', lambda m: f'id="{ren.get(m.group(1), m.group(1))}"', block)
    block = _REFS.sub(lambda m: f'{m.group(1)}="' + ' '.join(ren.get(t, t) for t in m.group(2).split()) + '"', block)
    block = re.sub(r'href="#([^"]+)"', lambda m: f'href="#{ren.get(m.group(1), m.group(1))}"', block)
    return re.sub(r'url\(#([^)]+)\)', lambda m: f'url(#{ren.get(m.group(1), m.group(1))})', block)


def _ids(html):
    a, b = _main(html)
    return set(re.findall(r'\bid="([^"]+)"', html[a:b]))


def _retitle(block, src, ar):
    for hid, pair in RETITLE.get(src, {}).items():
        if f'id="{hid}"' not in block:
            continue
        block, n = re.subn(rf'(<h2\b[^>]*\bid="{hid}"[^>]*>).*?(</h2>)', lambda m: m.group(1) + pair[ar] + m.group(2),
                           block, count=1, flags=re.S)
        if not n:
            raise ValueError(f'merge: heading {hid} not found in {src}')
    for hid, pair in EYEBROW.get(src, {}).items():
        if f'id="{hid}"' not in block:
            continue
        block, n = re.subn(rf'<span class="mono">[^<]*</span>(<h2\b[^>]*\bid="{hid}")',
                           lambda m: f'<span class="mono">{pair[ar]}</span>' + m.group(1), block, count=1)
        if not n:
            raise ValueError(f'merge: label above {hid} not found in {src}')
    return block


def _head_assets(target, source):
    """Stylesheets and scripts the moved sections need (the scleral figure, the Ortho-K simulator)."""
    head = target[:target.index('</head>')]
    for tag in re.findall(r'<link rel="stylesheet" href="[^"]+">', source):
        if tag not in head and 'scleral-hero' not in tag:          # hero styles stay with the old hero
            target = target.replace('</head>', tag + '\n</head>', 1)
    for tag in re.findall(r'<script defer src="[^"]+"></script>', source):
        if tag not in target:
            target = target.replace('</body>', tag + '\n</body>', 1)
    return target


_Q = re.compile(r'<div class="q"><button\b.*?</button><div\b[^>]*role="region"[^>]*>.*?</div></div>', re.S)


def _question(item):
    q = re.search(r'<button\b[^>]*>(.*?)<svg', item, re.S).group(1)
    return re.sub(r'\W+', ' ', re.sub(r'<[^>]+>', '', q)).strip().lower()


def _merge_faq(target, source, prefix):
    s, e = _find(source, 'id="faq"')
    t0, t1 = _find(target, 'id="faq"')
    have = {_question(q) for q in _Q.findall(target[t0:t1])}
    new = [q for q in _Q.findall(source[s:e]) if _question(q) not in have]
    if not new:
        return target
    items = _rename_ids(''.join(new), _ids(target), prefix)
    end = target.rindex('</div></div></section>', t0, t1)
    return target[:end] + items + target[end:]


def _move(target, source, src, ar):
    prefix, after, markers = SECTIONS[src]
    anchor = MOVED[src][1]
    blocks = []
    for k, marker in enumerate(markers):
        s, e = _find(source, marker)
        block = _retitle(source[s:e], src, ar)
        if k == 0:                                           # the first moved section carries the anchor
            tag = block[:block.index('>')]
            new = re.sub(r'\bid="[^"]*"', f'id="{anchor}"', tag) if ' id="' in tag else tag + f' id="{anchor}"'
            block = new + block[len(tag):]
        blocks.append(block)
    moved = _rename_ids(''.join(blocks), _ids(target) - {anchor}, prefix)
    _, end = _find(target, after)
    target = target[:end] + moved + target[end:]
    return _head_assets(_merge_faq(target, source, prefix), source)


def _coloured(target, source, ar):
    """Contact lenses #coloured: the exam note and the Book button from the old Coloured lenses page."""
    s, e = _find(target, 'id="coloured"')
    sec = target[s:e]
    note = re.search(r'<section class="cl-close".*?<p class="lead">(.*?)</p>', source, re.S).group(1)
    book = (f'<a class="btn btn-book clp-btn" href="{"/ar/" if ar else "/"}book.html?s=cl"><svg class="ico" '
            f'aria-hidden="true" focusable="false"><use href="#i-cal"/></svg> {BOOK_LENS_EXAM[ar]}</a>')
    sec, n = re.subn(r'<a class="btn btn-line clp-btn" href="[^"]*coloured\.html">.*?</a>',
                     lambda m: f'<p>{note}</p>' + book, sec, count=1, flags=re.S)
    if not n:
        raise ValueError('merge: "See coloured lenses" button not found on contact lenses')
    return target[:s] + sec + target[e:]


def _titles(html, key, ar):
    if key in TITLES:
        t = TITLES[key][ar]
        html, n = re.subn(r'<title>[^<]*</title>', f'<title>{t}</title>', html, count=1)
        html = re.sub(r'(<meta property="og:title" content=")[^"]*(")', lambda m: m.group(1) + t + m.group(2), html)
        if not n:
            raise ValueError(f'merge: no <title> on {key}')
    if key in H1:
        html, n = re.subn(r'(<h1\b[^>]*>).*?(</h1>)', lambda m: m.group(1) + H1[key][ar] + m.group(2), html,
                          count=1, flags=re.S)
        if not n:
            raise ValueError(f'merge: no <h1> on {key}')
    return html


_LINK = re.compile(r'(href=")((?:/ar/|/)?)(' + '|'.join(map(re.escape, MOVED)) + r')\.html(?:#[^"]*)?"')
_DROP = re.compile(r'(href=")((?:/ar/|/)?)(' + '|'.join(map(re.escape, DROPPED)) + r')\.html(?:#[^"]*)?"')
_GONE_LI = re.compile(r'<li><a href="(?:/ar/|/)?' + GONE + r'\.html[^"]*">[^<]*</a></li>')
_GONE_A = re.compile(r'<a href="(?:/ar/|/)?' + GONE + r'\.html[^"]*">[^<]*</a>')


def relink(html):
    """Links to a removed page -> its new section; links to the placeholder page are dropped."""
    html = _LINK.sub(lambda m: f'{m.group(1)}{m.group(2)}{MOVED[m.group(3)][0]}.html#{MOVED[m.group(3)][1]}"', html)
    html = _DROP.sub(lambda m: f'{m.group(1)}{m.group(2)}{DROPPED[m.group(3)]}.html"', html)
    html = _GONE_A.sub('', _GONE_LI.sub('', html))
    html = re.sub(r'<nav class="legal"[^>]*></nav>', '', html)
    if re.search(r'href="(?:/ar/|/)?' + GONE + r'\.html', html):
        raise ValueError('merge: a link to the placeholder page is left')
    return html


def _dedupe_related(html, rel):
    """Related cards: none to the page itself, one per page."""
    here = '/' + rel

    def fix(m):
        seen, out = {here}, []
        for card in re.findall(r'<a class="sp-rel" href="[^"]*">.*?</a>', m.group(2), re.S):
            page = re.search(r'href="([^"#?]*)', card).group(1)
            if page not in seen:
                seen.add(page)
                out.append(card)
        return m.group(1) + ''.join(out) + m.group(3)
    return re.sub(r'(<div class="sp-rels">)(.*?)(</div>)', fix, html, flags=re.S)


def apply(pages):
    """pages: {rel path: html}. Returns a new dict without the removed pages."""
    out = dict(pages)
    for prefix in ('', 'ar/'):
        ar = bool(prefix)
        for src, (dst, _) in MOVED.items():
            target, source = out[prefix + dst + '.html'], out.pop(prefix + src + '.html')
            target = _coloured(target, source, ar) if src == 'coloured' else _move(target, source, src, ar)
            out[prefix + dst + '.html'] = target
        out.pop(prefix + GONE + '.html')
        for src in DROPPED:
            out.pop(prefix + src + '.html')
        for key in TITLES.keys() | H1.keys():
            out[prefix + key + '.html'] = _titles(out[prefix + key + '.html'], key, ar)
    for rel, html in out.items():
        html = _dedupe_related(relink(html), rel)
        dup = [i for i in _ids(html) if len(re.findall(rf'\bid="{re.escape(i)}"', html)) > 1]
        if dup:
            raise ValueError(f'merge: {rel}: duplicate ids {dup}')
        out[rel] = html
    return out


def stubs():
    """{rel path: html} small pages at the old addresses that forward to the new section."""
    out = {}
    for prefix, lang, ar in (('', 'en', 0), ('ar/', 'ar', 1)):
        dirs = ' dir="rtl"' if ar else ''
        moves = {src: f'{dst}.html#{anchor}' for src, (dst, anchor) in MOVED.items()}
        moves[GONE] = 'index.html'
        moves.update({src: f'{dst}.html' for src, dst in DROPPED.items()})
        for src, url in moves.items():
            out[prefix + src + '.html'] = (
                f'<!DOCTYPE html>\n<html lang="{lang}"{dirs}><head><meta charset="utf-8">'
                f'<meta name="viewport" content="width=device-width, initial-scale=1">'
                f'<title>Sight Savers Optics</title><meta name="robots" content="noindex">'
                f'<link rel="canonical" href="{url}"><meta http-equiv="refresh" content="0; url={url}">'
                f'<script>location.replace({url!r})</script></head>'
                f'<body><p><a href="{url}">{STUB_TEXT[ar]}</a></p></body></html>\n')
    return out


def fix_index(data):
    """search-index.json: results for removed pages open their new section."""
    def url(u):
        m = re.fullmatch(r'((?:ar/)?)(' + '|'.join(map(re.escape, MOVED)) + r')\.html(?:#.*)?', u or '')
        return f'{m.group(1)}{MOVED[m.group(2)][0]}.html#{MOVED[m.group(2)][1]}' if m else u
    dropped = re.compile(r'(?:ar/)?(?:' + '|'.join(map(re.escape, DROPPED)) + r')\.html(?:#.*)?')
    docs = [d for d in data['docs'] if not dropped.fullmatch(d.get('url') or '')]
    return {**data, 'docs': [{**d, 'url': url(d.get('url'))} if 'url' in d else d for d in docs]}
