"""Build the Sight Savers Optics WordPress theme (v3) from the static site in clinic/.

    python -X utf8 build_wp.py <clinic dir> <theme dir> [--version 3.0.0]

Keeps the hand-written PHP scaffold in <theme dir> (functions.php, header/footer, inc/setup.php, inc/booking.php)
and regenerates:
  parts/{en,ar}/<key>.php      page bodies: site links -> sso_url(), assets -> theme URL
  templates/{en,ar}-<key>.php  one page template per page (key 'stores/karama' -> en-stores-karama.php)
  inc/pages.php                title, description, robots, CSS/JS order, preloads, head extras
  inc/stubs.php                the static site's forwarding pages (slug -> target, #section)
  assets/                      copied from clinic/assets plus favicon.ico, with two small WordPress patches
Pages live in sub-folders too (stores/karama, tools/next-eye-test): keys keep the folder, WordPress pages nest.
"""
import argparse
import os
import posixpath
import re
import shutil
import sys

TPL_URI = "<?php echo esc_url( get_template_directory_uri() ); ?>"
BASE = 'https://shashank9968.github.io/sight-savers-mockup/clinic/'
SKIP_ASSET = re.compile(r'(\.bak\.css|\.map)$')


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


def unescape_html(s):
    return s.replace('&amp;', '&').replace('&quot;', '"').replace('&#39;', "'").replace('&lt;', '<').replace('&gt;', '>')


def lang_key(rel):
    """'ar/stores/karama.html' -> ('ar', 'stores/karama')."""
    lang = 'ar' if rel.startswith('ar/') else 'en'
    key = rel[3:] if lang == 'ar' else rel
    return lang, key[:-5]


def scan(src):
    pages, stubs = [], {}
    for root, _, files in os.walk(src):
        for f in sorted(files):
            if not f.endswith('.html'):
                continue
            full = os.path.join(root, f)
            rel = os.path.relpath(full, src).replace(os.sep, '/')
            html = rd(full)
            m = re.search(r'<meta http-equiv="refresh" content="0;\s*url=([^"]+)"', html)
            if m:
                lang, key = lang_key(rel)
                t = m.group(1)
                stubs[key] = (t.split('#')[0][:-5], ('#' + t.split('#')[1]) if '#' in t else '')
                continue
            pages.append((rel, html))
    return sorted(pages), stubs


class Linker:
    def __init__(self, have, stubs):
        self.have, self.stubs, self.missing = have, stubs, set()

    def resolve(self, url, page_rel):
        """Site-page link as written on page_rel -> (key, lang, tail) or None."""
        m = re.match(r'^([a-z0-9./-]*?\.html)((?:\?[^#"\']*)?(?:#[^"\']*)?)$', url)
        if not m or url.startswith(('http:', 'https:', '//')):
            return None
        path = posixpath.normpath(posixpath.join(posixpath.dirname(page_rel), m.group(1)))
        if path.startswith('..'):
            return None
        lang, key = lang_key(path)
        tail = unescape_html(m.group(2))
        if (lang, key) not in self.have and key in self.stubs:
            key, h = self.stubs[key]
            if '#' not in tail:
                tail += h
        if (lang, key) not in self.have:
            if ('en', key) in self.have:
                lang = 'en'
            else:
                self.missing.add(url + ' on ' + page_rel)
                return None
        return key, lang, tail

    def php_args(self, r):
        key, lang, tail = r
        return ', '.join([php_str(key), php_str(lang)] + ([php_str(tail)] if tail else []))


def asset_rel(u):
    u = re.sub(r'^(\.\./)+', '', u)
    u = re.sub(r'\?v=\d+$', '', u)
    return u[len('assets/'):] if u.startswith('assets/') else u


def head_extra(head, page_rel, L):
    """og/twitter meta, icons and JSON-LD, with site URLs turned into {{u:lang|key|tail}} / {{a:path}} tokens."""
    keep = re.findall(r'<meta (?:property="og:|name="twitter:)[^>]*>', head)
    keep += [t for t in re.findall(r'<link rel="(?:icon|apple-touch-icon)"[^>]*>', head)]
    keep += re.findall(r'<script type="application/ld\+json">.*?</script>', head, re.S)
    out = '\n'.join(keep)

    def absu(m):
        rest = m.group(1)
        path, _, frag = rest.partition('#')
        frag = '#' + frag if frag else ''
        if path.startswith('assets/'):
            return '{{a:' + path[7:] + '}}'
        if path == '' or path.endswith('/'):
            path += 'index.html'
        r = L.resolve(path + frag, '')
        return '{{u:%s|%s|%s}}' % (r[1], r[0], r[2]) if r else m.group(0)
    out = re.sub(re.escape(BASE) + r'([^"\s<]*)', absu, out)

    def rel_icon(m):
        return m.group(1) + '{{a:' + asset_rel(m.group(2)) + '}}"'
    out = re.sub(r'(<link rel="(?:icon|apple-touch-icon)"[^>]*?href=")((?:\.\./)*[^"]+)"', rel_icon, out)
    return out


def parse_head(html, page_rel, L):
    head = html[:html.find('<body')]
    title = re.search(r'<title>(.*?)</title>', head, re.S).group(1)
    desc = re.search(r'<meta name="description" content="([^"]*)"', head)
    robots = re.search(r'<meta name="robots" content="([^"]*)"', head)
    css = [asset_rel(u) for u in re.findall(r'<link rel="stylesheet" href="([^"]+)"', head)]
    pre = [{'href': asset_rel(h), 'as': a, 'type': t}
           for h, a, t in re.findall(r'<link rel="preload" href="([^"]+)" as="([^"]+)" type="([^"]+)"', head)]
    head_js = ''.join(re.findall(r'<script>(.*?)</script>', head, re.S))
    js_head = [asset_rel(s) for s in re.findall(r'<script src="([^"]+)"></script>', head)]
    # page-only <style> blocks, printed right after the stylesheet they follow in the source (index in css)
    css_inline = {}
    for m in re.finditer(r'<style>(.*?)</style>', head, re.S):
        n = len(re.findall(r'<link rel="stylesheet" href=', head[:m.start()]))
        if n == 0:
            sys.exit(f'{page_rel}: <style> before the first stylesheet')
        css_inline[str(n - 1)] = css_inline.get(str(n - 1), '') + m.group(1)
    return {'css_inline': css_inline, 'title': unescape_html(title), 'desc': unescape_html(desc.group(1)) if desc else '',
            'robots': robots.group(1) if robots else '', 'css': css, 'preload': pre, 'head_js': head_js,
            'js_head': js_head, 'head_extra': head_extra(head, page_rel, L)}


def make_body(html, page_rel, L):
    m = re.search(r'<body([^>]*)>', html)
    body_class = re.search(r'class="([^"]*)"', m.group(1))
    body = html[m.end():html.rfind('</body>')]
    if '<?' in body:
        sys.exit('source page contains "<?", which PHP would execute: ' + page_rel)
    js = []

    def take_script(mm):
        attrs, code = mm.group(1), mm.group(2)
        src = re.search(r'src="([^"]+)"', attrs)
        if src:
            js.append({'src': asset_rel(src.group(1)), 'defer': ' defer' in attrs})
            return ''
        if 'speculationrules' in attrs:
            return ''

        # inline config (chat assistant, tools): page links inside JS/JSON strings
        def jsurl(sm):
            r = L.resolve(sm.group(2), page_rel)
            return sm.group(0) if not r else sm.group(1) + '<?php echo sso_js_url( ' + L.php_args(r) + ' ); ?>' + sm.group(1)
        code = re.sub(r'(["\'])((?:\.\./)*[a-z0-9/-]+\.html(?:[?#][^"\'\s]*)?)\1', jsurl, code)
        return '<script' + attrs + '>' + code + '</script>'
    body = re.sub(r'<script([^>]*)>(.*?)</script>\s*', take_script, body, flags=re.S)

    def link(mm):
        attr, url = mm.group(1), mm.group(2)
        r = L.resolve(url, page_rel)
        return mm.group(0) if not r else f'{attr}="<?php echo esc_url( sso_url( {L.php_args(r)} ) ); ?>"'
    body = re.sub(r'\b(href|action)="([^"]*)"', link, body)
    body = re.sub(r'(?<![\w/.-])(?:\.\./)*assets/', TPL_URI + '/assets/', body)
    return (body_class.group(1).strip() if body_class else ''), body, js


def copy_assets(src, theme):
    adir = os.path.join(theme, 'assets')
    if os.path.isdir(adir):
        shutil.rmtree(adir)
    shutil.copytree(os.path.join(src, 'assets'), adir, ignore=lambda d, fs: [f for f in fs if SKIP_ASSET.search(f)])
    if os.path.exists(os.path.join(src, 'favicon.ico')):
        shutil.copyfile(os.path.join(src, 'favicon.ico'), os.path.join(adir, 'favicon.ico'))
    shutil.copyfile(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'wp-shim.js'), os.path.join(adir, 'wp-shim.js'))
    # browsers keep pictures and fonts for 30 days (Apache reads this file; it covers the assets folder only)
    shutil.copyfile(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'assets.htaccess'), os.path.join(adir, '.htaccess'))
    patches = [
        # 'Read more' folds pick the page from the file name; WordPress addresses end in '/', so use the page key
        ('app.js', "var page=(location.pathname.match(/([^\\/]*?)(?:\\.html)?$/)||[])[1]||'index';",
         "var page=(window.SSO_WP&&window.SSO_WP.page)||(location.pathname.match(/([^\\/]*?)(?:\\.html)?$/)||[])[1]||'index';"),
        # chat bubble hidden on phones on the booking and search pages: /book/ and /search/ too
        # WhatsApp number can be changed in wp-admin (inc/content.php -> SSO_WP.wa)
        ('app.js', "const WA='971567103775';", "const WA=(window.SSO_WP&&window.SSO_WP.wa)||'971567103775';"),
        ('assistant.js', "if (/(?:^|\\/)(?:book|search)\\.html$/.test(location.pathname))",
         "if (/(?:^|\\/)(?:book|search)(?:\\.html|\\/)$/.test(location.pathname))"),
    ]
    # The static site sends bookings through FormSubmit. In the theme they only ever go to inc/booking.php, so visitor data
    # cannot reach a third party: without the handler's address the visitor gets the 'send it on WhatsApp' message.
    for f, start, end, new in (
        ('app.js', "    }else{\n      // BD-15: phone, WhatsApp", "    req.then(()=>{clearTimeout(tmo)",
         "    }else{req=Promise.reject(new Error('booking address missing'));}\n"),
        ('assistant.js', "    } else {\n      /* static site: the Book page's FormSubmit", "    req\n      .then(function () { clearTimeout(tmo)",
         "    } else { req = Promise.reject(new Error('booking address missing')); }\n"),
    ):
        p = os.path.join(adir, f)
        s = rd(p).replace('\r\n', '\n')
        if s.count(start) != 1 or s.count(end) != 1:
            sys.exit(f'FormSubmit block in {f} did not match')
        s = s[:s.index(start)] + new + s[s.index(end):]
        if 'formsubmit.co' in s:
            sys.exit(f'{f} still calls FormSubmit')
        wr(p, s)
    for f, old, new in patches:
        p = os.path.join(adir, f)
        s = rd(p)
        if s.count(old) != 1:
            sys.exit(f'patch for {f} did not match')
        wr(p, s.replace(old, new))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('src')
    ap.add_argument('theme')
    ap.add_argument('--version')
    a = ap.parse_args()
    pages, stubs = scan(a.src)
    have = {lang_key(rel) for rel, _ in pages}
    L = Linker(have, stubs)
    for sub in ('parts', 'templates'):
        d = os.path.join(a.theme, sub)
        if os.path.isdir(d):
            shutil.rmtree(d)
    data = {}
    for rel, html in pages:
        lang, key = lang_key(rel)
        h = parse_head(html, rel, L)
        body_class, body, js = make_body(html, rel, L)
        hdr = " 'ar' " if lang == 'ar' else ''
        wr(os.path.join(a.theme, 'parts', lang, key + '.php'), "<?php defined( 'ABSPATH' ) || exit; ?>\n" + body.strip() + '\n')
        name = re.split(r' [·|] ', h['title'])[0].strip()
        tfile = f"{lang}-{key.replace('/', '-')}.php"
        wr(os.path.join(a.theme, 'templates', tfile),
           "<?php\ndefined( 'ABSPATH' ) || exit;\n/**\n"
           f" * Template Name: Sight Savers – {name} ({lang.upper()})\n"
           f" * Generated by build_wp.py from clinic/{rel}. Do not edit.\n */\n"
           f"sso_set_page( {php_str(key)}, '{lang}' );\nget_header({hdr});\n"
           f"require get_template_directory() . '/parts/{lang}/{key}.php';\nget_footer({hdr});\n")
        data[f'{lang}/{key}'] = {
            'lang': lang, 'dir': 'rtl' if lang == 'ar' else 'ltr', 'theme': 'p2', 'title': h['title'],
            'page_title': 'Home' if (lang, key) == ('en', 'index') else name, 'desc': h['desc'], 'robots': h['robots'],
            'body_class': (body_class + (' ar' if lang == 'ar' and 'ar' not in body_class.split() else '')).strip(),
            'css': h['css'], 'css_inline': h['css_inline'], 'js_head': h['js_head'], 'js': js, 'preload': h['preload'], 'icon': '',
            'head_js': h['head_js'], 'head_extra': h['head_extra'], 'foot_js': [], 'lang_redirect': False,
        }
    lines = ["<?php", "defined( 'ABSPATH' ) || exit;", "// Generated by build_wp.py from clinic/. Do not edit.", "return array("]
    lines += [f"\t{php_str(k)} => {php_val(v)}," for k, v in data.items()]
    lines.append(");")
    wr(os.path.join(a.theme, 'inc', 'pages.php'), '\n'.join(lines) + '\n')
    wr(os.path.join(a.theme, 'inc', 'stubs.php'),
       "<?php\ndefined( 'ABSPATH' ) || exit;\n// Generated by build_wp.py: forwarding pages of the static site (slug => target page, #section). Do not edit.\nreturn "
       + php_val({k: [v[0], v[1]] for k, v in sorted(stubs.items())}) + ";\n")
    copy_assets(a.src, a.theme)
    import json
    json.dump({'pages': data, 'stubs': stubs}, open(os.path.join(os.path.dirname(os.path.abspath(a.theme)), 'pages.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    if a.version:
        st = os.path.join(a.theme, 'style.css')
        wr(st, re.sub(r'Version: [\d.]+', 'Version: ' + a.version, rd(st)))
    for x in sorted(L.missing):
        print('  ! no page for link', x)
    print(f'built {len(data)} pages, {len(stubs)} forwarding stubs ->', a.theme)


if __name__ == '__main__':
    main()
