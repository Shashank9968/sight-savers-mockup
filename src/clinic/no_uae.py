"""The site makes no "only in the UAE" claim (EN + AR). Runs on every page after the other fixes.

Removes: the badge on home service rows, hero chips and a photo caption, the home trust line, the "only optical store in
the UAE" sentence in the specialist bands, the "· Only in the UAE" part of the Specialties eyebrow, its trust item and the FAQ "Is it really only available here?".
check() then stops the build if the claim is still anywhere on the page.
"""
import re

ONLY = r'(?:Only in the UAE|فقط في الإمارات)'
_SVG = r'(?:<svg.*?</svg>)?'
_TEXT = r'(?:[^<]|<span[^>]*>[^<]*</span>)*'          # text that may hold an inline <span> (e.g. a Latin brand name)

PATTERNS = [
    re.compile(r'<span class="(?:cz-only|cz-pill|sv2-cap)[^"]*">' + _SVG + r'\s*' + ONLY + r'</span>', re.S),  # chips, captions
    re.compile(r'\s?<em>' + ONLY + r'</em>'),                                                        # service rows
    re.compile(r'<li>' + ONLY + _TEXT + r'</li>'),                                                   # home trust line
    re.compile(r'<p class="h3">(?:The only optical store in the UAE|المحل البصري الوحيد في الإمارات)' + _TEXT + r'</p>'),
    re.compile(r' · ' + ONLY),                                                                       # eyebrow
    re.compile(r'<div>' + _SVG + r'<b>' + ONLY + r'</b><span>' + _TEXT + r'</span></div>', re.S),    # trust item
    re.compile(r'<details>(?:(?!</details>).)*?(?:only optical store in the UAE|الوحيد في الإمارات)'   # FAQ "Is it
               r'(?:(?!</details>).)*</details>', re.S),                                            # really only here?"
    # a band left with only its small follow-up sentence (scleral lenses page, no award badge): drop the band
    re.compile(r'<section class="sec tight"><div class="wrap"><div class="cz-onlyband"><div><p class="muted">[^<]*</p>'
               r'</div></div></div></section>'),
]
CLAIM = re.compile(ONLY + r'|only optical store in the UAE|الوحيد في الإمارات|only ones in the UAE|الوحيدون في الإمارات', re.I)

# home "When glasses aren't enough" box: "Our specialists are the only ones in the UAE offering ..." -> "We offer ..."
REWRITES = [
    (re.compile(r'Our specialists are the only ones in the UAE offering '), 'We offer '),
    (re.compile(r'أخصائيونا هم الوحيدون في الإمارات الذين \S+ '), 'نقدّم '),
]


def apply(html):
    for pattern in PATTERNS:
        html = pattern.sub('', html)
    for pattern, new in REWRITES:
        html = pattern.sub(new, html)
    return html


def check(html, name):
    m = CLAIM.search(html)
    if m:
        raise ValueError(f'{name}: "only in the UAE" claim still on the page: {html[m.start() - 80:m.end() + 40]!r}')
