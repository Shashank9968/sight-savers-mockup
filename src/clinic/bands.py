"""Give inner pages the home page's contrast: a graphite band right under the hero.

Pages with an 'at a glance' strip get that strip in graphite (CSS only). Pages without one get the home page's
graphite facts band (Since 2000, award, only in the UAE, three stores), copied from the home page of the same language.
"""
import re

WHY = re.compile(r'<section class="gf-why".*?</section>', re.S)
NO_BAND = {'book', 'search', 'page'}           # forms and notices: no hero, no band


def why_band(home_main):
    m = WHY.search(home_main)
    if not m:
        raise ValueError('home page graphite band (gf-why) not found')
    return m.group(0)


def add(html, key, band):
    if key in NO_BAND or 'sp-glance-sec' in html or '<section class="shx-hero' not in html:
        return html
    end = html.index('</section>', html.index('<section class="shx-hero')) + len('</section>')
    crumb = re.match(r'<nav class="crumb[^"]*"[^>]*>.*?</nav>', html[end:], re.S)
    if crumb:
        end += crumb.end()
    return html[:end] + band + html[end:]
