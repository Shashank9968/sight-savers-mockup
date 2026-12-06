"""Professional wording (EN + AR). Runs on every page after the other fixes.

The theme's copy leaned on small "in store" / "in person" tags and casual headings ("Lenses, fitted properly.",
"Clinic-grade, carried out by an optometrist."). This swaps them for wording in the style of leading optician sites
(Vision Express, Specsavers, Magrabi, Yateem, LensCrafters): plain service names as headings ("Book an eye test",
"Contact lenses at ...", "Coloured contact lenses", "Our brands", "Find your nearest store"), and visits described
as booking an eye test or finding a store rather than "in store" tags:
- small labels: "Eye tests · in store" -> "Eye tests", "Specialist clinic · Assessed in store" -> "Specialist clinic", ...
- hero headings and sublines on Contact lenses, Coloured lenses, Eye tests, Eyewear, Scleral lenses and Stores
- menu cards, home page section and card labels, About pillars, specialist page notes.

Each pair must be found on at least one page (unused() lists those that were not), and check() stops the build if
one of the dropped tags is still on a page.
"""
import re

PAIRS = [
    # ---- small labels (menu, hero eyebrows)
    ('>Eye tests · in store<', '>Eye tests<'),
    ('>فحوصات النظر · في الفرع<', '>فحوصات النظر<'),
    ('>Specialist clinic · Assessed in store<', '>Specialist clinic<'),
    (re.compile(r'>العيادة التخصصية · \S+ في الفرع<'), '>العيادة التخصصية<'),
    ('>Specialist clinic · in store<', '>Specialist clinic<'),
    ('>العيادة التخصصية · في الفرع<', '>العيادة التخصصية<'),
    ('>Try before you choose<', '>Eyewear<'),
    ('>جرّب قبل أن تختار<', '>النظارات<'),
    ('>Stores · Dubai since 2000<', '>Our stores<'),
    ('>الفروع · دبي منذ عام 2000<', '>فروعنا<'),
    ('>Three stores · Dubai<', '>Our stores<'),
    ('>ثلاثة فروع · دبي<', '>فروعنا<'),
    ('id="mh-eyewear-0">In store<', 'id="mh-eyewear-0">Shop by brand<'),
    ('id="mh-eyewear-0">في الفرع<', 'id="mh-eyewear-0">تسوّق حسب العلامة<'),
    ('<span class="mono">In store</span>', '<span class="mono">Shop by brand</span>'),
    ('<span class="mono">في الفرع</span>', '<span class="mono">تسوّق حسب العلامة</span>'),
    # ---- menu cards
    ('>Clinic-grade eye tests.<', '>Comprehensive eye tests.<'),
    ('>فحوصات نظر بمستوى عيادي.<', '>فحوصات نظر شاملة.<'),
    ('>Specialty lenses, fitted in person.<', '>Specialist contact lenses.<'),
    ('>عدسات تخصصية، تُركَّب شخصياً.<', '>عدسات لاصقة تخصصية.<'),
    ('>Try them on in store.<', '>Premium eyewear brands.<'),
    ('>جرّبها في الفرع.<', '>علامات نظارات فاخرة.<'),
    ('>Eye tests and fittings in every store.<', '>Find your nearest store.<'),
    ('>فحوصات نظر وتركيب في كل فرع.<', '>اعثر على أقرب فرع.<'),
    ('>Try frames and have contact lenses fitted in person.<', '>Al Karama, BurJuman and Dubai Investment Park.<'),
    ('>جرّب الإطارات وركّب العدسات اللاصقة شخصياً.<', '>الكرامة وبرجمان ومجمع دبي للاستثمار.<'),
    # ---- hero headings
    ('Lenses, <em>fitted properly</em>.', 'Contact lenses at <em>Sight Savers</em>.'),
    (re.compile(r'عدسات، ت\S* <em>بشكل صحيح</em>\.'), 'العدسات اللاصقة لدى <em>سايت سيفرز</em>.'),  # marks in either order
    ('Clinic-grade, carried out by an <em>optometrist</em>.', 'Book an <em>eye test</em>.'),
    ('بمستوى عيادي، يجريه <em>أخصائي</em> بصريات.', 'احجز <em>فحص نظر</em>.'),
    ('Designer frames in Dubai, <em>tried in person</em>', 'Premium eyewear <em>brands</em>'),
    (re.compile(r'إطارات \S+ في دبي، \S+ <em>شخصياً</em>'), 'علامات نظارات <em>فاخرة</em>'),
    ('See the colour on <em>your eye</em>.', 'Coloured <em>contact lenses</em>.'),
    ('شاهد اللون <em>على عينك</em>.', 'العدسات اللاصقة <em>الملونة</em>.'),
    ('Keratoconus making everything <em>blurry</em>?', 'Scleral <em>contact lenses</em>.'),
    ('هل تجعل القرنية المخروطية كل شيء <em>ضبابياً</em>؟', 'العدسات <em>السكليرالية</em>.'),
    ('Three clinics. <em>One standard.</em>', 'Find your nearest <em>store</em>.'),
    ('ثلاث عيادات. <em>معيار واحد.</em>', 'اعثر على <em>أقرب فرع</em>.'),
    # ---- hero sublines (plain substrings, so the meta description follows)
    ('Every test is carried out by an optometrist, with the result explained to you. Book a visit or message us on WhatsApp.',
     'Our optometrists choose the tests that are right for you and explain your results.'),
    ('يجري كل فحص أخصائي بصريات، مع شرح النتيجة لك. احجز زيارة أو راسلنا عبر واتساب.',
     'يختار أخصائيو البصريات لدينا الفحوصات المناسبة لك ويشرحون لك النتائج.'),
    ('Explore our eyewear brands in store. Try each frame on, see how it sits, and choose with confidence.',
     'Prescription glasses and sunglasses from leading designer brands.'),
    ('تعرّف على علامات النظارات لدينا في فروعنا. جرّب كل إطار، وتأكد من ملاءمته، واختر بثقة.',
     'نظارات طبية وشمسية من أبرز العلامات العالمية.'),
    ('We fit coloured lenses from Alcon, Rosa Belle and Sama Lenses, with or without power. Visit a store or message us.',
     'Enhance your natural eye colour or change it completely, with lenses from Alcon, Rosa Belle and Sama Lenses, with or without a prescription.'),
    ('<p class="shx-sub">نركّب عدسات ملونة من ', '<p class="shx-sub">عزّز لون عينيك الطبيعي أو غيّره بالكامل، بعدسات من '),
    ('، بدرجة أو من دون درجة. زُر فرعاً أو راسلنا.', '، بقياس أو من دون قياس.'),
    ('Eye tests, contact lens fittings and frame styling in every store. Try frames and sunglasses in person.',
     'Eye tests, contact lens fittings and eyewear at Al Karama, BurJuman and Dubai Investment Park.'),
    ('فحوصات نظر وتركيب عدسات لاصقة وتنسيق إطارات في كل فرع. جرّب الإطارات والنظارات الشمسية شخصياً.',
     'فحوصات النظر وتركيب العدسات اللاصقة والنظارات في الكرامة وبرجمان ومجمع دبي للاستثمار.'),
    # ---- home page
    ('<b class="hq-np">In store</b>', '<b class="hq-np">Price on request</b>'),
    ('<b class="hq-np">في الفرع</b>', '<b class="hq-np">السعر عند الطلب</b>'),
    ('<span class="mono">In our stores</span><h2 class="d2" id="h-cat">Try it on in person.</h2>',
     '<span class="mono">Shop by category</span><h2 class="d2" id="h-cat">Glasses, sunglasses and contact lenses.</h2>'),
    ('<span class="mono">في فروعنا</span><h2 class="d2" id="h-cat">جرّبها بنفسك.</h2>',
     '<span class="mono">تسوّق حسب الفئة</span><h2 class="d2" id="h-cat">النظارات الطبية والشمسية والعدسات اللاصقة.</h2>'),
    ('<b>Optical frames</b>Try them on in store', '<b>Optical frames</b>Premium brands'),
    ('<b>الإطارات الطبية</b>جرّبها في الفرع', '<b>الإطارات الطبية</b>علامات فاخرة'),
    ('<h3>Choose in store</h3><p>Try frames, sunglasses and contact lenses with our team.</p>',
     '<h3>Choose your eyewear</h3><p>Our team helps you choose frames, sunglasses or contact lenses.</p>'),
    ('<h3>اختر في الفرع</h3><p>جرّب الإطارات والنظارات الشمسية والعدسات اللاصقة مع فريقنا.</p>',
     '<h3>اختر نظارتك</h3><p>يساعدك فريقنا على اختيار الإطارات أو النظارات الشمسية أو العدسات اللاصقة.</p>'),
    ('Clinic-grade tests by licensed optometrists, results explained.',
     'Comprehensive tests by licensed optometrists, with results explained.'),
    ('فحوصات بمستوى عيادي يجريها', 'فحوصات شاملة يجريها'),
    ('>Brands in store<', '>Our brands<'),
    ('>علامات في الفرع<', '>علاماتنا<'),
    ('And many more in store', 'View all brands'),
    ('وغيرها الكثير في فروعنا', 'عرض كل العلامات'),
    # ---- eyewear, coloured, contact lenses
    ('>Come and try them on.<', '>Find your nearest store.<'),
    ('>تعال وجرّبها.<', '>اعثر على أقرب فرع.<'),
    ('>Try colours in store.<', '>Book a lens exam first.<'),
    ('>جرّب الألوان في الفرع.<', '>احجز فحص العدسات أولاً.<'),
    ('>Try colours in store so the look and the fit are right before you take them home.<',
     '>Coloured lenses are medical devices, so we check your eyes and the fit before you take them home.<'),
    ('>جرّب الألوان في الفرع حتى يكون الشكل والملاءمة مناسبين قبل أن تأخذها معك.<',
     '>العدسات الملونة أجهزة طبية، لذلك نفحص عينيك ونتحقق من الملاءمة قبل أن تأخذها معك.<'),
    ('With or without power. Try them in store so the colour and fit are right.',
     'With or without a prescription.'),
    ('بدرجة أو من دون درجة. جرّبها في الفرع حتى يكون اللون والملاءمة مناسبين.', 'بقياس أو من دون قياس.'),
    ('Colour and fit are personal, so you try them on in store first.', 'Enhance your natural colour or change it completely.'),
    ('اللون والملاءمة أمران شخصيان، لذلك تجرّبها في الفرع أولاً.', 'عزّز لونك الطبيعي أو غيّره بالكامل.'),
    # ---- about
    ('and glasses and sunglasses fitted in store.', 'and a curated range of glasses and sunglasses.'),
    ('والنظارات التي تُختار وتُضبط في الفرع.', 'وتشكيلة مختارة من النظارات.'),
    ('<h3>Eyewear, in store</h3>', '<h3>Eyewear</h3>'),
    ('Glasses, sunglasses and ophthalmic lenses, tried on and fitted in store.',
     'Glasses, sunglasses and ophthalmic lenses, fitted and adjusted by our opticians.'),
    ('نظارات طبية وشمسية وعدسات طبية، تُختار وتُضبط في الفرع.', 'نظارات طبية وشمسية وعدسات طبية، يضبطها أخصائيو البصريات لدينا.'),
    # ---- specialist pages
    ('for misshapen or very dry eyes, fitted and checked in person.', 'for misshapen or very dry eyes.'),
    (re.compile(r'والصلبة، \S+ \S+ شخصياً\.'), 'والصلبة.'),
    ('>Fitted and followed up in store<', '>Fitted and followed up by our specialists<'),
    (re.compile(r'>ت\S+ وت\S+ في الفرع<'), '>تُركَّب وتُتابَع على يد أخصائيينا<'),
    ('fitted and followed up in store by our own optometrists', 'fitted and followed up by our own optometrists'),
    ('وتُتابَع في الفرع على يد', 'وتُتابَع على يد'),
    ('ويُتابَع في الفرع على يد', 'ويُتابَع على يد'),
    ('designed and fitted for your eyes in store.', 'designed and fitted for your eyes.'),
    ('وتُركَّب لعينيك في الفرع.', 'وتُركَّب لعينيك.'),
]

_used = set()

# tags that must not come back (visible text only is checked: scripts and styles are skipped)
LEFT = re.compile(r'· (?:Assessed )?in store|fitted properly|Clinic-grade|in person\b|>In store<|Try them on in store'
                  r'|· [^<]*في الفرع<|بشكل صحيح</em>|شخصياً</em>|بمستوى عيادي|>في الفرع<', re.I)


def apply(html):
    for i, (old, new) in enumerate(PAIRS):
        if isinstance(old, re.Pattern):
            html, n = old.subn(new, html)
        else:
            n = html.count(old)
            html = html.replace(old, new)
        if n:
            _used.add(i)
    return html


def check(html, name):
    text = re.sub(r'<(script|style)\b.*?</\1>', '', html, flags=re.S)
    m = LEFT.search(text)
    if m:
        raise ValueError(f'{name}: old wording still on the page: {text[m.start() - 80:m.end() + 40]!r}')


def unused():
    """Pairs that matched no page: the theme text changed, so the pair needs updating."""
    return [getattr(PAIRS[i][0], 'pattern', PAIRS[i][0]) for i in range(len(PAIRS)) if i not in _used]
