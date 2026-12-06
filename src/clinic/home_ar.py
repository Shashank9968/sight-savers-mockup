"""Arabic home <main> for the clinic/ version: the same layout as the English home (oct17 home, no shop).

oct17's own Arabic home (ar.html) still has the older shop layout, so the English home is built and its text is
translated here. Brands, reviews, FAQ and the closing band come from the v1.3.0-1 Arabic home, already in Arabic.
Store and service names follow the wording on the v1.3.0-1 Arabic pages.
"""
import re

import home_en

AR = {
    'Dubai opticians since 2000': 'أخصائيو بصريات في دبي منذ 2000',
    'Every eye deserves a': 'كل عين تستحق',
    'specialist': 'أخصائياً',
    'Search': 'بحث',
    'Eye tests': 'فحوصات النظر',
    'Frames &amp; sunglasses': 'الإطارات والنظارات الشمسية',
    'Contact lenses': 'العدسات اللاصقة',
    'Struggling to see': 'أواجه صعوبة في الرؤية',
    'Winner, Best Optical Store (Boutique Stores, MENA) · You &amp; Eye Awards 2025':
        'الفائز بجائزة أفضل متجر بصريات (المتاجر المتخصصة، الشرق الأوسط وشمال أفريقيا) · You &amp; Eye Awards 2025',
    'Al Karama · BurJuman · Dubai Investment Park': 'الكرامة · برجمان · مجمع دبي للاستثمار',
    '2025 winner · Best Optical Store (Boutique Stores, MENA)': 'الفائز 2025 · أفضل متجر بصريات (المتاجر المتخصصة)',
    'Only in the UAE: sclerals, low vision aids, RevitalVision':
        'فقط في الإمارات: العدسات السكليرالية ومعينات ضعف البصر وRevitalVision',
    'Book an eye test': 'احجز فحص نظر',
    'All eye tests': 'كل فحوصات النظر',
    'Optometrist · 30 min': 'أخصائي بصريات · 30 دقيقة',
    'Comprehensive eye test': 'فحص نظر شامل',
    'Prescription, eye health, slit lamp': 'قياس النظر وصحة العين والمصباح الشقي',
    'Book': 'احجز',
    'Children · explained to you': 'للأطفال · مع شرح النتيجة لك',
    'Children’s eye test': 'فحص نظر للأطفال',
    'Gentle, for school-age children': 'فحص لطيف للأطفال في سن المدرسة',
    'In store': 'في الفرع',
    'Driving licence · 15 min': 'رخصة القيادة · 15 دقيقة',
    'RTA driving licence test': 'فحص نظر رخصة القيادة (RTA)',
    'For your Dubai licence': 'لرخصتك في دبي',
    'Contact lenses · 45 min': 'العدسات اللاصقة · 45 دقيقة',
    'Contact lens exam &amp; fitting': 'فحص وتركيب العدسات اللاصقة',
    'Trial lenses and a how-to lesson': 'عدسات تجريبية ودرس عملي',
    'Optical frames': 'الإطارات الطبية',
    'Al Karama · BurJuman · DIP': 'الكرامة · برجمان · مجمع دبي للاستثمار',
    'Brands we stock': 'العلامات التي نوفرها',
    'Book a frame fitting': 'احجز تركيب إطار',
    'With our opticians': 'مع أخصائيي البصريات لدينا',
    'Daily &amp; monthly lenses': 'عدسات يومية وشهرية',
    'Fitted in store': 'تُركَّب في الفرع',
    'Coloured lenses': 'العدسات الملونة',
    'With or without power': 'بقياس أو من دون قياس',
    'Book a lens exam': 'احجز فحص العدسات',
    'Only in the UAE': 'فقط في الإمارات',
    'When glasses aren’t': 'حين لا تكون النظارات',
    'enough': 'كافية',
    'Scleral lenses': 'العدسات السكليرالية',
    'Low vision aids': 'معينات ضعف البصر',
    'RevitalVision therapy': 'علاج RevitalVision',
    'Book a specialist consultation': 'احجز استشارة تخصصية',
    'Your visit': 'زيارتك',
    'How it': 'كيف',
    'works': 'تتم زيارتك',
    'Book a visit': 'احجز زيارة',
    'Online, by phone or on WhatsApp. Every request is confirmed on WhatsApp.':
        'عبر الموقع أو الهاتف أو واتساب. نؤكد كل طلب عبر واتساب.',
    'See an optometrist': 'قابل أخصائي البصريات',
    'Your eyes are tested and the result is explained to you.': 'نفحص عينيك ونشرح لك النتيجة.',
    'Choose in store': 'اختر في الفرع',
    'Try frames, sunglasses and contact lenses with our team.': 'جرّب الإطارات والنظارات الشمسية والعدسات اللاصقة مع فريقنا.',
    'Fitting &amp; aftercare': 'التركيب والمتابعة',
    'We fit and adjust everything, and see you again if anything changes.': 'نركّب كل شيء ونضبطه، ونراك مجدداً إذا تغيّر أي شيء.',
    'Specialist clinic': 'العيادة التخصصية',
    'Glasses not': 'النظارات غير',
    '? Start with what you’re noticing.': '؟ ابدأ بما تلاحظه.',
    'My vision is still blurry, even with new glasses.': 'ما يزال نظري ضبابياً، حتى مع نظارات جديدة.',
    'Scleral lenses: large, custom lenses that rest on the white of the eye.':
        'العدسات السكليرالية: عدسات كبيرة مفصّلة تستقر على بياض العين.',
    'I’ve been told I have keratoconus.': 'قيل لي إن لدي قرنية مخروطية.',
    'Scleral lenses for keratoconus: custom lenses that give the eye a new, smooth surface.':
        'العدسات السكليرالية للقرنية المخروطية: عدسات مفصّلة تمنح العين سطحاً جديداً أملس.',
    'My eyes are very dry, and normal lenses hurt.': 'عيناي جافتان جداً، والعدسات العادية تؤلم.',
    'Scleral lenses: large, custom lenses that keep the eye’s surface bathed in fluid.':
        'العدسات السكليرالية: عدسات كبيرة مفصّلة تُبقي سطح العين مغموراً بالسائل.',
    'Reading is hard, even with my glasses.': 'القراءة صعبة، حتى مع نظاراتي.',
    'Low vision aids: bioptic telescope glasses that help you use the sight you have.':
        'معينات ضعف البصر: نظارات منظار ثنائي تساعدك على استخدام ما لديك من نظر.',
    'I have a lazy eye that never fully improved.': 'لدي عين كسولة لم تتحسّن بالكامل قط.',
    'RevitalVision: a home computer programme that trains the brain to see sharper.':
        'RevitalVision: برنامج حاسوبي منزلي يدرّب الدماغ على رؤية أحدّ.',
    'My child’s short-sight keeps getting worse.': 'قصر نظر طفلي يزداد سوءاً باستمرار.',
    'Myopia control: slows how fast short-sightedness gets worse in children.':
        'السيطرة على قصر النظر: تبطئ ازدياد قصر النظر لدى الأطفال.',
    'Our specialists are the only ones in the UAE offering scleral lenses, low vision aids and RevitalVision vision therapy. '
    'You don’t need to know which you need. We’ll find the right option together.':
        'أخصائيونا هم الوحيدون في الإمارات الذين يقدّمون العدسات السكليرالية ومعينات ضعف البصر والعلاج البصري RevitalVision. '
        'لا تحتاج إلى معرفة ما يناسبك مسبقاً، فسنجد الخيار المناسب معاً.',
    'Book a specialist assessment': 'احجز تقييماً تخصصياً',
    'Ask us on WhatsApp': 'اسألنا عبر واتساب',
    'Clinic services': 'خدمات العيادة',
    'Eye care across three Dubai stores, since 2000.': 'رعاية العيون في ثلاثة فروع في دبي، منذ 2000.',
    'Comprehensive eye tests': 'فحوصات نظر شاملة',
    'Clinic-grade tests by licensed optometrists, results explained.': 'فحوصات بمستوى عيادي يجريها أخصائيو بصريات مرخّصون، مع شرح النتائج.',
    'RTA licence eye test': 'فحص نظر رخصة القيادة (RTA)',
    'The eye test for your UAE driving licence.': 'فحص النظر لرخصة القيادة في الإمارات.',
    'Large, custom lenses that rest on the white of the eye, for keratoconus and very dry eyes.':
        'عدسات كبيرة مفصّلة تستقر على بياض العين، للقرنية المخروطية والعيون الجافة جداً.',
    'Keratoconus care': 'رعاية القرنية المخروطية',
    'Mapping and specialist lenses for a cornea that has thinned and changed shape.':
        'تخطيط القرنية وعدسات تخصصية لقرنية رقّت وتغيّر شكلها.',
    'Ortho-K overnight lenses': 'عدسات Ortho-K الليلية',
    'Overnight lenses that reshape the eye so you see clearly by day, without glasses.':
        'عدسات تُرتدى ليلاً وتعيد تشكيل سطح العين، فترى بوضوح نهاراً من دون نظارات.',
    'Myopia control for children': 'السيطرة على قصر النظر لدى الأطفال',
    'Slows how fast short-sightedness gets worse in children.': 'تبطئ ازدياد قصر النظر لدى الأطفال.',
    'Bioptic telescope glasses that help you use the sight you have.': 'نظارات منظار ثنائي تساعدك على استخدام ما لديك من نظر.',
    'A home computer programme that trains the brain to see sharper, for adults with lazy eye.':
        'برنامج حاسوبي منزلي يدرّب الدماغ على رؤية أحدّ، للبالغين المصابين بالعين الكسولة.',
    'Vision therapy &amp; prisms': 'العلاج البصري والمنشورات',
    'Eye exercises and prisms for lazy eye, double vision and eye-teaming problems.':
        'تمارين للعين ومنشورات للعين الكسولة والرؤية المزدوجة وضعف تناسق العينين.',
    'Contact lens fitting': 'تركيب العدسات اللاصقة',
    'Daily, monthly, toric, multifocal and coloured lenses.': 'عدسات يومية وشهرية وتوريك ومتعددة البؤر وملونة.',
    'Eye tests by licensed optometrists': 'فحوصات نظر يجريها أخصائيون مرخّصون',
    'Genuine brands': 'علامات أصلية',
    'Licensed optometrists': 'أخصائيو بصريات مرخّصون',
    'In Dubai since 2000': 'في دبي منذ 2000',
    'In our stores': 'في فروعنا',
    'Try it on in person.': 'جرّبها بنفسك.',
    'Visit a store': 'زر أحد الفروع',
    'Daily, monthly &amp; toric': 'يومية وشهرية وتوريك',
    'Brands': 'علامات تجارية',
    'Sunglasses': 'النظارات الشمسية',
    'UV protection': 'حماية من الأشعة فوق البنفسجية',
    'Lens care': 'العناية بالعدسات',
    'Ray-Ban': '<span class="info-nb" dir="ltr">Ray-Ban</span>',
    'Sunglasses &amp; frames': 'نظارات شمسية وإطارات',
    'Solutions, cases, drops': 'محاليل وعلب وقطرات',
    'Frame-shape guide': 'دليل أشكال الإطارات',
    'Frames that': 'إطارات',
    'fit': 'تناسب',
    'your face.': 'وجهك.',
    'See frames': 'شاهد الإطارات',
    'Round face': 'الوجه المستدير',
    'Angular and rectangular frames add definition.': 'الإطارات الزاوية والمستطيلة تضيف تحديداً للملامح.',
    'Square face': 'الوجه المربع',
    'Round and oval frames soften strong lines.': 'الإطارات المستديرة والبيضاوية تليّن الخطوط الحادة.',
    'Oval face': 'الوجه البيضاوي',
    'Most shapes suit; try bold or oversized styles.': 'تناسبه معظم الأشكال؛ جرّب التصاميم الجريئة أو الكبيرة.',
    'Heart face': 'الوجه على شكل قلب',
    'Light, bottom-heavy or cat-eye frames balance.': 'الإطارات الخفيفة أو الأعرض من الأسفل أو عين القطة توازن الملامح.',
    'General styling guide. Try frames on in any of our three stores.': 'دليل عام للأناقة. جرّب الإطارات في أي من فروعنا الثلاثة.',
    'Since 2000': 'منذ 2000',
    'Dubai opticians': 'أخصائيو بصريات في دبي',
    'Winner, Best Optical Store': 'الفائز بجائزة أفضل متجر بصريات',
    'Boutique Stores, MENA · You &amp; Eye Awards 2025': 'المتاجر المتخصصة، الشرق الأوسط وشمال أفريقيا · You &amp; Eye Awards 2025',
    'Scleral lenses, low vision aids, RevitalVision': 'العدسات السكليرالية ومعينات ضعف البصر وRevitalVision',
    'Three Dubai stores': 'ثلاثة فروع في دبي',
    'Visit us': 'زورونا',
    'Three stores across': 'ثلاثة فروع في',
    'Dubai': 'دبي',
    'Near ADCB Metro': 'قرب مترو ADCB',
    'Al Karama': 'الكرامة',
    '7A Dubai Pyramids Building, Al Karama': '7A مبنى Dubai Pyramids، الكرامة',
    'Directions': 'الاتجاهات',
    'BurJuman Metro, mall parking': 'مترو برجمان، مواقف المجمع',
    'BurJuman': 'برجمان',
    'Level 3, next to MediPrime Pharmacy': 'الطابق 3، بجانب صيدلية MediPrime',
    'Free parking': 'مواقف مجانية',
    'Dubai Investment Park': 'مجمع دبي للاستثمار',
    'Shop R34, ground floor, near the Metro': 'محل R34، الطابق الأرضي، قرب المترو',
    'Man wearing glasses': 'رجل يرتدي نظارة',
    'Search the site': 'ابحث في الموقع',
    'Search eye tests, ‘keratoconus’, stores…': 'ابحث عن فحوصات النظر أو «القرنية المخروطية» أو الفروع…',
    'Choose what you need': 'اختر ما تحتاجه',
    'About us': 'نبذة عنا',
    'Eye tests and services': 'فحوصات النظر والخدمات',
    'Book: Comprehensive eye test': 'احجز: فحص نظر شامل',
    'Book: Children’s eye test': 'احجز: فحص نظر للأطفال',
    'Book: RTA driving licence test': 'احجز: فحص نظر رخصة القيادة',
    'Book: Contact lens exam and fitting': 'احجز: فحص وتركيب العدسات اللاصقة',
    'Ocutech telescope glasses, a low vision aid': 'نظارات Ocutech التلسكوبية، أحد معينات ضعف البصر',
    'Woman reading with a low vision aid': 'امرأة تقرأ بمساعدة معين ضعف البصر',
    'Why visit us': 'لماذا تزورنا',
    'Why Sight Savers': 'لماذا Sight Savers',
    # rail titles (also used by the chip script)
    'Frames & sunglasses': 'الإطارات والنظارات الشمسية',
    'About contact lenses': 'عن العدسات اللاصقة',
    'All services': 'كل الخدمات',
}
LATIN_KEEP = re.compile(r'^(AED \d+|Tom Ford · Prada · Giorgio Armani|\d+|0\d)$')


def tr(text):
    key = text.strip()
    if not key or not re.search('[A-Za-z]', key) or LATIN_KEEP.match(key):
        return text
    if key not in AR:
        raise KeyError('no Arabic for: %r' % key)
    return text.replace(key, AR[key])


def translate(m):
    parts = re.split(r'(<script>.*?</script>)', m, flags=re.S)       # leave script code alone
    for i in range(0, len(parts), 2):
        t = re.sub(r'>([^<>]+)<', lambda x: '>' + tr(x.group(1)) + '<', parts[i])
        parts[i] = re.sub(r'((?:alt|aria-label|placeholder)=")([^"]+)"', lambda x: x.group(1) + tr(x.group(2)) + '"', t)
    for i in range(1, len(parts), 2):                                 # chip script titles
        for en, _, more in home_en.RAIL.values():
            for s in (en, more):
                s = s.replace('&amp;', '&')
                parts[i] = parts[i].replace(repr(s), repr(AR.get(s) or AR[s.replace('&', '&amp;')]))
    return ''.join(parts)


def build(en_main, zip_ar_html):
    """en_main: the English home <main>; zip_ar_html: the rendered v1.3.0-1 Arabic home page."""
    zm = zip_ar_html[zip_ar_html.index('<main'):zip_ar_html.index('</main>') + 7]
    own, zip_part = en_main.split('<section class="hs" aria-labelledby="h-brands"', 1)
    brands = home_en.section(zm, '<section class="hs" aria-labelledby="h-brands"', '</section>') + '</section>'
    rest = zip_part.split('</section>', 1)[1]                 # after the English brands section
    mid, _ = rest.split('<section class="hs hs-rv"', 1)
    tail = ''.join(home_en.section(zm, s, '</section>') + '</section>'
                   for s in ('<section class="hs hs-rv"', '<section class="hs hs-faq"', '<section class="hs hs-close"'))
    main = translate(own) + brands + translate(mid) + tail + '</main>'
    # assets are one level up from ar/; page links stay inside ar/
    return main.replace('src="assets/', 'src="/theme/assets/').replace('srcset="assets/', 'srcset="/theme/assets/')
