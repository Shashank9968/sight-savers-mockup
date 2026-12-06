"""English home <main> for the clinic/ version: the oct17 home page layout with every online-shop part removed.

Takes oct17/index.html <main> and the rendered v1.3.0-1 home <main> (for brands, reviews, FAQ and the closing band),
and returns the new <main>. Each oct17 section is either kept, rewritten for an in-store optician, or dropped.
"""
import re

WA = 'https://wa.me/971567103775?text='


def section(m, start_marker, end_marker=None):
    """Return the oct17 section that starts at start_marker (up to the next marker or </section>)."""
    a = m.index(start_marker)
    b = m.index(end_marker, a) if end_marker else m.index('</section>', a) + len('</section>')
    return m[a:b]


def hero(m):
    h = section(m, '<section class="xq1"')
    h = h.replace('placeholder="Search lenses, ‘keratoconus’, stores…"',
                  'placeholder="Search eye tests, ‘keratoconus’, stores…"')
    chips = ('<div class="hq-chips" role="group" aria-label="Choose what you need">'
             '<button type="button" class="hq-chip" data-k="tests" aria-pressed="true" aria-controls="hq-rail">'
             '<svg class="ico" aria-hidden="true" focusable="false"><use href="#i-eye"/></svg>Eye tests</button>'
             '<button type="button" class="hq-chip" data-k="frames" aria-pressed="false" aria-controls="hq-rail">'
             '<svg class="ico" aria-hidden="true" focusable="false"><use href="#i-glasses"/></svg>Frames &amp; sunglasses</button>'
             '<button type="button" class="hq-chip" data-k="lens" aria-pressed="false" aria-controls="hq-rail">'
             '<svg class="ico" aria-hidden="true" focusable="false"><use href="#i-lens"/></svg>Contact lenses</button>'
             '<button type="button" class="hq-chip cl" data-k="clinic" aria-pressed="false" aria-controls="hq-rail">'
             '<svg class="ico" aria-hidden="true" focusable="false"><use href="#i-mag"/></svg>Struggling to see</button></div>')
    return re.sub(r'<div class="hq-chips".*?</div>', chips, h, count=1, flags=re.S)


def test_card(img, alt, label, name, meta, price, href):
    pr = f'<b>AED {price}</b>' if price else '<b class="hq-np">In store</b>'
    return (f'<article class="hq-pc hq-svc" style="--wash:var(--sky)"><a class="hq-pi" href="{href}" tabindex="-1" aria-hidden="true">'
            f'<img decoding="async" src="assets/img/{img}" alt="" loading="eager"></a>'
            f'<div class="hq-pb"><small>{label}</small><h3><a href="{href}">{name}</a></h3><span class="mt">{meta}</span>'
            f'<div class="pr">{pr}<a class="btn btn-ink hq-sm" href="{href}" aria-label="Book: {alt}">Book</a></div></div></article>')


def tile(img, href, title, sub):
    return (f'<a class="hq-cat" href="{href}"><img decoding="async" src="assets/img/{img}" alt="" loading="eager">'
            f'<span><b>{title}</b>{sub}</span></a>')


RAIL = {
    'tests': ('Book an eye test', 'eye-tests.html', 'All eye tests'),
    'frames': ('Frames &amp; sunglasses', 'eyewear.html', 'See frames'),
    'lens': ('Contact lenses', 'contact-lenses.html', 'About contact lenses'),
    'clinic': ('Specialist clinic', 'specialty.html', 'All services'),
}
STORES3 = 'Al Karama · BurJuman · DIP'


def rail():
    tests = ''.join([
        test_card('clinic-exam-wide.jpg', 'Comprehensive eye test', 'Optometrist · 30 min', 'Comprehensive eye test',
                  'Prescription, eye health, slit lamp', 100, 'book.html?s=eye'),
        test_card('kid.jpg', 'Children’s eye test', 'Children · explained to you', 'Children’s eye test',
                  'Gentle, for school-age children', None, 'book.html?s=kids'),
        test_card('phoropter.jpg', 'RTA driving licence test', 'Driving licence · 15 min', 'RTA driving licence test',
                  'For your Dubai licence', 60, 'book.html?s=rta'),
        test_card('lens-hand.jpg', 'Contact lens exam and fitting', 'Contact lenses · 45 min', 'Contact lens exam &amp; fitting',
                  'Trial lenses and a how-to lesson', 150, 'book.html?s=cl'),
    ])
    frames = ''.join([
        tile('framewall.jpg', 'eyewear.html', 'Optical frames', STORES3),
        tile('frame-round.jpg', 'eyewear.html#brands', 'Brands we stock', 'Tom Ford · Prada · Giorgio Armani'),
        tile('tryon.jpg', 'book.html?s=fit', 'Book a frame fitting', 'Free with your frames'),
    ])
    lenses = ''.join([
        tile('contacts.jpg', 'contact-lenses.html', 'Daily &amp; monthly lenses', 'Fitted in store'),
        tile('colour-eye-blue.jpg', 'coloured.html', 'Coloured lenses', 'With or without power'),
        tile('lens-essentials.jpg', 'book.html?s=cl', 'Book a lens exam', STORES3),
    ])
    clinic = ('<div class="hq-cbox"><img decoding="async" src="assets/img/lowvision.jpg" alt="Low vision aid being used for reading" loading="eager">'
              '<div><span class="cz-pill">Only in the UAE</span><h3 class="h-disp">When glasses aren’t <span class="focus-word">enough</span>.</h3>'
              '<ul class="hq-sv"><li><svg class="ico" aria-hidden="true" focusable="false"><use href="#i-scleral"/></svg><a href="scleral-lenses.html">Scleral lenses</a></li>'
              '<li><svg class="ico" aria-hidden="true" focusable="false"><use href="#i-mag"/></svg><a href="low-vision.html">Low vision aids</a></li>'
              '<li><svg class="ico" aria-hidden="true" focusable="false"><use href="#i-vt"/></svg><a href="revitalvision.html">RevitalVision therapy</a></li></ul>'
              '<a class="btn btn-book btn-lg" href="book.html">Book a specialist consultation</a></div></div>')
    t, href, label = RAIL['tests']
    return ('<section class="hq" aria-label="Eye tests and services"><div class="wrap"><div class="hq-rail" id="hq-rail" aria-live="polite">'
            f'<div class="hq-rh"><h2 id="hq-t">{t}</h2><a class="btn btn-line" id="hq-all" href="{href}">{label}</a></div>'
            f'<div class="hq-row" data-k="tests">{tests}</div>'
            f'<div class="hq-row hq-3" data-k="frames" hidden>{frames}</div>'
            f'<div class="hq-row hq-3" data-k="lens" hidden>{lenses}</div>'
            f'<div class="hq-row hq-1" data-k="clinic" hidden>{clinic}</div>'
            '</div></div></section>')


def rail_script():
    t = ','.join(f'{k}:[{v[0]!r},{v[1]!r},{v[2]!r}]' for k, v in RAIL.items()).replace('&amp;', '&')
    return ('<script>(()=>{const T={' + t + '};'
            'const bs=[...document.querySelectorAll(".hq-chip")],rs=[...document.querySelectorAll(".hq-row")],'
            't=document.getElementById("hq-t"),a=document.getElementById("hq-all");if(!bs.length)return;'
            'function sel(k){if(!T[k])return;bs.forEach(b=>b.setAttribute("aria-pressed",b.dataset.k===k));'
            'rs.forEach(r=>r.hidden=r.dataset.k!==k);t.textContent=T[k][0];a.href=T[k][1];a.textContent=T[k][2];}'
            'bs.forEach((b,i)=>{b.addEventListener("click",()=>sel(b.dataset.k));b.addEventListener("keydown",e=>{let j=null;'
            'if(e.key==="ArrowRight"||e.key==="ArrowDown")j=(i+1)%bs.length;if(e.key==="ArrowLeft"||e.key==="ArrowUp")j=(i-1+bs.length)%bs.length;'
            'if(e.key==="Home")j=0;if(e.key==="End")j=bs.length-1;if(j!==null){e.preventDefault();sel(bs[j].dataset.k);bs[j].focus();}});});'
            'const q=new URLSearchParams(location.search).get("k");if(q)sel(q);})();</script>')


def steps():
    items = [('i-cal', 'Book a visit', 'Online, by phone or on WhatsApp. Every request is confirmed on WhatsApp.'),
             ('i-eye', 'See an optometrist', 'Your eyes are tested and the result is explained to you.'),
             ('i-glasses', 'Choose in store', 'Try frames, sunglasses and contact lenses with our team.'),
             ('i-check', 'Fitting &amp; aftercare', 'We fit and adjust everything, and see you again if anything changes.')]
    li = ''.join(f'<li><span class="n">{i}</span><svg class="ico" aria-hidden="true"><use href="#{ic}"/></svg>'
                 f'<h3>{t}</h3><p>{p}</p></li>' for i, (ic, t, p) in enumerate(items, 1))
    return ('<section class="gf-sec gf-steps" aria-labelledby="gf-hw"><div class="wrap"><div class="gf-head">'
            '<span class="gf-eb">Your visit</span><h2 id="gf-hw" class="h-disp">How it <span class="focus-word">works</span></h2></div>'
            f'<ol class="gf-ol">{li}</ol></div></section>')


# "Only in the UAE" badge: moved from under the description into the title line, beside the service name
UAE_BADGE = re.compile(r'(<b>[^<]*)</b>(<small>[^<]*</small></span>)<em>([^<]*)</em>')


def services(m):
    s = section(m, '<section class="sec tight cz-svsec"')
    s, n = UAE_BADGE.subn(r'\1 <em>\3</em></b>\2', s)
    if not n:
        raise ValueError('home_en: "Only in the UAE" service badges not found')
    check = '<svg class="ico" aria-hidden="true" focusable="false"><use href="#i-check"/></svg>'
    items = ('Eye tests by licensed optometrists', 'Genuine brands', 'Free frame fitting', 'In Dubai since 2000')
    trust = ('<div class="trust cl-trust" role="list" aria-label="Why visit us"><div class="wrap">'
             + ''.join(f'<span role="listitem">{check}{t}</span>' for t in items) + '</div></div>')
    return s + trust


def collections():
    tiles = [('lens-flatlay.jpg', 'contact-lenses.html', 'Contact lenses', 'Daily, monthly &amp; toric'),
             ('colour-portrait.jpg', 'coloured.html', 'Coloured lenses', 'With or without power'),
             ('rayban.jpg', 'eyewear.html#brands', 'Ray-Ban', 'Sunglasses &amp; frames'),
             ('redframes.jpg', 'eyewear.html', 'Optical frames', 'Brands'),
             ('sunglasses-wall.jpg', 'eyewear.html#brands', 'Sunglasses', 'UV protection'),
             ('lens-solution.jpg', 'contact-lenses.html#care', 'Lens care', 'Solutions, cases, drops')]
    t = ''.join(f'<a class="col-t col-{i}" href="{h}"><img src="assets/img/{img}" alt="" loading="lazy" decoding="async">'
                f'<span class="col-x"><span class="mono">0{i + 1}</span><b>{b}</b><small>{s}</small>'
                '<span class="col-go" aria-hidden="true"></span></span></a>' for i, (img, h, b, s) in enumerate(tiles))
    return ('<section class="sec tight" aria-labelledby="h-cat"><div class="wrap"><div class="sh"><div><span class="mono">In our stores</span>'
            '<h2 class="d2" id="h-cat">Try it on in person.</h2></div><a class="btn btn-line btn-sm" href="stores.html">Visit a store</a></div>'
            f'<div class="cols">{t}</div></div></section>')


STORES = [('karama', 'Al Karama', 'Near ADCB Metro', '7A Dubai Pyramids Building, Al Karama'),
          ('burjuman', 'BurJuman', 'BurJuman Metro, mall parking', 'Level 3, next to MediPrime Pharmacy'),
          ('dip', 'Dubai Investment Park', 'Free parking', 'Shop R34, ground floor, near the Metro')]


def stores(m):
    maps = re.findall(r'<svg class="gf-map".*?</svg>', section(m, '<section class="gf-sec gf-stores"'), re.S)
    cards = ''.join(
        f'<article class="gf-store">{maps[i]}<div><span class="mono">{note}</span><h3>{name}</h3><p>{addr}</p><div class="gf-row">'
        f'<a class="btn btn-line btn-sm" href="https://www.google.com/maps/search/?api=1&amp;query=Sight+Savers+Optics+{name.replace(" ", "+")}+Dubai" target="_blank" rel="noopener">Directions</a>'
        f'<a class="btn btn-book btn-sm" href="book.html?store={key}">Book</a></div></div></article>'
        for i, (key, name, note, addr) in enumerate(STORES))
    return ('<section class="gf-sec gf-stores" aria-labelledby="gf-st"><div class="wrap"><div class="gf-head"><span class="gf-eb">Visit us</span>'
            '<h2 id="gf-st" class="h-disp">Three stores across <span class="focus-word">Dubai</span>.</h2></div>'
            f'<div class="gf-sg">{cards}</div></div></section>')


def zip_sections(zm):
    """Brands, reviews, FAQ and the closing band, taken from the v1.3.0-1 home page."""
    out = []
    for start in ('<section class="hs" aria-labelledby="h-brands"', '<section class="hs hs-rv"',
                  '<section class="hs hs-faq"', '<section class="hs hs-close"'):
        out.append(section(zm, start, '</section>') + '</section>')
    return ''.join(out)


def build(o17_main, zip_main):
    m = o17_main
    parts = [
        '<main id="main" tabindex="-1">',
        hero(m),
        rail(),
        rail_script(),
        steps(),
        section(m, '<section class="sv2 sv2-home"'),
        services(m),
        collections(),
        zip_sections(zip_main).split('<section class="hs hs-rv"')[0],   # brands in store, in place of the shop lookbook
        section(m, '<section class="gf-why"'),
        stores(m),
        '<section class="hs hs-rv"' + zip_sections(zip_main).split('<section class="hs hs-rv"')[1],
        '</main>',
    ]
    return ''.join(parts)
