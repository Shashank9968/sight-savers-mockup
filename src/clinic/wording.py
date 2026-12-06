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
    ('id="mh-eyewear-0">In store<', 'id="mh-eyewear-0">Browse by brand<'),
    ('id="mh-eyewear-0">في الفرع<', 'id="mh-eyewear-0">تصفّح حسب العلامة<'),
    ('<span class="mono">In store</span>', '<span class="mono">Browse by brand</span>'),
    ('<span class="mono">في الفرع</span>', '<span class="mono">تصفّح حسب العلامة</span>'),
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
     '<span class="mono">Browse by category</span><h2 class="d2" id="h-cat">Glasses, sunglasses and contact lenses.</h2>'),
    ('<span class="mono">في فروعنا</span><h2 class="d2" id="h-cat">جرّبها بنفسك.</h2>',
     '<span class="mono">تصفّح حسب الفئة</span><h2 class="d2" id="h-cat">النظارات الطبية والشمسية والعدسات اللاصقة.</h2>'),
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
    # ---- frame fitting is not free: no "free" claim (eye tests page row)
    ('<span class="mono">Frame fitting</span><span>Free with your frames</span>',
     '<span class="mono">Frame fitting</span><span>With our opticians</span>'),
    ('<span class="mono">تركيب الإطار</span><span>مجاناً مع إطاراتك</span>',
     '<span class="mono">تركيب الإطار</span><span>مع أخصائيي البصريات لدينا</span>'),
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

_MARKS = re.compile('[ً-ْ]+')


def _ar(text):
    """Arabic text as a regex that ignores the order of vowel marks (the theme stores them in either order)."""
    parts = _MARKS.split(text)
    return re.compile('[ً-ْ]*'.join(re.escape(p) for p in parts))


# specialist pages: plain section headings, as on leading optician sites ("Frequently asked questions",
# "Treatment options", "How it works") instead of slogans ("Three calm steps", "Mapped precisely, fitted precisely.")
PAIRS += [
    ('>Frequently asked.<', '>Frequently asked questions<'),
    (_ar('>الأسئلة المتكررة.<'), '>الأسئلة الشائعة<'),
    ('>Signs worth checking<', '>Common symptoms<'),
    (_ar('>علامات تستحق الفحص<'), '>الأعراض الشائعة<'),
    ('>When not to wait for an appointment<', '>When to seek urgent care<'),
    (_ar('>متى لا تنتظر موعداً<'), '>متى تحتاج إلى رعاية عاجلة<'),
    ('>Start with an assessment.<', '>Book a specialist assessment<'),
    (_ar('>ابدأ بتقييم.<'), '>احجز تقييماً تخصصياً<'),
    # scleral lenses
    ('Clear, comfortable vision can be possible with EyePal scleral lenses and fully custom freeform scleral lenses, '
     'fitted by our specialists.',
     'EyePal and fully custom freeform scleral lenses for irregular corneas, fitted by our specialist optometrists.'),
    (_ar('يمكن أن تصبح الرؤية الواضحة والمريحة ممكنة بعدسات '), 'عدسات '),
    (_ar(' السكليرالية والعدسات السكليرالية الحرة المفصّلة بالكامل، يركّبها أخصائيونا.'),
     ' السكليرالية والعدسات السكليرالية الحرة المفصّلة بالكامل للقرنيات غير المنتظمة، يركّبها أخصائيو البصريات لدينا.'),
    ('>A new, smooth optical surface.<', '>What are scleral lenses?<'),
    (_ar('>سطح بصري جديد وأملس.<'), '>ما هي العدسات السكليرالية؟<'),
    ('>When ordinary lenses have failed.<', '>Who scleral lenses can help<'),
    (_ar('>عندما لا تكفي العدسات العادية.<'), '>من تساعدهم العدسات السكليرالية<'),
    ('>From first scan to perfect fit.<', '>Your fitting, step by step<'),
    (_ar('>من أول مسح إلى الملاءمة الدقيقة.<'), '>التركيب، خطوة بخطوة<'),
    ('>Built on precise measurements.<', '>Corneal mapping technology<'),
    (_ar('>مبني على قياسات دقيقة.<'), '>تقنية مسح القرنية<'),
    ('>The scleral lenses we fit.<', '>Our scleral lenses<'),
    (_ar('>العدسات السكليرالية التي نركّبها.<'), '>عدساتنا السكليرالية<'),
    # keratoconus
    ('>Mapped precisely, fitted precisely.<', '>Corneal mapping technology<'),
    (_ar('>تُمسح بدقة، وتُركَّب بدقة.<'), '>تقنية مسح القرنية<'),
    # low vision
    ('If your sight stays weak even with glasses, special magnifying and telescope glasses help you read, see faces and '
     'get around.',
     'For sight that glasses alone cannot correct: magnifiers and telescopic glasses that help with reading, recognising '
     'faces and getting around.'),
    ('>Telescopic glasses that restore everyday tasks.<', '>Ocutech telescopic glasses<'),
    (_ar('>نظارات تلسكوبية تعيد المهام اليومية.<'), '>النظارات التلسكوبية<'),
    ('>Which telescope glasses suit which need.<', '>Compare the range<'),
    (_ar('>أي نظارات تلسكوبية تناسب أي حاجة.<'), '>قارن بين الطرازات<'),
    # myopia control
    ('Slow down how fast your child’s short-sightedness gets worse, not just correct it.',
     'Treatments that slow the progression of short-sightedness in children.'),
    (_ar('أبطئ سرعة ازدياد قصر نظر طفلك، لا تصحّحه فحسب.'), 'علاجات تبطئ تطوّر قصر النظر لدى الأطفال.'),
    ('>Three ways to slow it<', '>Treatment options<'),
    (_ar('>ثلاث طرق لإبطائه<'), '>خيارات العلاج<'),
    ('>Your visit, and what follows<', '>Your visit, step by step<'),
    (_ar('>زيارتك، وما يليها<'), '>زيارتك، خطوة بخطوة<'),
    # ortho-k
    ('Wear them while you sleep and see clearly all day, without glasses or daytime lenses.',
     'Lenses worn overnight for clear vision through the day, without glasses or daytime lenses.'),
    (_ar('ارتدها أثناء النوم وانظر بوضوح طوال اليوم، من دون نظارات أو عدسات نهارية.'),
     'عدسات تُرتدى ليلاً لتمنحك رؤية واضحة طوال اليوم، من دون نظارات أو عدسات نهارية.'),
    ('>Clear days, without surgery.<', '>Clear vision without surgery<'),
    (_ar('>أيام واضحة، من دون جراحة.<'), '>رؤية واضحة من دون جراحة<'),
    ('Get rid of your glasses and daytime contact lenses without surgery.',
     'Ortho-K can free you from glasses and daytime contact lenses, without surgery.'),
    # revitalvision, vision therapy
    ('A tested sight-training programme you do on a computer at home.',
     'A clinically tested vision-training programme, completed on a computer at home.'),
    ('>What patients can gain.<', '>Clinical results<'),
    (_ar('>ما يمكن أن يكتسبه المرضى.<'), '>النتائج السريرية<'),
    ('complete the a full course', 'complete a full course'),
    ('>Therapy for lazy eye, plus prisms.<', '>Lazy eye therapy and prisms<'),
    (_ar('>علاج للعين الكسولة، إضافة إلى المنشورات.<'), '>علاج العين الكسولة والمنشورات<'),
    # specialties overview
    ('>Which sounds like <span class="focus-word">you</span>?<', '>Find the right <span class="focus-word">care</span><'),
    (_ar('>أيّها يشبه حالتك؟<'), '>اختر الرعاية المناسبة<'),
    ('>Three calm <span class="focus-word">steps</span><', '>How it <span class="focus-word">works</span><'),
    (_ar('>ثلاث خطوات هادئة<'), '>كيف تتم العملية<'),
    ('>Let’s see what’s <span class="focus-word">possible</span>.<', '>Book a specialist <span class="focus-word">assessment</span><'),
    (_ar('>لنرَ ما هو ممكن.<'), '>احجز تقييماً تخصصياً<'),
]

_used = set()

# tags that must not come back (visible text only is checked: scripts and styles are skipped)
LEFT = re.compile(r'· (?:Assessed )?in store|fitted properly|Clinic-grade|in person\b|>In store<|Try them on in store'
                  r'|· [^<]*في الفرع<|بشكل صحيح</em>|شخصياً</em>|بمستوى عيادي|>في الفرع<'
                  r'|>Frequently asked\.<|Signs worth checking|Three calm|Mapped precisely|What patients can gain', re.I)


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
