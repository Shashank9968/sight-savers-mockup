"""Copy changes after the pages are merged (EN + AR). Runs on every page before links are made relative.

- "My vision is still blurry": come in for a comprehensive eye examination (no direct jump to scleral lenses)
- "My child's short-sight keeps getting worse": Ortho-K, myopia control spectacles and contact lenses
- RevitalVision is replaced by vision therapy everywhere; the Vision therapy page is about eye exercises and prisms
- the home page eye test cards show no prices
- Prosthetic lenses join the contact lens menus (the item itself is in cl_page.py, #prosthetic)

check() stops the build if RevitalVision or an eye test price comes back.
"""
import os
import re

_RV = '<span class="info-nb" dir="ltr">RevitalVision</span>'
_OK = '<span class="info-nb" dir="ltr">Ortho-K</span>'

# ---- plain replacements: (old, new); every one must be used somewhere
PAIRS = [
    # finder, home page cards
    ('<small class="sv2-what">Scleral lenses: large, custom lenses that rest on the white of the eye.</small>',
     '<small class="sv2-what">Visit us for a comprehensive eye examination.</small>'),
    ('<small class="sv2-what">العدسات السكليرالية: عدسات كبيرة مفصّلة تستقر على بياض العين.</small>',
     '<small class="sv2-what">زُرنا لإجراء فحص نظر شامل.</small>'),
    ('<small class="sv2-what">Myopia control: slows how fast short-sightedness gets worse in children.</small>',
     '<small class="sv2-what">Ortho-K (orthokeratology), myopia control spectacles and myopia control contact lenses.'
     '</small>'),
    ('<small class="sv2-what">السيطرة على قصر النظر: تبطئ ازدياد قصر النظر لدى الأطفال.</small>',
     f'<small class="sv2-what">عدسات {_OK} (تقويم القرنية)، ونظارات وعدسات لاصقة للسيطرة على قصر النظر.</small>'),
    ('<small class="sv2-what">RevitalVision: a home computer programme that trains the brain to see sharper.</small>',
     '<small class="sv2-what">Vision therapy: eye exercises and prisms that help both eyes work together.</small>'),
    ('<small class="sv2-what">RevitalVision: برنامج حاسوبي منزلي يدرّب الدماغ على رؤية أحدّ.</small>',
     '<small class="sv2-what">العلاج البصري: تمارين للعين ومنشورات تساعد العينين على العمل معاً.</small>'),
    ('We offer scleral lenses, low vision aids and RevitalVision vision therapy.',
     'We offer scleral lenses, low vision aids, myopia control and vision therapy.'),
    ('نقدّم العدسات السكليرالية ومعينات ضعف البصر والعلاج البصري RevitalVision.',
     'نقدّم العدسات السكليرالية ومعينات ضعف البصر والسيطرة على قصر النظر والعلاج البصري.'),
    # finder, Vision care page answers
    ('<p>Some eyes have an uneven front surface that glasses can’t correct. A custom lens can give you clearer, '
     'steadier sight.</p>',
     '<p>Blurry vision has many causes, from an out-of-date prescription to changes in the health of the eye. '
     'A comprehensive eye examination finds the cause.</p>'),
    ('<p>لبعض العيون سطح أمامي غير منتظم لا تستطيع النظارات تصحيحه. ويمكن لعدسة مفصّلة أن تمنحك نظراً أوضح وأكثر '
     'ثباتاً.</p>',
     '<p>للرؤية الضبابية أسباب كثيرة، من وصفة نظارات قديمة إلى تغيّرات في صحة العين. ويكشف فحص النظر الشامل '
     'السبب.</p>'),
    ('<p>Training your eyes and brain at home can sharpen sight and contrast, with no surgery or medicine.</p>',
     '<p>Exercises guided by our optometrist can help your eyes work together better, with no surgery or '
     'medicine.</p>'),
    ('<p>تدريب عينيك ودماغك في المنزل يمكن أن يزيد حدّة النظر والتباين، من دون جراحة أو دواء.</p>',
     '<p>تمارين بإشراف أخصائي البصريات يمكن أن تساعد عينيك على العمل معاً بشكل أفضل، من دون جراحة أو دواء.</p>'),
    ('<p>There are ways to help slow it down, including lenses worn only overnight for clear daytime vision.</p>',
     '<p>There are several ways to help slow it down:</p><ul class="sv2-opts">'
     '<li><b>Ortho-K (orthokeratology)</b>: lenses worn overnight for clear vision during the day</li>'
     '<li><b>Myopia control spectacles</b>: glasses with lenses designed to slow short-sight</li>'
     '<li><b>Myopia control contact lenses</b>: soft lenses worn during the day</li></ul>'),
    ('<p>هناك طرق للمساعدة في إبطائه، منها عدسات تُرتدى ليلاً فقط لرؤية نهارية واضحة.</p>',
     '<p>هناك عدة طرق للمساعدة في إبطائه:</p><ul class="sv2-opts">'
     f'<li><b>{_OK} (تقويم القرنية)</b>: عدسات تُرتدى ليلاً لرؤية واضحة خلال النهار</li>'
     '<li><b>نظارات السيطرة على قصر النظر</b>: عدسات نظارات مصمّمة لإبطاء ازدياد قصر النظر</li>'
     '<li><b>عدسات لاصقة للسيطرة على قصر النظر</b>: عدسات ليّنة تُرتدى خلال النهار</li></ul>'),
    # Vision care page FAQ
    ('Is RevitalVision surgery or medication?', 'Is vision therapy surgery or medication?'),
    (f'هل {_RV} جراحة أو دواء؟', 'هل العلاج البصري جراحة أو دواء؟'),
    ('<p>Neither. It’s a computer-based visual training programme you do at home, in a series of short sessions. '
     'It works alongside your glasses or lenses, not instead of them.</p>',
     '<p>Neither. It uses eye exercises and, where they help, prisms in your glasses.</p>'),
    ('<p>لا هذا ولا ذاك. هو برنامج تدريب بصري على الحاسوب تؤديه في المنزل، في سلسلة من الجلسات القصيرة. ويعمل إلى '
     'جانب نظاراتك أو عدساتك، لا بدلاً منها.</p>',
     '<p>لا هذا ولا ذاك. يعتمد على تمارين للعين، ومنشورات في نظارتك عندما تكون مفيدة.</p>'),
    ('<p>There are options, such as special lenses worn overnight that gently reshape the eye for clear vision '
     'during the day. Our optometrist will check whether they suit your child.</p>',
     '<p>Yes. The options include Ortho-K (orthokeratology) lenses worn overnight, myopia control spectacles and '
     'myopia control contact lenses. Our optometrist will check which suits your child.</p>'),
    ('<p>هناك خيارات، مثل عدسات خاصة تُرتدى ليلاً وتعيد بلطف تشكيل العين لرؤية واضحة في النهار. وسيتحقق أخصائي '
     'البصريات مما إذا كانت تناسب طفلك.</p>',
     f'<p>نعم. تشمل الخيارات عدسات {_OK} (تقويم القرنية) الليلية، ونظارات وعدسات لاصقة للسيطرة على قصر النظر. '
     'وسيتحقق أخصائي البصريات مما يناسب طفلك.</p>'),
    # booking form service
    ('<h3>Vision therapy &amp; RevitalVision</h3>', '<h3>Vision therapy</h3>'),
    (f'<h3>العلاج البصري و{_RV}</h3>', '<h3>العلاج البصري</h3>'),
    # menu (home page topic switcher rail)
    ('>RevitalVision therapy</a></li>', '>Vision therapy</a></li>'),
    ('>علاج RevitalVision</a></li>', '>العلاج البصري</a></li>'),
    # header Book button (Arabic): a space between "احجز" and "زيارة", like "Book a visit"
    ('احجز<span class="t">زيارة</span>', 'احجز<span class="t">&nbsp;زيارة</span>'),
    # home page FAQ "How do I book?": no phone number in the text, no "confirmed on WhatsApp"
    ('Book online, or message us on WhatsApp at +971 56 710 3775. We confirm every request on WhatsApp.',
     'Book online, or message us on WhatsApp.'),
    ('احجز عبر الموقع، أو راسلنا عبر واتساب على <span dir="ltr">+971 56 710 3775</span>. نؤكّد كل طلب عبر واتساب.',
     'احجز عبر الموقع، أو راسلنا عبر واتساب.'),
    # Vision therapy page: about eye exercises and prisms
    ('RevitalVision: a home-based training programme of about 3 months, for lazy eye (amblyopia) and sight where '
     'faint details are hard to see.',
     'Eye exercises and prisms, guided by our optometrists, for lazy eye, double vision and eyes that don’t work well '
     'together.'),
    (f'{_RV}: برنامج تدريب منزلي لنحو 3 أشهر، للغمش (العين الكسولة) وضعف التباين.',
     'تمارين للعين ومنشورات بإشراف أخصائيي البصريات لدينا، للعين الكسولة وازدواج الرؤية وضعف التناسق بين العينين.'),
    ('RevitalVision : برنامج تدريب منزلي لنحو 3 أشهر، للغمش (العين الكسولة) وضعف التباين.',
     'تمارين للعين ومنشورات بإشراف أخصائيي البصريات لدينا، للعين الكسولة وازدواج الرؤية وضعف التناسق بين العينين.'),
    ('<li>Your vision feels low-contrast or washed out</li>',
     '<li>You see double, or one eye turns in or out</li><li>Your eyes tire quickly when reading, or words seem to '
     'move</li>'),
    ('<li>يبدو نظرك ضعيف التباين أو باهتاً</li>',
     '<li>ترى صورتين، أو تنحرف إحدى عينيك إلى الداخل أو الخارج</li><li>تتعب عيناك بسرعة عند القراءة، أو تبدو الكلمات '
     'كأنها تتحرك</li>'),
    ('<p>We check whether the programme suits you.</p>', '<p>We check how your eyes focus, aim and work together.</p>'),
    ('<p>نتحقق مما إذا كان البرنامج يناسبك.</p>', '<p>نفحص كيف تركّز عيناك وتتّجهان وتعملان معاً.</p>'),
    ('<span class="mono mx-when">Weeks 1–12</span><h3>Home training</h3><p>About 3 months of RevitalVision sessions '
     'at home.</p>',
     '<span class="mono mx-when">Following weeks</span><h3>Exercises and prisms</h3><p>Exercises in store and at '
     'home, and prisms in your glasses if they help.</p>'),
    (f'<span class="mono mx-when">الأسابيع 1-12</span><h3>تدريب منزلي</h3><p>نحو 3 أشهر من جلسات {_RV} في '
     'المنزل.</p>',
     '<span class="mono mx-when">الأسابيع التالية</span><h3>تمارين ومنشورات</h3><p>تمارين في الفرع وفي المنزل، '
     'ومنشورات في نظارتك إن كانت مفيدة.</p>'),
]

# ---- pattern replacements: (pattern, function(match, ar) -> new text)
_EXERCISES = (('Eye exercises', 'Exercises in store and at home that train the eyes to focus, aim and work together.'),
              ('تمارين العين', 'تمارين في الفرع وفي المنزل تدرّب العينين على التركيز والتوجّه والعمل معاً.'))
_EXAM = (('Visit us for a <a href="{up}eye-tests.html">comprehensive eye examination</a>. Our optometrist will check '
          'your eyes and explain the right option for you.'),
         ('زُرنا لإجراء <a href="{up}eye-tests.html">فحص نظر شامل</a>. سيفحص أخصائي البصريات عينيك ويشرح لك الخيار '
          'المناسب.'))
_MYOPIA = ('Read more about <a href="{up}myopia-control.html">myopia control</a>. Our optometrist will confirm what '
           'suits your child.',
           'اقرأ المزيد عن <a href="{up}myopia-control.html">السيطرة على قصر النظر</a>. وسيؤكّد أخصائي البصريات ما '
           'يناسب طفلك.')
_VT = ('Often helped by <a href="{up}vision-therapy.html">vision therapy</a>: eye exercises and prisms that help both '
       'eyes work together. Our optometrist will confirm what suits you.',
       'غالباً ما يساعد فيه <a href="{up}vision-therapy.html">العلاج البصري</a>: تمارين للعين ومنشورات تساعد العينين '
       'على العمل معاً. وسيؤكّد أخصائي البصريات ما يناسبك.')


# "Every request is confirmed on WhatsApp" and its Arabic versions
_CONFIRMED = re.compile(r'\s*(?:Every request is confirmed on WhatsApp\.|We confirm every request on WhatsApp\.|'
                        r'[^\s.<>"]+ كل طلب عبر واتساب\.)')        # AR: any verb (نؤكد / يُؤكَّد, marks in any order)

def _note(item, text):
    """The "Often helped by" note of one finder answer (details#item) -> text."""
    def fix(m, ar):
        up = '/ar/' if ar else '/'
        return m.group(1) + '<span>' + text[ar].format(up=up) + '</span>' + m.group(2)
    return (re.compile(r'(<details class="sv2-pc2" id="' + item + r'"[^>]*>.*?<p class="sv2-n">(?:<svg\b.*?</svg>)?)'
                       r'(?:<span>)?.*?(?:</span>)?(</p>)', re.S), fix)


PATTERNS = [
    _note('blurry', _EXAM),
    _note('lazy', _VT),
    _note('child', _MYOPIA),
    # Vision therapy page: the RevitalVision card becomes eye exercises
    (re.compile(r'<div class="cz-db"><h3>(?:(?!</div>).)*RevitalVision(?:(?!</div>).)*</div>', re.S),
     lambda m, ar: f'<div class="cz-db"><h3>{_EXERCISES[ar][0]}</h3><p>{_EXERCISES[ar][1]}</p></div>'),
    # home page: the RevitalVision row of the services list goes (vision therapy has its own row)
    (re.compile(r'<li><a class="cz-sv[^"]*" href="[^"]*vision-therapy\.html">(?:(?!</li>).)*RevitalVision'
                r'(?:(?!</li>).)*</li>', re.S), lambda m, ar: ''),
    # home page collection tiles (contact lenses, coloured lenses, Ray-Ban …): no 01–06 numbers
    (re.compile(r'(<span class="col-x">)<span class="mono">\d\d</span>'), lambda m, ar: m.group(1)),
    # no "Every request is confirmed on WhatsApp" line (home page, booking page and its description)
    (_CONFIRMED, lambda m, ar: ''),
    # home page eye test cards: no prices
    (re.compile(r'<b(?: class="hq-np")?>(?:AED \d+|Price on request|السعر عند الطلب)</b>'), lambda m, ar: ''),
]

FAQ = (
    [('How long does vision therapy take?',
      'It depends on the problem and how you respond. After the assessment, your optometrist will give you a plan and '
      'an expected timeline.'),
     ('Does it involve surgery or drops?',
      'No. Vision therapy uses eye exercises and, where they help, prisms in your glasses.'),
     ('Do I need to come in for every session?',
      'No. Many exercises are done at home. You come in for the assessment and regular progress checks.'),
     ('Is it suitable for children?',
      'Yes. Vision therapy can help children and adults. For a child whose short sight keeps getting worse, we also '
      'offer myopia control.'),
     ('Is it right for everyone?',
      'No. The assessment shows whether you are likely to benefit, and your optometrist will explain realistic goals '
      'before you start.')],
    [('كم يستغرق العلاج البصري؟',
      'يعتمد ذلك على المشكلة ومدى استجابتك. بعد التقييم، سيضع أخصائي البصريات خطة ومدة متوقعة.'),
     ('هل يتضمن جراحة أو قطرات؟',
      'لا. يعتمد العلاج البصري على تمارين للعين، ومنشورات في نظارتك عندما تكون مفيدة.'),
     ('هل عليّ الحضور لكل جلسة؟',
      'لا. تُؤدّى كثير من التمارين في المنزل، وتحضر للتقييم ولمراجعات دورية للتقدم.'),
     ('هل يناسب الأطفال؟',
      'نعم. يمكن أن يساعد العلاج البصري الأطفال والبالغين. وللطفل الذي يزداد قصر نظره سوءاً، نقدّم أيضاً السيطرة على '
      'قصر النظر.'),
     ('هل يناسب الجميع؟',
      'لا. يُظهر التقييم ما إذا كنت ستستفيد على الأرجح، وسيشرح أخصائي البصريات الأهداف الواقعية قبل البدء.')],
)
_FAQ = re.compile(r'(<section class="sec tight" id="faq"[^>]*>.*?<div class="faq">)(.*?)(</div></div></section>)', re.S)

PROSTHETIC = ('Prosthetic lenses', 'العدسات التعويضية')
_used = set()


def _faq(html, ar):
    def fix(m):
        icon = re.search(r'<button\b[^>]*>[^<]*(<svg.*?</svg>)', m.group(2), re.S)
        icon = icon.group(1) if icon else ''
        items = ''.join(f'<div class="q"><button type="button" aria-expanded="false" aria-controls="fq{i}" id="fb{i}">'
                        f'{q}{icon}</button><div id="fq{i}" role="region" aria-labelledby="fb{i}" hidden>{a}</div></div>'
                        for i, (q, a) in enumerate(FAQ[ar]))
        return m.group(1) + items + m.group(3)
    html, n = _FAQ.subn(fix, html, count=1)
    if not n:
        raise ValueError('care_copy: no FAQ on the vision therapy page')
    return html


def _prosthetic(html, ar):
    """Contact lens menus: Prosthetic lenses after Ortho-K (desktop) and after Coloured (phone)."""
    name = PROSTHETIC[ar]
    html = re.sub(r'(<ul aria-labelledby="mh-lenses-2">.*?<li><a href="([^"]*?)myopia-control\.html#ortho-k">.*?</li>)',
                  lambda m: m.group(1) + f'<li><a href="{m.group(2)}contact-lenses.html#prosthetic">{name}</a></li>',
                  html, count=1, flags=re.S)
    return re.sub(r'(<div class="acc-grp"><span class="mono">[^<]*</span>\s*<ul>(?:(?!</ul>).)*?'
                  r'<li><a href="([^"]*?)contact-lenses\.html#coloured">[^<]*</a></li>)',
                  lambda m: m.group(1) + f'\n<li><a href="{m.group(2)}contact-lenses.html#prosthetic">{name}</a></li>',
                  html, count=1, flags=re.S)


def _renumber(html):
    """Home page services list: 01, 02 … again after a row is removed."""
    def fix(m):
        n = iter(range(1, 100))
        return re.sub(r'(<span class="mono">)\d\d(</span>)', lambda k: f'{k.group(1)}{next(n):02d}{k.group(2)}',
                      m.group(0))
    return re.sub(r'<ul class="cz-svs">.*?</ul>', fix, html, flags=re.S)


def apply(html, rel):
    ar = rel.startswith('ar/')
    for i, (old, new) in enumerate(PAIRS):
        if old in html:
            _used.add(i)
            html = html.replace(old, new)
    for k, (pat, fix) in enumerate(PATTERNS):
        html, n = pat.subn(lambda m: fix(m, ar), html)
        if n:
            _used.add(('p', k))
    if rel.endswith('vision-therapy.html'):
        html = _faq(html, ar)
    if rel.endswith('index.html'):
        html = _renumber(html)
    return _prosthetic(html, ar)


def check(html, rel):
    if 'RevitalVision' in html:
        i = html.index('RevitalVision')
        raise ValueError(f'{rel}: RevitalVision left: {html[max(0, i - 80):i + 40]!r}')
    if re.search(r'\bAED \d|Price on request|السعر عند الطلب', html):
        raise ValueError(f'{rel}: eye test price left')
    if _CONFIRMED.search(html):
        raise ValueError(f'{rel}: "confirmed on WhatsApp" line left')
    if 'contact-lenses.html#prosthetic' not in html:
        raise ValueError(f'{rel}: no Prosthetic lenses link in the menu')


def unused():
    return ([PAIRS[i][0][:60] for i in range(len(PAIRS)) if i not in _used]
            + [PATTERNS[k][0].pattern[:60] for k in range(len(PATTERNS)) if ('p', k) not in _used])


def fix_index(data):
    """Search box text: no "confirmed on WhatsApp" line either."""
    def doc(d):
        return {k: (_CONFIRMED.sub('', v) if isinstance(v, str) else v) for k, v in d.items()}
    return {**data, 'docs': [doc(d) for d in data['docs']]}


# booking form, after a request is sent: "message or call", not WhatsApp
APP_JS = [('Our team will contact you on WhatsApp or by phone to confirm the time with you.',
           'Our team will message or call you to confirm the time.'),
          ('سيتواصل معك فريقنا عبر واتساب أو الهاتف لتأكيد الموعد معك.',
           'سيتواصل معك فريقنا برسالة أو اتصال لتأكيد الموعد.')]


def patch_assets(assets):
    path = os.path.join(assets, 'app.js')
    src = open(path, encoding='utf-8').read()
    for old, new in APP_JS:
        if old not in src:
            raise ValueError(f'app.js: {old!r} not found')
        src = src.replace(old, new)
    open(path, 'w', encoding='utf-8', newline='\n').write(src)
