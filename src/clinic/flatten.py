"""Turn the 'On this page' side menu + article layout into full-width sections, like the scleral-lenses page.

Each article sub-section becomes <section class="sec tight cz-det cl-flat"> with the scleral section head: a small
label, a large heading and, when the section opens with a lead paragraph, that paragraph on the right.
"""
import re

OPEN = re.compile(r'<section class="sec tight"><div class="wrap sp-layout"><nav class="sp-toc".*?</nav>'
                  r'<article class="sp-art[^"]*">', re.S)
CLOSE = '</article></div></section>'
TAG = re.compile(r'<(/?)section\b')


def section_end(html, i):
    """Index just past the </section> that closes the <section> starting at i."""
    depth = 0
    for m in TAG.finditer(html, i):
        depth += -1 if m.group(1) else 1
        if depth == 0:
            return html.index('>', m.end()) + 1
    raise ValueError('unbalanced <section> at %d' % i)


def split_nested(rest):
    """Pull full-width nested sections (e.g. the low-vision figure) out of a sub-section's content."""
    inner, moved, i = [], [], 0
    for m in re.finditer(r'<section class="sec[ "]', rest):
        if m.start() < i:
            continue
        j = section_end(rest, m.start())
        inner.append(rest[i:m.start()])
        moved.append(rest[m.start():j])
        i = j
    inner.append(rest[i:])
    return ''.join(inner), ''.join(moved)


def convert_child(child, n, total, topic):
    m = re.match(r'<section id="([^"]+)" aria-labelledby="([^"]+)"><h2 class="d3 sp-h" id="[^"]+">(.*?)</h2>(.*)</section>$',
                 child, re.S)
    if not m:
        return child
    sid, lab, title, rest = m.groups()
    lead = ''
    lm = re.match(r'\s*(<p class="lead">.*?</p>)', rest, re.S)
    if lm:
        lead, rest = lm.group(1), rest[lm.end():]
    rest, moved = split_nested(rest)
    body = f'<div class="cl-body">{rest}</div>' if rest.strip() else ''
    return (f'<section class="sec tight cz-det cl-flat" id="{sid}" aria-labelledby="{lab}"><div class="wrap">'
            f'<div class="sh"><div><span class="mono">{topic} · {n:02d}/{total:02d}</span>'
            f'<h2 class="d2" id="{lab}">{title}</h2></div>{lead}</div>{body}</div></section>{moved}')


def flatten(html):
    m = OPEN.search(html)
    if not m:
        return html
    crumb = re.search(r'<span aria-current="page">(.*?)</span>', html)
    topic = crumb.group(1) if crumb else ''
    children, i = [], m.end()
    end = html.index(CLOSE, i)
    while i < end:
        if html.startswith('<section', i):
            j = section_end(html, i)
        else:                                          # a callout or note between sub-sections
            nxt = html.find('<section', i)
            j = end if nxt < 0 or nxt > end else nxt
            children.append(f'<div class="sec tight cl-note"><div class="wrap">{html[i:j]}</div></div>')
            i = j
            continue
        children.append(html[i:j])
        i = j
        end = html.index(CLOSE, i)
    total = sum(1 for c in children if c.startswith('<section id='))
    out, n = [], 0
    for c in children:
        if c.startswith('<section id='):
            n += 1
        out.append(convert_child(c, n, total, topic))
    return html[:m.start()] + ''.join(out) + html[i + len(CLOSE):]
