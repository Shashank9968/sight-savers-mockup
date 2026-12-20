"""Make the generated theme editable from wp-admin > Sight Savers Content.

Run after build_wp.py (and before prune.py):  python -X utf8 editable.py <theme dir> [--old <v2.1.3 content-defaults.php>]

What it does, for every parts/{en,ar}/<key>.php:
  * each run of text (text plus inline tags such as <b>, <em>, <span>) becomes  <?php sso_t( 'group', N, 'en' ); ?>
  * each theme photo becomes an sso_img() choice (with the original <img>/<picture> as the fallback) and its alt text
    becomes <?php sso_alt( 'group', N, 'en' ); ?>
English and Arabic slots of the same page are paired by their position in the page structure, so one admin row holds
both languages. Header, menus and footer (outside <main>) are the same on every page: they go to one 'site' group.
The original bytes of every slot are written to inc/content/<group>.php, so with nothing saved each slot prints exactly
what the page printed before (render.py checks this).
Phone numbers, WhatsApp, email and map links are not slots: inc/content.php swaps them on the whole page output.
"""
import argparse, difflib, hashlib, html, json, os, re, sys

PH_RE = re.compile(r'<\?php.*?\?>', re.S)
TAG_RE = re.compile(r'<!--.*?-->|<(/?)([a-zA-Z][\w-]*)((?:[^>"\']|"[^"]*"|\'[^\']*\')*)>', re.S)
VOID = {'img', 'br', 'hr', 'input', 'source', 'meta', 'link', 'wbr', 'area', 'col', 'embed', 'track', 'param', 'base'}
RAW = {'script', 'style'}
SKIP = {'script', 'style', 'svg', 'template', 'noscript', 'select', 'option', 'textarea', 'iframe', 'head', 'math'}
INLINE = {'b', 'strong', 'em', 'i', 'span', 'br', 'small', 'sup', 'sub', 'abbr', 'mark', 'u', 's', 'bdi', 'bdo', 'q', 'cite', 'time', 'wbr'}
LETTER = re.compile(r'[^\W_]', re.U)
LABEL = {'h1': 'Main heading', 'h2': 'Heading', 'h3': 'Sub-heading', 'h4': 'Sub-heading', 'h5': 'Sub-heading', 'h6': 'Sub-heading',
         'p': 'Text', 'li': 'List item', 'summary': 'Question', 'figcaption': 'Caption', 'label': 'Form label', 'legend': 'Form label',
         'td': 'Table cell', 'th': 'Table heading', 'dt': 'Term', 'dd': 'Description', 'blockquote': 'Quote', 'button': 'Button label',
         'caption': 'Table caption'}
SMALL = re.compile(r'(?:^|[\s_-])(?:eb|eyebrow|kicker|tag|chip|pill|badge|label|lbl|kick|over)(?:$|[\s_-])')
BTN = re.compile(r'(?:^|\s)(?:btn|button|cta)\S*')


class El:
    __slots__ = ('tag', 'attrs', 's0', 's1', 'e0', 'e1', 'kids', 'parent')

    def __init__(self, tag, attrs, s0, s1, parent):
        self.tag, self.attrs, self.s0, self.s1, self.parent = tag, attrs, s0, s1, parent
        self.e0 = self.e1 = None
        self.kids = []  # El or (start, end) text ranges or ('c', start, end) comments


def protect(src):
    """Replace PHP blocks by private-use markers (no < or > inside) so the HTML can be tokenised."""
    php = []

    def sub(m):
        php.append(m.group(0))
        return '%d' % (len(php) - 1)
    return PH_RE.sub(sub, src), php


def parse(s):
    root = El('#root', '', 0, 0, None)
    cur, pos = root, 0
    while True:
        m = TAG_RE.search(s, pos)
        if not m:
            break
        if m.start() > pos:
            cur.kids.append((pos, m.start()))
        pos = m.end()
        if m.group(0).startswith('<!--'):
            cur.kids.append(('c', m.start(), m.end()))
            continue
        close, tag, attrs = m.group(1), m.group(2).lower(), m.group(3)
        if close:
            n = cur
            while n is not root and n.tag != tag:
                n = n.parent
            if n is root:
                continue  # stray close tag
            while cur is not n:  # implicitly closed children
                cur.e0 = cur.e1 = m.start()
                cur = cur.parent
            n.e0, n.e1 = m.start(), m.end()
            cur = n.parent
            continue
        el = El(tag, attrs, m.start(), m.end(), cur)
        cur.kids.append(el)
        if tag in VOID or attrs.rstrip().endswith('/'):
            el.e0 = el.e1 = m.end()
            continue
        if tag in RAW:
            end = re.compile(r'</%s\s*>' % tag, re.I).search(s, m.end())
            el.e0, el.e1 = end.start(), end.end()
            pos = end.end()
            continue
        cur = el
    if pos < len(s):
        cur.kids.append((pos, len(s)))
    while cur is not root:
        cur.e0 = cur.e1 = len(s)
        cur = cur.parent
    return root


def cls(el):
    m = re.search(r'\bclass\s*=\s*"([^"]*)"', el.attrs)
    return m.group(1) if m else ''


def inline_only(el, s):
    """True when el is an inline tag holding only text and inline tags, with no PHP anywhere."""
    if el.tag not in INLINE or '' in el.attrs:
        return False
    for k in el.kids:
        if isinstance(k, El):
            if not inline_only(k, s):
                return False
        elif k[0] == 'c':
            return False
        elif '' in s[k[0]:k[1]]:
            return False
    return True


def text_of(s, a, b):
    t = re.sub(r'<[^>]*>', '', s[a:b])
    return html.unescape(t)


class Page:
    def __init__(self, src):
        self.src = src
        self.s, self.php = protect(src)
        self.root = parse(self.s)
        self.slots = []  # dicts: kind t|i, a, b (text range) / el (image), path, ctx, label, section, text

    def walk(self):
        self.section = 'Top of page'
        self._walk(self.root, (), 'other')
        return self.slots

    def _region(self, el, region):
        if el.tag == 'main':
            return 'main'
        if region == 'other' and el.tag == 'header':
            return 'header'
        if region == 'other' and el.tag == 'footer':
            return 'footer'
        return region

    def _walk(self, el, path, region):
        s = self.s
        run = []

        def flush():
            if not run:
                return
            label = self.label(el)
            items = [x for x in run if not (isinstance(x, tuple) and not s[x[0]:x[1]].strip())]
            if len(items) == 1 and isinstance(items[0], El) and items[0].kids and items[0].tag != 'br':
                # one inline element holds all the text (e.g. <span class="eyebrow">…</span>): edit its inside only
                w = items[0]
                while True:
                    if SMALL.search(cls(w)):
                        label = 'Small label'
                    inner = [x for x in w.kids if not (isinstance(x, tuple) and not s[x[0]:x[1]].strip())]
                    if len(inner) == 1 and isinstance(inner[0], El) and inner[0].kids:
                        w = inner[0]
                        continue
                    break
                a0, b1 = w.s1, w.e0
            else:
                a, b = run[0], run[-1]
                a0 = a[0] if isinstance(a, tuple) else a.s0
                b1 = b[1] if isinstance(b, tuple) else b.e1
            raw = s[a0:b1]
            lead = len(raw) - len(raw.lstrip())
            trail = len(raw) - len(raw.rstrip())
            a0, b1 = a0 + lead, b1 - trail
            txt = text_of(s, a0, b1).strip()
            if a0 < b1 and LETTER.search(txt):
                self.slots.append({'k': 't', 'a': a0, 'b': b1, 'path': path, 'region': region,
                                   'label': label, 'section': self.sec(region), 'text': txt})
            run.clear()

        for k in el.kids:
            if isinstance(k, El):
                if k.tag in SKIP:
                    flush()
                    continue
                if inline_only(k, s):
                    run.append(k)
                    continue
                flush()
                if k.tag == 'img':
                    self.image(k, path, region)
                    continue
                if k.tag == 'picture':
                    img = next((x for x in k.kids if isinstance(x, El) and x.tag == 'img'), None)
                    if img is not None:
                        self.image(img, path, region, wrap=k)
                    continue
                if k.tag in ('h1', 'h2') and region == 'main':
                    t = text_of(s, k.s1, k.e0).strip()
                    if t and k.tag == 'h2':
                        self.section = re.sub(r'\s+', ' ', t)[:80]
                    elif k.tag == 'h1':
                        self.section = 'Top of page'
                self._walk(k, path + ((k.tag, cls(k)),), self._region(k, region))
            elif k[0] == 'c':
                flush()
            else:
                seg = s[k[0]:k[1]]
                if '' in seg:  # PHP inside text: split around it
                    parts = re.split(r'(\d+)', seg)
                    off = k[0]
                    for p in parts:
                        if p.startswith(''):
                            flush()
                        elif p:
                            run.append((off, off + len(p)))
                        off += len(p)
                else:
                    run.append(k)
        flush()

    def sec(self, region):
        return {'header': 'Header and menus', 'footer': 'Footer', 'other': 'Pop-ups and chat'}.get(region, self.section)

    def label(self, el):
        c = cls(el)
        if el.tag == 'a':
            return 'Button label' if BTN.search(c) else 'Link text'
        if el.tag in LABEL:
            return LABEL[el.tag]
        if SMALL.search(c):
            return 'Small label'
        return 'Text'

    def image(self, img, path, region, wrap=None):
        a = img.attrs
        m = re.search(r'\ssrc\s*=\s*"(\d+)/assets/([^"]+)"', a)
        if not m or 'get_template_directory_uri' not in self.php[int(m.group(1))]:
            return
        alt = re.search(r'\salt\s*=\s*"([^"]*)"', a)
        self.slots.append({'k': 'i', 'el': img, 'wrap': wrap, 'src': 'assets/' + m.group(2), 'alt': alt.group(1) if alt else None,
                           'path': path, 'region': region, 'label': 'Photo', 'section': self.sec(region), 'text': ''})

    def sig(self, sl, chrome=False):
        if chrome:
            base = tuple(t for t, _ in sl['path'])
        else:
            base = sl['path']
        return (sl['k'], sl['label'], base, sl.get('src', ''))


def php_str(v):
    return "'" + v.replace('\\', '\\\\').replace("'", "\\'") + "'"


def group_of(key):
    return key.replace('/', '-')


def group_title(key, title):
    name = re.split(r'\s+[·|–—-]\s+', title)[0].strip() if title else key
    if key == 'index':
        return 'Home page'
    if key == 'stores':
        return 'Stores & contact'
    if key.startswith('stores/'):
        return 'Store: ' + name
    if key.startswith('tools/'):
        return 'Tool: ' + name
    return 'Page: ' + name


def rewrite(page, ids, g, lang):
    """Return the part source with slots replaced. ids: slot index -> (group, row id)."""
    s, php = page.s, page.php
    edits = []
    for i, sl in enumerate(page.slots):
        if i not in ids:
            continue
        grp, rid = ids[i]
        call = "sso_t( '%s', %d, '%s' )" % (grp, rid, lang)
        if sl['k'] == 't':
            edits.append((sl['a'], sl['b'], '<?php %s; ?>' % call))
            continue
        img = sl['el']
        attrs = img.attrs
        if sl['alt'] is not None:
            attrs = re.sub(r'(\salt\s*=\s*")[^"]*(")', lambda m: m.group(1) + "<?php sso_alt( '%s', %d, '%s' ); ?>" % (grp, rid, lang) + m.group(2), attrs, count=1)
        # the original element, with the alt slot
        w = sl['wrap'] or img
        orig = s[w.s0:img.s0] + '<img' + attrs + '>' + s[img.s1:w.e1]
        bare = re.sub(r'\s(?:src|srcset|sizes)\s*=\s*"[^"]*"', '', attrs).rstrip().rstrip('/')
        repl = ("<?php $sso_im = sso_img( '%s', %d ); if ( $sso_im ) : ?><img%s <?php echo $sso_im; ?>><?php else : ?>%s<?php endif; ?>"
                % (grp, rid, bare, orig))
        edits.append((w.s0, w.e1, repl))
    out, pos = [], 0
    for a, b, r in sorted(edits):
        assert a >= pos, 'overlapping slots'
        out.append(s[pos:a])
        out.append(r)
        pos = b
    out.append(s[pos:])
    res = ''.join(out)
    return re.sub(r'(\d+)', lambda m: php[int(m.group(1))], res)


def raw_of(page, sl):
    """Original bytes of a slot (PHP markers restored; text slots never hold PHP)."""
    if sl['k'] == 't':
        v = page.s[sl['a']:sl['b']]
    else:
        v = sl['alt'] if sl['alt'] is not None else None
    if v is not None:
        assert '' not in v, v
    return v


def align(en, ar, chrome=False):
    a = [en.sig(x, chrome) for x in en.slots]
    b = [ar.sig(x, chrome) for x in ar.slots]
    pairs = []
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if op == 'equal':
            pairs += [(i1 + k, j1 + k) for k in range(i2 - i1)]
        else:
            pairs += [(i, None) for i in range(i1, i2)] + [(None, j) for j in range(j1, j2)]
    return pairs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('theme')
    ap.add_argument('--pages', help='pages.json from build_wp.py (titles)')
    ap.add_argument('--old', help='v2.1.3 inc/content-defaults.php, to carry over edits saved by the old editor')
    a = ap.parse_args()
    T = a.theme
    titles = {}
    if a.pages:
        for k, p in json.load(open(a.pages, encoding='utf-8'))['pages'].items():
            if k.startswith('en/'):
                titles[k[3:]] = p['title']
    keys = []
    for root, _, fs in os.walk(os.path.join(T, 'parts', 'en')):
        for f in fs:
            if f.endswith('.php'):
                keys.append(os.path.relpath(os.path.join(root, f), os.path.join(T, 'parts', 'en'))[:-4].replace(os.sep, '/'))
    order = ['stores', 'index'] + sorted(k for k in keys if k not in ('stores', 'index'))
    order = [k for k in order if k in keys]
    pages = {}
    for k in order:
        for lang in ('en', 'ar'):
            p = os.path.join(T, 'parts', lang, k + '.php')
            if os.path.exists(p):
                src = open(p, encoding='utf-8').read()
                head, body = src.split('?>\n', 1)
                pg = Page(body)
                pg.walk()
                pg.head = head + '?>\n'
                pages[(k, lang)] = pg

    groups = {'site': {'title': 'Header, menus & footer (every page)', 'rows': {}}}
    for k in order:
        groups[group_of(k)] = {'title': group_title(k, titles.get(k, '')), 'rows': {}}
    ids = {kl: {} for kl in pages}

    def add_row(g, sl_en, pe, sl_ar, pa):
        rows = groups[g]['rows']
        rid = len(rows)
        base = sl_en or sl_ar
        r = {'k': base['k'], 's': base['section'] if sl_en else '(Arabic page) ' + base['section'], 'l': base['label']}
        if base['k'] == 'i':
            r['src'] = base['src']
        if sl_en is not None:
            v = raw_of(pe, sl_en)
            if v is not None and (base['k'] == 't' or v != ''):
                r['en'] = v
        if sl_ar is not None:
            v = raw_of(pa, sl_ar)
            if v is not None and (base['k'] == 't' or v != ''):
                r['ar'] = v
        rows[rid] = r
        return rid

    # 1. site chrome from the home page
    site_key = {}  # ('en'|'ar', chrome sig, text, occurrence) -> row id
    en, ar = pages[('index', 'en')], pages[('index', 'ar')]

    def occ_keys(pg, lang):
        seen, out = {}, {}
        for i, sl in enumerate(pg.slots):
            if sl['region'] == 'main':
                continue
            base = (lang, pg.sig(sl, True), raw_of(pg, sl), sl.get('src', ''))  # exact bytes: same text can differ in markup
            n = seen.get(base, 0)
            seen[base] = n + 1
            out[i] = base + (n,)
        return out
    ken, kar = occ_keys(en, 'en'), occ_keys(ar, 'ar')
    for i, j in align(en, ar, chrome=True):
        ci, cj = i is not None and i in ken, j is not None and j in kar
        if ci and cj:
            rid = add_row('site', en.slots[i], en, ar.slots[j], ar)
            site_key[ken[i]] = rid
            site_key[kar[j]] = rid
        elif ci and j is None:  # chrome text only the English pages have (Arabic markup differs there)
            site_key[ken[i]] = add_row('site', en.slots[i], en, None, ar)
        elif cj and i is None:
            site_key[kar[j]] = add_row('site', None, en, ar.slots[j], ar)

    # 2. every page: chrome slots matching the home page's go to 'site'; the rest to the page's own group
    for k in order:
        g = group_of(k)
        pe, pa = pages.get((k, 'en')), pages.get((k, 'ar'))
        ke = occ_keys(pe, 'en') if pe else {}
        ka = occ_keys(pa, 'ar') if pa else {}
        if pe and pa:
            pairs = align(pe, pa)
        elif pe:
            pairs = [(i, None) for i in range(len(pe.slots))]
        else:
            pairs = [(None, j) for j in range(len(pa.slots))]
        for i, j in pairs:
            se = site_key.get(ke.get(i)) if i is not None else None
            sa = site_key.get(ka.get(j)) if j is not None else None
            if i is not None and j is not None and se is not None and se == sa:
                ids[(k, 'en')][i] = ('site', se)
                ids[(k, 'ar')][j] = ('site', se)
                continue
            if i is not None and j is None and se is not None:
                ids[(k, 'en')][i] = ('site', se)
                continue
            if j is not None and i is None and sa is not None:
                ids[(k, 'ar')][j] = ('site', sa)
                continue
            rid = add_row(g, pe.slots[i] if i is not None else None, pe, pa.slots[j] if j is not None else None, pa)
            if i is not None:
                ids[(k, 'en')][i] = (g, rid)
            if j is not None:
                ids[(k, 'ar')][j] = (g, rid)

    # 3. write the parts
    for (k, lang), pg in pages.items():
        out = pg.head + rewrite(pg, ids[(k, lang)], group_of(k), lang)
        open(os.path.join(T, 'parts', lang, k + '.php'), 'w', encoding='utf-8', newline='\n').write(out)

    # 4. defaults: index file + one rows file per group
    cdir = os.path.join(T, 'inc', 'content')
    os.makedirs(cdir, exist_ok=True)
    for f in os.listdir(cdir):
        os.remove(os.path.join(cdir, f))
    contact = [
        ('wa', 'WhatsApp number (every WhatsApp button); also the Al Karama mobile', '+971 56 710 3775'),
        ('email', 'Email address', 'info@sightsaversoptics.ae'),
        ('karama_tel', 'Al Karama landline', '+971 4 396 6633'),
        ('burjuman_tel', 'BurJuman landline', '+971 4 264 3777'),
        ('burjuman_mob', 'BurJuman mobile / WhatsApp', '+971 50 710 3674'),
        ('dip_tel', 'Dubai Investment Park landline', '+971 4 320 5924'),
        ('dip_mob', 'Dubai Investment Park mobile / WhatsApp', '+971 50 147 2852'),
        ('karama_map', 'Al Karama map link (Directions)', 'https://www.google.com/maps/search/?api=1&query=Sight+Savers+Optics+Al+Karama+Dubai'),
        ('burjuman_map', 'BurJuman map link (Directions)', 'https://www.google.com/maps/search/?api=1&query=Sight+Savers+Optics+BurJuman+Dubai'),
        ('dip_map', 'Dubai Investment Park map link (Directions)', 'https://www.google.com/maps/search/?api=1&query=Sight+Savers+Optics+Dubai+Investment+Park+Dubai'),
    ]
    allsrc = ''.join(p.src for p in pages.values())
    for key, _, v in contact:
        if v not in allsrc and v.replace('&', '&amp;') not in allsrc:
            sys.exit('contact value not found in the pages: ' + v)
    L = ["<?php", "defined( 'ABSPATH' ) || exit;",
         "// Generated by editable.py. Do not edit. contact: key => (label, original value). groups: group => title (rows in inc/content/<group>.php).",
         "return array(", "\t'contact' => array("]
    L += ["\t\t%s => array( %s, %s )," % (php_str(k), php_str(l), php_str(v)) for k, l, v in contact]
    L += ["\t),", "\t'groups'  => array("]
    L += ["\t\t%s => %s," % (php_str(g), php_str(d['title'])) for g, d in groups.items() if d['rows']]
    L += ["\t),", ");", ""]
    open(os.path.join(T, 'inc', 'content-defaults.php'), 'w', encoding='utf-8', newline='\n').write('\n'.join(L))
    total = 0
    for g, d in groups.items():
        if not d['rows']:
            continue
        R = ["<?php", "defined( 'ABSPATH' ) || exit;",
             "// Generated by editable.py. Do not edit. Original content of '%s': id => k (t text | i photo), s section, l label, en/ar original HTML (alt text for photos), src photo." % g,
             "return array("]
        for rid, r in d['rows'].items():
            R.append("\t%d => array( %s )," % (rid, ', '.join('%s => %s' % (php_str(f), php_str(v)) for f, v in r.items())))
        R += [");", ""]
        open(os.path.join(cdir, g + '.php'), 'w', encoding='utf-8', newline='\n').write('\n'.join(R))
        total += len(d['rows'])
    json.dump({'contact': {k: v for k, _, v in contact}, 'groups': {g: d for g, d in groups.items() if d['rows']}},
              open(os.path.join(os.path.dirname(os.path.abspath(T)), 'content.json'), 'w', encoding='utf-8'), ensure_ascii=False)

    # 5. carry-over map for edits saved by the v2.1.3 editor (option 'sso_content')
    if a.old:
        write_migration(a.old, groups, T)
    print('slots: %d rows in %d groups' % (total, sum(1 for d in groups.values() if d['rows'])))
    for g, d in groups.items():
        rows = d['rows'].values()
        print('  %-28s %4d rows  (%d photos, %d EN only, %d AR only)' % (
            g, len(d['rows']), sum(r['k'] == 'i' for r in rows),
            sum(r['k'] == 't' and 'ar' not in r for r in rows), sum(r['k'] == 't' and 'en' not in r for r in rows)))


def read_old(path):
    """Parse the v2.1.3 content-defaults.php (PHP array of single-quoted strings) without PHP."""
    s = open(path, encoding='utf-8').read()
    out = {}
    gpos = [(m.group(1), m.start()) for m in re.finditer(r"\n\t\t'([a-z0-9-]+)' => array\(\n\t\t\t'title'", s)]
    for n, (g, p) in enumerate(gpos):
        end = gpos[n + 1][1] if n + 1 < len(gpos) else len(s)
        for m in re.finditer(r"\n\t\t\t\t(\d+) => array\( (.*?) \),(?=\n)", s[p:end]):
            r = {}
            for f in re.finditer(r"'(\w+)' => '((?:[^'\\]|\\.)*)'", m.group(2)):
                r[f.group(1)] = re.sub(r"\\(['\\])", r'\1', f.group(2))
            out.setdefault(g, {})[int(m.group(1))] = r
    return out


def write_migration(old_path, groups, T):
    """inc/content-migrate.php: old 'group|id' => array( new group, new id ). Matched on the original text (or photo),
    the n-th occurrence of the same text in the same group, first in the same group, then anywhere."""
    old = read_old(old_path)

    def fp(r):
        return (r['k'], r.get('en', ''), r.get('ar', ''), r.get('src', '') if r['k'] == 'i' else '')
    index = {}
    for g, d in groups.items():
        for rid, r in d['rows'].items():
            index.setdefault(fp(r), []).append((g, rid))
    rel = {'stores': ['stores', 'stores-karama', 'stores-burjuman', 'stores-dip'], 'site': ['site']}
    M, hit, miss = {}, 0, 0
    for g, rows in old.items():
        seen = {}
        for oid, r in rows.items():
            f = fp(r)
            n = seen.get(f, 0)
            seen[f] = n + 1
            cands = index.get(f, [])
            pref = rel.get(g, [g])
            same = [c for c in cands if c[0] in pref]
            pick = same[n] if n < len(same) else (same[0] if same else (cands[0] if cands else None))
            if pick:
                M['%s|%d' % (g, oid)] = pick
                hit += 1
            else:
                miss += 1
    L = ["<?php", "defined( 'ABSPATH' ) || exit;",
         "// Generated by editable.py. Rows of the v2.1.3 editor whose original text is still on the site: 'old group|id' => array( group, id ).",
         "return array("]
    L += ["\t%s => array( %s, %d )," % (php_str(k), php_str(v[0]), v[1]) for k, v in M.items()]
    L += [");", ""]
    open(os.path.join(T, 'inc', 'content-migrate.php'), 'w', encoding='utf-8', newline='\n').write('\n'.join(L))
    print('v2.1.3 rows still matching: %d, gone: %d' % (hit, miss))


if __name__ == '__main__':
    main()
