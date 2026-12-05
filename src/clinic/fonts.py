"""Typefaces come from one place, tokens.css. This module makes every other stylesheet use its variables.

tokenise() runs on each of the theme's stylesheets as it is copied:
- drops @font-face rules for the heading/text fonts (tokens.css declares the ones in use; the rest were unused);
- drops the theme's own :root definitions of the font variables, so tokens.css is the only definition;
- replaces fonts named directly (e.g. `font:500 21px Fraunces,serif`) with the matching variable.

check() then stops the build if a stylesheet still names a font outside an @font-face rule.
"""
import re

VARS = ('serif', 'disp', 'sans', 'body', 'ar', 'mono')
DECLARED_HERE = ('Fraunces', 'Instrument Sans', 'Source Serif 4', 'Inter Tight')   # faces dropped from theme CSS

FACE = re.compile(r'@font-face\s*\{[^}]*\}')
COMMENT = re.compile(r'/\*.*?\*/', re.S)
ROOT = re.compile(r':root\s*\{([^{}]*)\}')
VAR_DEF = re.compile(r'--(?:' + '|'.join(VARS) + r')\s*:[^;}]*;?')
VAR_FALLBACK = re.compile(r'var\(--(' + '|'.join(VARS) + r'),[^()]*\)')
SANS_THEN_BODY = re.compile(r'["\']?Instrument Sans["\']?\s*,\s*(var\(--body\))')
# a family list: names, quoted or not, separated by commas, ending before ; } ! or a closing quote of the value
_ITEM = r'(?:"[^"]+"|\'[^\']+\'|[A-Za-z][\w-]*)'
_LIST = r'(?:\s*,\s*' + _ITEM + r'(?=\s*(?:[,;}!]|$)))*'
LITERALS = [
    (re.compile(r'["\']?IBM Plex Sans Arabic["\']?' + _LIST), 'var(--ar)'),
    (re.compile(r'["\']?IBM Plex Mono["\']?' + _LIST), 'var(--mono)'),
    (re.compile(r'["\']?(?:Fraunces|Source Serif 4)["\']?' + _LIST), 'var(--serif)'),
    (re.compile(r'["\']?(?:Instrument Sans|Inter Tight)["\']?' + _LIST), 'var(--sans)'),
]
NAMED = re.compile(r'Fraunces|Instrument Sans|Source Serif|Inter Tight|IBM Plex|Georgia|Times New Roman|Tahoma|Segoe UI')


def _drop_face(m):
    face = m.group(0)
    return '' if any(name in face for name in DECLARED_HERE) else face


def _drop_vars(m):
    body = VAR_DEF.sub('', m.group(1)).strip()
    return ':root{' + body + '}' if body else ''


def tokenise(css):
    css = FACE.sub(_drop_face, css)
    faces = FACE.findall(css)                                   # what is left (Plex) is kept as is
    parts = FACE.split(css)
    out = []
    for part in parts:
        part = ROOT.sub(_drop_vars, part)
        part = VAR_FALLBACK.sub(r'var(--\1)', part)
        part = SANS_THEN_BODY.sub(r'\1', part)
        for pattern, var in LITERALS:
            part = pattern.sub(var, part)
        out.append(part)
    return ''.join(p + (faces[i] if i < len(faces) else '') for i, p in enumerate(out))


def check(css, name):
    """Raise if `css` names a font outside @font-face (tokens.css is the only place allowed to)."""
    code = COMMENT.sub(lambda m: '\n' * m.group(0).count('\n'), css)     # keep line numbers
    for line_no, line in enumerate(FACE.sub('', code).splitlines(), 1):
        m = NAMED.search(line)
        if m:
            raise ValueError(f'{name}:{line_no}: names a font directly ({m.group(0)!r}); use a variable from tokens.css')
