"""No "clinic" or "specialist" claims (EN + AR). Sight Savers Optics is an optical store, not a licensed clinic, and DHA
rules do not allow it to call itself a clinic or its optometrists specialists.

- "Specialist clinic" -> "Specialty care"; "clinic" rooms and visits -> stores / eye test rooms
- "our specialist(s)" -> "our optometrist(s)"; "specialist lenses" -> "specialty lenses"
- home headline "Every eye deserves a specialist." -> "Eye care you can trust."
- the same fixes in the search index and the search / cart scripts (patch_assets), plus old "Only in the UAE" and
  "in store" labels that the search index still carried.

apply() runs on every page; check() stops the build if any of it comes back. Mentions of other clinics ("hospitals,
eye doctors and clinics") and research ("clinical studies") are fine and stay.
"""
import json
from urllib.parse import quote
import os
import re

_MARKS = re.compile('[ً-ْ]+')


def _ar(text):
    """Arabic text as a regex that ignores the order of vowel marks."""
    return re.compile('[ً-ْ]*'.join(re.escape(p) for p in _MARKS.split(text)))


PAIRS = [
    # home headline and labels
    ('Every eye deserves a <em>specialist</em>.', 'Eye care you can <em>trust</em>.'),
    (_ar('كل عين تستحق <em>أخصائياً</em>.'), 'رعاية لعينيك <em>تثق بها</em>.'),
    ('>Clinic services<', '>Our services<'),
    (_ar('>خدمات العيادة<'), '>خدماتنا<'),
    # "Specialist clinic" labels, links and headings
    ('Specialist clinic · Vision therapy', 'Specialty care · Vision therapy'),
    (_ar('العيادة التخصصية · العلاج البصري'), 'الرعاية التخصصية · العلاج البصري'),
    ('Also in the specialist clinic', 'Also in specialty care'),
    (_ar('أيضاً في العيادة التخصصية'), 'أيضاً في الرعاية التخصصية'),
    ('Explore the specialist clinic', 'Explore specialty care'),
    (_ar('تعرّف على العيادة التخصصية'), 'تعرّف على الرعاية التخصصية'),
    ('>Specialist clinic<', '>Specialty care<'),
    (_ar('>العيادة التخصصية<'), '>الرعاية التخصصية<'),
    ('>Specialist<', '>Specialty lenses<'),                       # menu column (scleral lenses, Ortho-K)
    (_ar('>أخصائي<'), '>عدسات تخصصية<'),
    # eye tests page: the store, not a clinic
    ('>See the clinic<', '>See specialty care<'),
    (_ar('>اطّلع على العيادة<'), '>اطّلع على الرعاية التخصصية<'),
    ('>Inside our clinic.<', '>Inside our stores.<'),
    (_ar('>داخل عيادتنا.<'), '>داخل فروعنا.<'),
    ('One of our clinic rooms', 'One of our eye test rooms'),
    (_ar('إحدى غرف عيادتنا'), 'إحدى غرف فحص النظر لدينا'),
    ('licensed optometrists in our clinic.', 'licensed optometrists in our stores.'),
    (_ar('في عيادتنا.'), 'في فروعنا.'),
    ('>Specialist assessments<', '>Specialty assessments<'),
    ('The same team handles specialist care:', 'The same team provides specialty care:'),
    ('Search tests, clinic, brands or stores', 'Search tests, services, brands or stores'),
    (_ar('ابحث في الفحوصات أو العيادة أو العلامات أو الفروع'), 'ابحث في الفحوصات أو الخدمات أو العلامات أو الفروع'),
    # people: optometrists, not "specialists"
    ('Our specialist optometrists.', 'Our optometrists.'),
    (_ar('على يد أخصائيينا'), 'على يد أخصائيي البصريات لدينا'),
    ('Our specialists assess', 'Our optometrists assess'),
    (_ar('يقيّم أخصائيونا عينيك'), 'يقيّم أخصائيو البصريات لدينا عينيك'),
    ('Our specialist assesses', 'Our optometrist assesses'),
    (_ar('يقيّم أخصائينا عينيك'), 'يقيّم أخصائي البصريات عينيك'),
    ('Our specialist will', 'Our optometrist will'),
    (_ar('وسيؤكّد أخصائينا'), 'وسيؤكّد أخصائي البصريات'),
    (_ar('وسيتحقق أخصائينا'), 'وسيتحقق أخصائي البصريات'),
    ('Book a specialist assessment', 'Book an assessment'),
    ('Book a specialist consultation', 'Book a consultation'),
    ('Book an eye test or a specialist visit', 'Book an eye test or an assessment'),
    # WhatsApp message prefilled by the "Ask us on WhatsApp" buttons (URL-encoded in the link)
    ('I%20have%20a%20question%20for%20the%20specialist%20clinic.', 'I%20have%20a%20question%20about%20specialty%20care.'),
    (quote('العيادة التخصصية.'), quote('الرعاية التخصصية.')),
    # products: specialty lenses
    ('plus specialist lenses', 'plus specialty lenses'),
    ('Mapping and specialist lenses', 'Mapping and specialty lenses'),
    ('Specialist rigid or scleral lenses', 'Specialty rigid or scleral lenses'),
]

# visible text and attributes must not say "clinic" / "specialist" about us (other clinics, "clinical" are fine)
LEFT = re.compile(r'\bclinic\b|\bspecialists?\b|العيادة|عيادت|عيادة|أخصائيون|أخصائينا|أخصائيينا', re.I)
_TEXT = re.compile(r'>([^<>]+)<|(?:content|alt|aria-label|title|placeholder)="([^"]*)"')

_used = set()


def _sub(text, pairs, used=None):
    for i, (old, new) in enumerate(pairs):
        if isinstance(old, re.Pattern):
            text, n = old.subn(new, text)
        else:
            n = text.count(old)
            text = text.replace(old, new)
        if n and used is not None:
            used.add(i)
    return text


def apply(html):
    return _sub(html, PAIRS, _used)


def check(html, name):
    body = re.sub(r'<(script|style)\b.*?</\1>', '', html, flags=re.S)
    for m in _TEXT.finditer(body):
        text = m.group(1) or m.group(2) or ''
        hit = LEFT.search(text)
        if hit:
            raise ValueError(f'{name}: "clinic"/"specialist" wording left: {text.strip()[:160]!r}')


def unused():
    return [getattr(PAIRS[i][0], 'pattern', PAIRS[i][0]) for i in range(len(PAIRS)) if i not in _used]


# ---- assets: the search index (shown in the search box and on search.html) and two scripts
INDEX_PAIRS = [
    (' · Only in the UAE', ''),
    ('a specialist visit', 'an assessment'),
    ('Brands we carry, tried on in store', 'Brands we carry'),
    ('Frames and sunglasses, tried on in store', 'Frames and sunglasses'),
    ('Contact lenses or lens care, offered in store', 'Contact lenses and lens care'),
    ('Spectacle lenses fitted in store', 'Spectacle lenses made to your prescription'),
    ('Tried on in store', 'Premium eyewear brands'),
]
SCRIPT_PAIRS = {
    'search.js': [("'Services & clinic'", "'Services'"),
                  ("'الخدمات والعيادة'", "'الخدمات'"),
                  ("(AR?'العيادة':'Clinic')", "(AR?'العناية بالبصر':'Vision care')"),
                  ("clinic:'العيادة التخصصية'", "clinic:'العناية بالبصر'"),
                  ("clinic:'Specialist clinic'", "clinic:'Vision care'")],
    'app.js': [('Frames and specialist lenses are fitted in store.', 'Frames and custom lenses are available at our stores.')],
}
_DISPLAY = ('title', 'body', 'q', 'a')


def _fix_strings(node):
    if isinstance(node, dict):
        return {k: (_sub(v, INDEX_PAIRS) if k in _DISPLAY and isinstance(v, str) else _fix_strings(v))
                for k, v in node.items()}
    if isinstance(node, list):
        return [_fix_strings(v) for v in node]
    return node


def patch_assets(assets):
    path = os.path.join(assets, 'search-index.json')
    data = _fix_strings(json.load(open(path, encoding='utf-8')))
    for doc in data['docs']:
        for k in _DISPLAY:
            hit = LEFT.search(doc.get(k) or '') or re.search(r'Only in the UAE| in store$', doc.get(k) or '')
            if hit:
                raise ValueError(f'search index: old wording left in {k}: {doc.get(k)!r}')
    json.dump(data, open(path, 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, separators=(',', ':'))
    for name, pairs in SCRIPT_PAIRS.items():
        p = os.path.join(assets, name)
        src = open(p, encoding='utf-8').read()
        for old, new in pairs:
            if old not in src:
                raise ValueError(f'{name}: {old!r} not found')
            src = src.replace(old, new)
        open(p, 'w', encoding='utf-8', newline='\n').write(src)
