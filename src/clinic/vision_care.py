"""No "specialty" / "specialist" naming for the business (EN + AR): DHA may object to it, so the section is "Vision care".

  Specialties / Specialty care / Specialist clinic -> Vision care (العناية بالبصر)
  Specialty products (menu)                       -> Lenses & aids
  specialty lenses / specialty contact lenses     -> custom lenses / custom contact lenses
  "Book a specialty assessment" and similar       -> plain "Book an assessment"

This covers visible text, the prefilled WhatsApp messages (data-wa and the encoded link) and the home page topic
switcher script. The page address stays specialty.html so old links keep working. Descriptive words such as "special
lenses" or "specially designed" and the award name "Specialist Stores" are fine and stay.

apply() runs on every page after no_clinic; check() stops the build if any of the old naming comes back.
"""
import re
from urllib.parse import quote

EN = [
    # home page topic switcher (title and link under the "Struggling to see" chip)
    ("clinic:['Specialist clinic','specialty.html','All services']",
     "clinic:['Vision care','specialty.html','See all vision care']"),
    # WhatsApp message prefilled by "Ask us on WhatsApp"
    ('I have a question for the specialist clinic.', 'I have a question about vision care.'),
    ('I%20have%20a%20question%20about%20specialty%20care.', 'I%20have%20a%20question%20about%20vision%20care.'),
    # menus and section names
    ('>Specialties<', '>Vision care<'),
    ('All specialties', 'See all vision care'),
    ('Specialties:', 'Vision care:'),
    ('>Specialty products<', '>Lenses &amp; aids<'),
    ('>Specialty lenses<', '>Custom lenses<'),
    ('Specialty contact lenses', 'Custom contact lenses'),
    ('<h3>Specialty vision</h3>', '<h3>Vision care</h3>'),
    ('>Specialty assessments<', '>Further assessments<'),
    # sentences
    ('A dedicated team of optometrists with a special interest in complex and specialty cases.',
     'A dedicated team of optometrists experienced in complex cases.'),
    ('specialty vision care', 'vision care'),
    ('Specialty care', 'Vision care'),
    ('specialty care', 'vision care'),
    ('Specialty rigid or scleral lenses', 'Custom rigid or scleral lenses'),
    ('specialty lenses', 'custom lenses'),
]

AR = [
    ("clinic:['العيادة التخصصية','specialty.html','كل الخدمات']",
     "clinic:['العناية بالبصر','specialty.html','اطّلع على العناية بالبصر']"),
    ('لدي سؤال عن العيادة التخصصية.', 'لدي سؤال عن العناية بالبصر.'),
    (quote('الرعاية التخصصية.'), quote('العناية بالبصر.')),
    ('>التخصصات<', '>العناية بالبصر<'),
    ('كل التخصصات', 'اطّلع على العناية بالبصر'),
    ('التخصصات:', 'العناية بالبصر:'),
    ('منتجات تخصصية', 'العدسات والوسائل المساعدة'),
    ('عدسات لاصقة تخصصية', 'عدسات لاصقة مخصّصة'),
    ('العدسات التخصصية', 'العدسات المخصّصة'),
    ('عدسات تخصصية', 'عدسات مخصّصة'),
    ('السكليرالية المتخصصة', 'السكليرالية المخصّصة'),
    ('أخصائيو البصريات التخصصيون لدينا.', 'أخصائيو البصريات لدينا.'),
    ('ذوي اهتمام خاص بالحالات المعقّدة والتخصصية.', 'ذوي خبرة في الحالات المعقّدة.'),
    ('احجز تقييماً تخصصياً', 'احجز موعد تقييم'),
    ('تقييمات تخصصية', 'تقييمات إضافية'),
    ('أو زيارة تخصصية', 'أو موعد تقييم'),
    ('احجز استشارة تخصصية', 'احجز استشارة'),
    ('ورعاية تخصصية', 'ورعاية بصرية'),
    ('الرعاية التخصصية', 'العناية بالبصر'),
]

PAIRS = EN + AR

# what must not come back: specialty / specialist (EN); تخصصي / التخصصات (AR, but not متخصص "specialised")
LEFT = re.compile(r'\bspecialt(?:y|ies)\b(?!\.html)|\bspecialists?\b|(?<!م)تخصص', re.I)
_TEXT = re.compile(r'>([^<>]+)<|(?:content|alt|aria-label|title|placeholder|data-wa)="([^"]*)"')
_INLINE = re.compile(r'<script>(.*?)</script>', re.S)
_used = set()


def apply(html):
    for i, (old, new) in enumerate(PAIRS):
        if old in html:
            _used.add(i)
            html = html.replace(old, new)
    return html


def check(html, name):
    body = re.sub(r'<(script|style)\b.*?</\1>', '', html, flags=re.S)
    texts = [m.group(1) or m.group(2) or '' for m in _TEXT.finditer(body)]
    texts += [re.sub(r"'[^']*\.html'", '', s) for s in _INLINE.findall(html)]       # inline scripts, minus addresses
    for text in texts:
        if LEFT.search(text):
            raise ValueError(f'{name}: "specialty" wording left: {text.strip()[:160]!r}')


def unused():
    return [PAIRS[i][0] for i in range(len(PAIRS)) if i not in _used]


def fix_index(data):
    """Search box entry for specialty.html: shown as "Vision care". Old words stay as search aliases, not shown."""
    def doc(d):
        if d.get('url') != 'specialty.html':
            return d
        return {**d, 'title': 'Vision care', 'body': 'Vision care',
                'aliases': [*d.get('aliases', []), 'vision care', 'eye care']}
    out = {**data, 'docs': [doc(d) for d in data['docs']]}
    for d in out['docs']:
        for k in ('title', 'body', 'q', 'a'):
            if LEFT.search(d.get(k) or ''):
                raise ValueError(f'search index: "specialty" wording left in {k}: {d.get(k)!r}')
    return out
