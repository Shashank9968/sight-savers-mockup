"""Mention the three stores only where they matter: the stores page, booking, the About story, and the home page's
store cards and FAQ. Everywhere else the store list is removed or replaced with a plain line.

Each rule is (pages, old, new). A rule that no longer matches raises an error, so changes to the source are noticed.
"""
import re

ALL = None                     # every page except stores and book
TEAM_PAGES = ('keratoconus', 'low-vision', 'myopia-control', 'ortho-k', 'vision-therapy')
LNK = '<a class="lnk" href="{}stores.html">{}</a>'.format

EN = [
    # "At a glance": the "Where" item on the specialist pages
    (ALL, '<div><dt>Where</dt><dd>Al Karama, BurJuman or DIP</dd></div>', ''),
    (TEAM_PAGES, ', working across our three Dubai stores.', '.'),
    (('contact-lenses',), 'An exam, trial lenses and a how-to lesson, at any of our three Dubai stores.',
     'An exam, trial lenses and a how-to lesson.'),
    (('scleral-lenses',), 'or book an assessment at any of our three stores.', 'or book an assessment.'),
    (('eyewear',), 'Explore our eyewear brands in store at Al Karama, BurJuman or Dubai Investment Park.',
     'Explore our eyewear brands in store.'),
    (('eyewear',), re.compile(r'<ul class="info-stores">.*?</ul>', re.S),
     '<p class="info-find">' + LNK('', 'Store addresses and opening hours') + '</p>'),
    (('coloured',), 'Al Karama · BurJuman · Dubai Investment Park <span aria-hidden="true">→</span>', 'Find a store'),
    (('specialty',), '<span>Al Karama · BurJuman · Dubai Investment Park</span>', ''),
    (('about',), 'Since 2000 · Al Karama · BurJuman · DIP', 'About us'),
    (('about',), 'Eye exams, specialty vision care and eyewear, in three Dubai stores.',
     'Eye exams, specialty vision care and eyewear.'),
    (('about', 'index'), 'Book an eye exam at any of our three stores, or message us on WhatsApp.',
     'Book an eye exam, or message us on WhatsApp.'),
    (('index',), '<li>Al Karama · BurJuman · Dubai Investment Park</li>', '<li>Eye tests by licensed optometrists</li>'),
    (('index',), '<b>Optical frames</b>Al Karama · BurJuman · DIP', '<b>Optical frames</b>Try them on in store'),
    (('index',), '<b>Book a lens exam</b>Al Karama · BurJuman · DIP', '<b>Book a lens exam</b>With an optometrist'),
    (('index',), 'Eye care across three Dubai stores, since 2000.', 'Eye care in Dubai, since 2000.'),
    (('index',), '<use href="#i-store"/></svg><b>Three Dubai stores</b><span>Al Karama · BurJuman · Dubai Investment Park</span>',
     '<use href="#i-eye"/></svg><b>Licensed optometrists</b><span>Eye tests and lens fittings</span>'),
]

AR = [
    (ALL, '<div><dt>أين</dt><dd>الكرامة أو برجمان أو مجمع دبي للاستثمار</dd></div>', ''),
    (TEAM_PAGES, '، يعمل في فروعنا الثلاثة في دبي.', '.'),
    (('contact-lenses',), 'فحص وعدسات تجريبية ودرس عملي، في أي من فروعنا الثلاثة في دبي.', 'فحص وعدسات تجريبية ودرس عملي.'),
    (('scleral-lenses',), 'أو احجز تقييماً في أي من فروعنا الثلاثة.', 'أو احجز تقييماً.'),
    (('eyewear',), 'تعرّف على علامات النظارات لدينا في فروع الكرامة أو برجمان أو مجمع دبي للاستثمار.',
     'تعرّف على علامات النظارات لدينا في فروعنا.'),
    (('eyewear',), re.compile(r'<ul class="info-stores">.*?</ul>', re.S),
     '<p class="info-find">' + LNK('', 'عناوين الفروع وساعات العمل') + '</p>'),
    (('coloured',), 'الكرامة · برجمان · مجمع دبي للاستثمار <span aria-hidden="true">←</span>', 'اعثر على فرع'),
    (('specialty',), '<span>الكرامة · برجمان · مجمع دبي للاستثمار</span>', ''),
    (('about',), 'منذ عام 2000 · الكرامة · برجمان · مجمع دبي للاستثمار', 'من نحن'),
    (('about',), 'فحوصات النظر والرعاية التخصصية والنظارات، في ثلاثة فروع في دبي.', 'فحوصات النظر والرعاية التخصصية والنظارات.'),
    (('about', 'index'), 'احجز فحص نظر في أي من فروعنا الثلاثة، أو راسلنا عبر واتساب.', 'احجز فحص نظر، أو راسلنا عبر واتساب.'),
    (('index',), '<li>الكرامة · برجمان · مجمع دبي للاستثمار</li>', '<li>فحوصات نظر يجريها أخصائيو بصريات مرخّصون</li>'),
    (('index',), '<b>الإطارات الطبية</b>الكرامة · برجمان · مجمع دبي للاستثمار', '<b>الإطارات الطبية</b>جرّبها في الفرع'),
    (('index',), '<b>احجز فحص العدسات</b>الكرامة · برجمان · مجمع دبي للاستثمار', '<b>احجز فحص العدسات</b>مع أخصائي بصريات'),
    (('index',), 'رعاية العيون في ثلاثة فروع في دبي، منذ 2000.', 'رعاية العيون في دبي، منذ 2000.'),
    (('index',), '<use href="#i-store"/></svg><b>ثلاثة فروع في دبي</b><span>الكرامة · برجمان · مجمع دبي للاستثمار</span>',
     '<use href="#i-eye"/></svg><b>أخصائيو بصريات مرخّصون</b><span>فحوصات النظر وتركيب العدسات</span>'),
]

KEEP = {'stores', 'book'}


def apply(html, key, ar):
    if key in KEEP:
        return html
    for pages, old, new in (AR if ar else EN):
        if pages is not ALL and key not in pages:
            continue
        if isinstance(old, str):
            if pages is not ALL and old not in html:
                raise ValueError(f'trim_stores: {key} ({"ar" if ar else "en"}): not found: {old[:60]}')
            html = html.replace(old, new)
        else:
            html, n = old.subn(new, html)
            if not n:
                raise ValueError(f'trim_stores: {key}: pattern not found: {old.pattern[:60]}')
    return html
