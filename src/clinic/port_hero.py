"""Copy the oct17 home-hero rules (scoped to body.hiq in oct17/assets/cosmos.css) to a new scope, body.h17.

The zip's own CSS restyles and hides parts of .hiq for its home page, so the new home uses a fresh class name and
gets the exact oct17 rules back. Header rules are skipped: the header follows the zip's dark-hero mode (body.ohero).
"""
import re


def blocks(css):
    """Yield (prelude, body) for each top-level block; body is the text inside the braces."""
    i, n = 0, len(css)
    while i < n:
        j = css.find('{', i)
        if j < 0:
            return
        depth, k = 1, j + 1
        while depth and k < n:
            if css[k] == '{':
                depth += 1
            elif css[k] == '}':
                depth -= 1
            k += 1
        yield css[i:j].strip(), css[j + 1:k - 1]
        i = k


def keep(prelude):
    return '.hiq' in prelude and '.hdr' not in prelude and 'menu' not in prelude


def port(css):
    css = re.sub(r'/\*.*?\*/', '', css, flags=re.S)
    out = []
    for pre, body in blocks(css):
        if pre.startswith('@media') or pre.startswith('@supports'):
            inner = [f'{p}{{{b}}}' for p, b in blocks(body) if keep(p)]
            if inner:
                out.append(f'{pre}{{{"".join(inner)}}}')
        elif pre.startswith('@keyframes'):
            if 'xq' in pre or 'hiq' in pre:
                out.append(f'{pre}{{{body}}}')
        elif keep(pre):
            out.append(f'{pre}{{{body}}}')
    return re.sub(r'\.hiq(?![\w-])', '.h17', '\n'.join(out))
