"""Switch every absolute address in the site from the GitHub preview to the real domain.

Usage: python set_domain.py SITE_DIR
Run it on a copy of the clinic/ folder that will become the web root.
Changes canonical, hreflang, Open Graph and schema addresses. Stops if any preview address is left.
"""
import glob
import os
import sys

PREVIEW = 'https://shashank9968.github.io/sight-savers-mockup/clinic/'
DOMAIN = 'https://sightsaversoptics.ae/'


def main(site):
    changed = 0
    for path in glob.glob(os.path.join(site, '**', '*.html'), recursive=True):
        with open(path, encoding='utf-8') as f:
            s = f.read()
        if PREVIEW not in s:
            continue
        with open(path, 'w', encoding='utf-8', newline='') as f:
            f.write(s.replace(PREVIEW, DOMAIN))
        changed += 1
    left = [p for p in glob.glob(os.path.join(site, '**', '*.*'), recursive=True)
            if p.endswith(('.html', '.js', '.xml', '.txt')) and 'shashank9968.github.io' in open(p, encoding='utf-8', errors='ignore').read()]
    if left:
        raise SystemExit('Preview address still in: ' + ', '.join(left))
    print(f'{changed} pages switched to {DOMAIN}')


if __name__ == '__main__':
    main(sys.argv[1])
