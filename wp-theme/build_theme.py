"""Build the Sight Savers Optics WordPress theme from one of the static sites in this repo.

    python wp-theme/build_theme.py quiz              # source folder (quiz/, info/, oct17/ ...)
    python wp-theme/build_theme.py quiz --version 2.0.0

The PHP scaffold (functions.php, header/footer, inc/setup.php, front-page.php, index.php, 404.php)
is kept as it is in wp-theme/sight-savers-optics/. This script regenerates only:
  parts/{en,ar}/<page>.php   page bodies, with links and asset paths made WordPress-safe
  templates/{en,ar}-<page>.php
  inc/pages.php              per-page title, description, CSS/JS order, preloads
  assets/                    copied from <source>/assets, plus wp-shim.js
Hand edits to those files are overwritten: change the static site, then rebuild.
"""
import argparse
import os
import re
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
THEME = os.path.join(HERE, 'sight-savers-optics')
TPL_URI = "<?php echo esc_url( get_template_directory_uri() ); ?>"
SKIP_PAGES = {'hero-quiz', 'hero-image-quiz'}          # design experiments, not site pages
SKIP_ASSETS = re.compile(r'\.bak\.css$')
KEEP_ASSETS = {'wp-shim.js'}                            # theme-only files that survive an asset refresh
# Scripts that build asset URLs from 'assets/…': prefixed with the theme URL at runtime (window.SSO_A).
ASSET_STR = re.compile(r"""(["'`])assets/""")

TITLES = {  # WordPress page titles (menu/admin), by page key
    'index': 'Home', 'about': 'About us', 'book': 'Book an appointment', 'cart': 'Cart',
    'coloured': 'Coloured lenses', 'contact-lenses': 'Contact lenses', 'eye-tests': 'Eye tests',
    'eyewear': 'Frames & sunglasses', 'frame': 'Frame', 'keratoconus': 'Keratoconus',
    'lens-advisor': 'Lens advisor', 'lens': 'Lens', 'low-vision': 'Low vision',
    'myopia-control': 'Myopia control', 'ortho-k': 'Ortho-K', 'page': 'Information',
    'revitalvision': 'RevitalVision', 'scleral-lenses': 'Scleral lenses', 'search': 'Search',
    'shop': 'Shop', 'specialty': 'Specialist clinic', 'stores': 'Stores', 'vision-therapy': 'Vision therapy',
    'checkout': 'Checkout', 'account': 'Account', 'order-confirmation': 'Order confirmation',
}


def rd(p):
    with open(p, encoding='utf-8') as f:
        return f.read()


def wr(p, s):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'w', encoding='utf-8', newline='\n') as f:
        f.write(s)


def php_str(s):
    return "'" + s.replace('\\', '\\\\').replace("'", "\\'") + "'"


def php_val(v):
    if isinstance(v, bool):
        return 'true' if v else 'false'
    if isinstance(v, str):
        return php_str(v)
    if isinstance(v, list):
        return 'array(' + ', '.join(php_val(x) for x in v) + ')'
    if isinstance(v, dict):
        return 'array(' + ', '.join(php_str(k) + ' => ' + php_val(x) for k, x in v.items()) + ')'
    raise TypeError(type(v))


def source_pages(src):
    """(lang, key, file) for every page: x.html is en/x, ar.html is ar/index, ar/x.html is ar/x."""
    out = []
    for f in sorted(os.listdir(src)):
        if f.endswith('.html') and f[:-5] not in SKIP_PAGES:
            out.append(('ar', 'index', os.path.join(src, f)) if f == 'ar.html' else ('en', f[:-5], os.path.join(src, f)))
    ard = os.path.join(src, 'ar')
    if os.path.isdir(ard):
        for f in sorted(os.listdir(ard)):
            if f.endswith('.html') and f[:-5] not in SKIP_PAGES:
                out.append(('ar', f[:-5], os.path.join(ard, f)))
    return out


def strip_asset_query(u):
    return re.sub(r'\?v=\d+$', '', u)


def parse_head(html):
    head = html[:html.find('<body')]
    title = re.search(r'<title>(.*?)</title>', head, re.S).group(1)
    desc = re.search(r'<meta name="description" content="([^"]*)"', head)
    css = [strip_asset_query(u)[len('assets/'):] for u in re.findall(r'<link rel="stylesheet" href="([^"]+)"', head)]
    pre = [{'href': h[len('assets/'):], 'as': a, 'type': t}
           for h, a, t in re.findall(r'<link rel="preload" href="([^"]+)" as="([^"]+)" type="([^"]+)"', head)]
    icon = re.search(r'<link rel="icon" href="assets/([^"]+)"', head)
    head_js = ''.join(re.findall(r'<script>(.*?)</script>', head, re.S))
    return title, (desc.group(1) if desc else ''), css, pre, (icon.group(1) if icon else ''), head_js


def unescape_html(s):
    return s.replace('&amp;', '&').replace('&quot;', '"').replace('&#39;', "'").replace('&lt;', '<').replace('&gt;', '>')


def make_body(html, lang, have):
    """Page body without external scripts; site links -> sso_url(), assets -> theme URL."""
    m = re.search(r'<body([^>]*)>', html)
    body_class = re.search(r'class="([^"]*)"', m.group(1))
    body = html[m.end():html.rfind('</body>')]
    js = []

    def take_script(mm):
        attrs = mm.group(1)
        src = re.search(r'src="([^"]+)"', attrs)
        if not src:
            return mm.group(0)                      # inline scripts stay where they were
        js.append({'src': strip_asset_query(src.group(1))[len('assets/'):], 'defer': ' defer' in attrs})
        return ''
    body = re.sub(r'<script([^>]*)>(.*?)</script>\s*', take_script, body, flags=re.S)
    if '<?' in body:
        sys.exit('source page contains "<?", which PHP would execute')

    def link(mm):
        attr, url = mm.group(1), mm.group(2)
        lm = re.match(r'^(ar/|\.\./)?([a-z0-9-]+)\.html((?:\?[^#"]*)?(?:#[^"]*)?)$', url)
        if not lm:
            return mm.group(0)
        prefix, key, tail = lm.groups()
        tlang = 'ar' if prefix == 'ar/' else 'en' if prefix == '../' else lang
        if key == 'ar' and not prefix:
            key, tlang = 'index', 'ar'
        if (tlang, key) not in have:
            tlang = 'en' if ('en', key) in have else tlang
        if (tlang, key) not in have:
            print('  ! no page for link', url)
            return mm.group(0)
        args = [php_str(key), php_str(tlang)] + ([php_str(unescape_html(tail))] if tail else [])
        return f'{attr}="<?php echo esc_url( sso_url( {", ".join(args)} ) ); ?>"'
    body = re.sub(r'\b(href|action)="([^"]*)"', link, body)
    body = re.sub(r'(?<![\w/.-])assets/', TPL_URI + '/assets/', body)
    return (body_class.group(1).strip() if body_class else ''), body, js


def patch_js(adir):
    """Asset paths built in JS ('assets/img/…') would resolve against /lens/ etc. in WordPress."""
    for f in os.listdir(adir):
        if not f.endswith('.js') or f in KEEP_ASSETS:
            continue
        p = os.path.join(adir, f)
        s = o = rd(p)
        s = ASSET_STR.sub(lambda m: "`${window.SSO_A||''}assets/" if m.group(1) == '`' else "(window.SSO_A||'')+" + m.group(1) + 'assets/', s)
        # search-index.json keeps 'assets/…' image paths: resolve them when the index is prepared
        # (after the substitution above, so this literal is not prefixed itself)
        s = s.replace("function prep(d){", "function prep(d){if(d.image&&d.image.slice(0,7)==='assets/')d.image=(window.SSO_A||'')+d.image;", 1)
        if s != o:
            wr(p, s)
            print('  patched asset paths in', f)


def copy_assets(src):
    adir = os.path.join(THEME, 'assets')
    keep = {k: rd(os.path.join(adir, k)) for k in KEEP_ASSETS if os.path.exists(os.path.join(adir, k))}
    if os.path.isdir(adir):
        shutil.rmtree(adir)
    shutil.copytree(os.path.join(src, 'assets'), adir, ignore=lambda d, fs: [f for f in fs if SKIP_ASSETS.search(f)])
    for k, v in keep.items():
        wr(os.path.join(adir, k), v)
    patch_js(adir)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('source', help='static site folder in the repo, e.g. quiz')
    ap.add_argument('--version', default=None)
    a = ap.parse_args()
    src = os.path.join(REPO, a.source)
    pages = source_pages(src)
    have = {(l, k) for l, k, _ in pages}
    for sub in ('parts/en', 'parts/ar', 'templates'):
        d = os.path.join(THEME, sub)
        if os.path.isdir(d):
            shutil.rmtree(d)
    data = {}
    for lang, key, f in pages:
        html = rd(f)
        title, desc, css, pre, icon, head_js = parse_head(html)
        body_class, body, js = make_body(html, lang, have)
        hdr = " 'ar' " if lang == 'ar' else ''
        wr(os.path.join(THEME, 'parts', lang, key + '.php'), "<?php defined( 'ABSPATH' ) || exit; ?>\n" + body.strip() + '\n')
        name = TITLES.get(key, key.replace('-', ' ').capitalize())
        wr(os.path.join(THEME, 'templates', f'{lang}-{key}.php'),
           "<?php\ndefined( 'ABSPATH' ) || exit;\n/**\n"
           f" * Template Name: Sight Savers – {name} ({lang.upper()})\n"
           f" * Generated by wp-theme/build_theme.py from {a.source}/ (page: {lang}/{key}). Do not edit.\n */\n"
           f"sso_set_page( '{key}', '{lang}' );\nget_header({hdr});\n"
           f"require get_template_directory() . '/parts/{lang}/{key}.php';\nget_footer({hdr});\n")
        data[f'{lang}/{key}'] = {
            'lang': lang, 'dir': 'rtl' if lang == 'ar' else 'ltr', 'theme': 'p2', 'title': unescape_html(title),
            'page_title': name if lang == 'en' else unescape_html(title.split(' · ')[0]), 'desc': unescape_html(desc),
            'body_class': (body_class + (' ar' if lang == 'ar' and 'ar' not in body_class.split() else '')).strip(),
            'css': css, 'js': js, 'preload': pre, 'icon': icon, 'head_js': head_js, 'foot_js': [],
        }
    lines = ["<?php", "defined( 'ABSPATH' ) || exit;",
             f"// Generated by wp-theme/build_theme.py from {a.source}/. Do not edit.", "return array("]
    for k, v in data.items():
        lines.append(f"\t{php_str(k)} => {php_val(v)},")
    lines.append(");")
    wr(os.path.join(THEME, 'inc', 'pages.php'), '\n'.join(lines) + '\n')
    copy_assets(src)
    if a.version:
        st = os.path.join(THEME, 'style.css')
        wr(st, re.sub(r'Version: [\d.]+', 'Version: ' + a.version, rd(st)))
    print(f'built {len(data)} pages from {a.source}/ ->', THEME)


if __name__ == '__main__':
    main()
