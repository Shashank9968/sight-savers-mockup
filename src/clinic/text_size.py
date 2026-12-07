"""Easier reading (user request, 2026-12-08): no small text below the site's 16px body size, labels at 14px or more.

patch_assets() runs on every stylesheet in the output, before the pages bundle them:
  font sizes of 15px / 15.5px -> 16px   (card text, notes, footer, buttons and links)
  font sizes of 13px / 13.5px -> 14px   (small labels)
Both `font-size:` and the `font:` shorthand are changed. 14px labels (upper-case eyebrows) and larger text are left
as they are, and so is the header menu (15px). The logo tagline ("Best Optical Store") is sized in clinic.css section 31.
"""
import os
import re

UP = {'15px': '16px', '15.5px': '16px', '13px': '14px', '13.5px': '14px'}
_SIZE = re.compile(r'(font-size:\s*)(15\.5px|15px|13\.5px|13px)(?=[\s;!]|$)')     # $: last declaration of a rule body
_SHORT = re.compile(r'(font:[^;{}]*?\s)(15\.5px|15px|13\.5px|13px)(?=[\s/])')


_RULE = re.compile(r'([^{}]*)\{([^{}]*)\}')
# the header menu keeps its 15px: at 1180-1360px wide the eight menu items only just fit beside the logo
_KEEP = ('nav-top', 'nav-solo')


def _patch_rule(m):
    sel, body = m.group(1), m.group(2)
    if any(k in sel for k in _KEEP):
        return m.group(0)
    body = _SIZE.sub(lambda n: n.group(1) + UP[n.group(2)], body)
    return sel + '{' + _SHORT.sub(lambda n: n.group(1) + UP[n.group(2)], body) + '}'


def patch_css(css):
    return _RULE.sub(_patch_rule, css)


def patch_assets(assets):
    changed = 0
    for name in os.listdir(assets):
        if not name.endswith('.css'):
            continue
        path = os.path.join(assets, name)
        css = open(path, encoding='utf-8').read()
        new = patch_css(css)
        if new != css:
            open(path, 'w', encoding='utf-8', newline='\n').write(new)
            changed += 1
    if not changed:
        raise ValueError('text_size: no stylesheet had 13-15.5px text; check the patterns')
    return changed
