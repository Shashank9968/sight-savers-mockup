"""Build launch files for the Sight Savers site.

Usage: python launch_kit.py SITE_DIR OLD_URLS_TXT [--github-pages]
  SITE_DIR        the folder that becomes the web root (a copy of the repo's clinic/ folder,
                  after set_domain.py has been run on it)
  OLD_URLS_TXT    list of old WordPress URLs (one per line) to redirect
  --github-pages  also write small forwarding pages for the main old addresses
                  (GitHub Pages cannot read .htaccess)

Writes into SITE_DIR: sitemap.xml, robots.txt, llms.txt, .htaccess, redirects.csv
"""
import glob
import html
import os
import re
import sys
from datetime import date

DOMAIN = 'https://sightsaversoptics.ae'
BASE = DOMAIN + '/'
TODAY = date.today().isoformat()

# Old WordPress pages -> new pages (paths relative to the web root)
PAGE_MAP = {
    '/': None,  # same address, no redirect needed
    '/about-us/': '/about.html', '/about-us-2/': '/about.html', '/about-us-3/': '/about.html',
    '/about-us-4/': '/about.html', '/about-me-2/': '/about.html', '/about-factory/': '/about.html',
    '/contact-us/': '/stores.html',
    '/low-vision-aids/': '/low-vision.html', '/ocutech-2/': '/low-vision.html',
    '/rta-eye-test/': '/eye-tests.html', '/potec/': '/eye-tests.html',
    '/eaglet/': '/keratoconus.html', '/eyepal/': '/keratoconus.html',
    '/speciality-contact-lenses/': '/keratoconus.html',
    '/safety-glasses/': '/eyewear.html',
    '/product-category/colored-lenses/': '/contact-lenses.html',
    '/product-category/colored-lenses/alcon/': '/contact-lenses.html',
    '/product-category/colored-lenses/rosa-belle/': '/contact-lenses.html',
    '/product-category/colored-lenses/sama-lenses/': '/contact-lenses.html',
    '/product-category/contact-lenses/': '/contact-lenses.html',
    '/product-category/solutions/': '/contact-lenses.html',
    '/product-category/frames/': '/eyewear.html',
    '/product-category/sunglasses/': '/eyewear.html',
    '/shop/': '/eyewear.html', '/products/': '/eyewear.html',
    '/cart/': '/', '/checkout/': '/', '/my-account/': '/', '/wishlist/': '/', '/compare/': '/',
    '/privacy-policy/': '/privacy.html',
}
# Old online-shop policy pages: the shop is closed, so they go to the home page.
POLICY_PAGES = ['/terms-conditions/', '/delivery-policy/', '/return-refund-policy/']
# Leftover theme demo content (cameras, laptops...) - tell search engines it is gone.
GONE_PATTERNS = [r'^/category/', r'^/tag/', r'^/woodmart_slider/', r'^/author/', r'^/blog/?$',
                 r'^/sample-page/?$', r'^/3-minimalist-desk-setups/?$', r'^/best-gaming-laptop-models/?$',
                 r'^/cameras-for-street-photography/?$', r'^/how-to-choose-a-hi-fi-stereo-system/?$',
                 r'^/logitech-pop-keys/?$']
LENS_WORDS = ('lens', 'acuvue', 'biofinity', 'air-optix', 'airoptix', 'dailies', 'sama', 'rosa-belle',
              'colors', 'colour', 'freshlook', 'biotrue', 'bio-true', 'solution', 'renu', 'opti-free',
              'optifree', 'precision', 'avaira', 'clariti', 'clarity', 'proclear', 'menicare', 'myday', 'total',
              '1-day', 'day-', 'biomedics', 'toric', 'multifocal', 'monthly', 'soflens', 'purevision',
              'oasys', 'moist', 'focus', 'expressions', 'eyepal')


def read(path):
    with open(path, encoding='utf-8') as f:
        return f.read()


def pages(site):
    """Indexable pages: (relative path, canonical URL, alternates dict)."""
    out = []
    for path in sorted(glob.glob(os.path.join(site, '**', '*.html'), recursive=True)):
        rel = os.path.relpath(path, site).replace('\\', '/')
        s = read(path)
        if 'http-equiv="refresh"' in s or re.search(r'<meta name="robots" content="[^"]*noindex', s):
            continue
        canon = re.search(r'<link rel="canonical" href="([^"]+)"', s)
        if not canon:
            raise SystemExit(f'No canonical in {rel}')
        alts = dict(re.findall(r'<link rel="alternate" hreflang="([^"]+)" href="([^"]+)"', s))
        title = html.unescape(re.search(r'<title>(.*?)</title>', s, re.S).group(1)).strip()
        desc = re.search(r'<meta name="description" content="([^"]*)"', s)
        out.append({'rel': rel, 'url': canon.group(1), 'alts': alts, 'title': title,
                    'desc': html.unescape(desc.group(1)) if desc else ''})
    for p in out:
        if not p['url'].startswith(BASE):
            raise SystemExit(f"Canonical not on {BASE}: {p['rel']} -> {p['url']}")
    return out


def sitemap(pgs):
    rows = ['<?xml version="1.0" encoding="UTF-8"?>',
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
            'xmlns:xhtml="http://www.w3.org/1999/xhtml">']
    for p in pgs:
        prio = '1.0' if p['rel'] in ('index.html', 'ar/index.html') else '0.8'
        rows.append(f"  <url><loc>{p['url']}</loc><lastmod>{TODAY}</lastmod><priority>{prio}</priority>")
        for lang, href in sorted(p['alts'].items()):
            rows.append(f'    <xhtml:link rel="alternate" hreflang="{lang}" href="{href}"/>')
        rows.append('  </url>')
    rows.append('</urlset>')
    return '\n'.join(rows) + '\n'


def robots():
    return ('User-agent: *\nAllow: /\n\n'
            f'Sitemap: {DOMAIN}/sitemap.xml\n')


def llms(pgs):
    by = {p['rel']: p for p in pgs}

    def line(rel):
        p = by[rel]
        name = p['title'].split(' | ')[0]
        return f"- [{name}]({p['url']}): {p['desc']}"

    groups = [
        ('Stores', ['stores.html', 'stores/karama.html', 'stores/burjuman.html', 'stores/dip.html', 'book.html']),
        ('Eye tests and eyewear', ['eye-tests.html', 'contact-lenses.html', 'eyewear.html', 'ophthalmic-lenses.html']),
        ('Vision care', ['specialty.html', 'keratoconus.html', 'myopia-control.html', 'low-vision.html',
                         'vision-therapy.html']),
        ('Tools', ['tools/next-eye-test.html', 'tools/myopia-habits-quiz.html', 'tools/lens-options-advisor.html']),
        ('About', ['about.html']),
    ]
    home = by['index.html']
    out = ['# Sight Savers Optics', '',
           f"> {home['desc']}", '',
           'Sight Savers Optics is an optician in Dubai, founded in 2000, with three stores: '
           'Al Karama, BurJuman and Dubai Investment Park. The RTA driving licence eye test is '
           'available at all three stores. The site is in English and Arabic.', '']
    for head, rels in groups:
        out.append(f'## {head}')
        out += [line(r) for r in rels if r in by]
        out.append('')
    out.append('## Arabic')
    out.append(f"- [الصفحة الرئيسية بالعربية]({by['ar/index.html']['url']})")
    out.append('')
    return '\n'.join(out)


def redirect_target(path):
    if path in PAGE_MAP:
        return PAGE_MAP[path]
    if path in POLICY_PAGES:
        return '/'
    if path.startswith('/product/'):
        slug = path[len('/product/'):].strip('/').lower()
        return '/contact-lenses.html' if any(w in slug for w in LENS_WORDS) else '/eyewear.html'
    if any(re.search(p, path) for p in GONE_PATTERNS):
        return 'GONE'
    return '/'


def htaccess(old_urls):
    lines = ['# Sight Savers Optics - Apache settings for the static site',
             '# Generated by launch_kit.py. Old WordPress addresses redirect to the matching new page.',
             '', 'Options -Indexes', 'DirectoryIndex index.html', '',
             '<IfModule mod_rewrite.c>', 'RewriteEngine On',
             '# Always use https and the address without www',
             'RewriteCond %{HTTPS} off [OR]', 'RewriteCond %{HTTP_HOST} ^www\\. [NC]',
             'RewriteRule ^ https://sightsaversoptics.ae%{REQUEST_URI} [L,R=301]',
             '# /index.html -> / (one address for the home pages)',
             'RewriteRule ^index\\.html$ / [L,R=301]',
             'RewriteRule ^ar/index\\.html$ /ar/ [L,R=301]',
             '</IfModule>', '']
    rows = ['old_url,new_url,status']
    redirects, gone = [], []
    for url in old_urls:
        path = re.sub(r'^https?://[^/]+', '', url.strip()) or '/'
        if path == '/':
            continue
        tgt = redirect_target(path)
        if tgt == 'GONE':
            gone.append(path)
            rows.append(f'{DOMAIN}{path},,410')
        else:
            redirects.append((path, tgt))
            rows.append(f'{DOMAIN}{path},{DOMAIN}{tgt},301')
    lines.append('# Old WordPress pages and products -> new pages')
    for path, tgt in redirects:
        rx = re.sub(r'\\([-/])', r'\1', re.escape(path.rstrip('/')))
        lines.append(f'RedirectMatch 301 ^{rx}/?$ {tgt}')
    lines.append('')
    lines.append('# Old theme demo content that is not part of the business - gone')
    for path in gone:
        rx = re.sub(r'\\([-/])', r'\1', re.escape(path.rstrip('/')))
        lines.append(f'RedirectMatch 410 ^{rx}/?$')
    lines += ['', '# WordPress system addresses',
              'RedirectMatch 301 ^/feed/?$ /', 'RedirectMatch 301 ^/wp-sitemap.*\\.xml$ /sitemap.xml',
              'RedirectMatch 301 ^/sitemap_index\\.xml$ /sitemap.xml', '',
              '<IfModule mod_headers.c>',
              '<FilesMatch "\\.(css|js|webp|jpg|jpeg|png|svg|woff2)$">',
              'Header set Cache-Control "public, max-age=2592000"', '</FilesMatch>',
              '</IfModule>', '']
    return '\n'.join(lines), '\n'.join(rows) + '\n', len(redirects), len(gone)


STUB = ('<!doctype html><html><head><meta charset="utf-8"><title>Moved</title>'
        '<meta name="robots" content="noindex"><link rel="canonical" href="{url}">'
        '<meta http-equiv="refresh" content="0; url={path}"></head>'
        '<body><p>This page has moved: <a href="{path}">{url}</a></p></body></html>')


def github_stubs(site):
    """Forwarding pages at the main old addresses (GitHub Pages has no server redirects)."""
    n = 0
    for old, new in PAGE_MAP.items():
        if not new or old == '/':
            continue
        folder = os.path.join(site, old.strip('/'))
        if os.path.exists(os.path.join(folder, 'index.html')):
            continue
        os.makedirs(folder, exist_ok=True)
        with open(os.path.join(folder, 'index.html'), 'w', encoding='utf-8', newline='\n') as f:
            f.write(STUB.format(url=DOMAIN + new, path=new))
        n += 1
    return n


def main():
    site, old_list = sys.argv[1], sys.argv[2]
    pgs = pages(site)
    with open(old_list, encoding='utf-8') as f:
        old_urls = [u for u in f.read().split() if u.startswith('http')]
    ht, csv, n_red, n_gone = htaccess(old_urls)
    files = {'sitemap.xml': sitemap(pgs), 'robots.txt': robots(), 'llms.txt': llms(pgs),
             '.htaccess': ht, 'redirects.csv': csv}
    for name, body in files.items():
        with open(os.path.join(site, name), 'w', encoding='utf-8', newline='\n') as f:
            f.write(body)
    print(f'{len(pgs)} pages in sitemap; {n_red} redirects; {n_gone} gone (410)')
    if '--github-pages' in sys.argv[3:]:
        print(f'{github_stubs(site)} forwarding pages written for GitHub Pages')


if __name__ == '__main__':
    main()
