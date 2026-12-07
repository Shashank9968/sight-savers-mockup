"""The contact lenses page body, redesigned (EN + AR).

Replaces the plain sections between the hero and "Related" with:
types beside a photo, daily vs monthly side by side, coloured lenses, brands grouped by use, the fitting as three
steps, and lens care tips (the #care anchor other pages already link to). It keeps the existing anchors
(#types #daily #monthly #toric #multifocal #brands #coloured #fitting) and the hero, Related and closing sections.
In Related, the coloured-lenses card is swapped for myopia control, so the portrait is not shown twice.
"""
import re

T = '/theme/assets/img/'
L = '/theme/assets/lenses/'
LTR = '<span class="info-nb" dir="ltr">{}</span>'.format
ICO = '<svg class="ico" aria-hidden="true" focusable="false"><use href="#{}"/></svg>'.format

TEXT = {
    'en': {
        'root': '/',
        'types_h': 'Types we fit',
        'types_lead': 'Every lens is fitted after an eye exam, so it suits your eyes and your day.',
        'apply_alt': 'A woman putting in a contact lens.',
        'types': [
            ('daily', 'Daily', 'Worn once and thrown away. A simple option if you prefer not to clean lenses.'),
            ('monthly', 'Bi-weekly &amp; monthly', 'Worn on a schedule and cleaned between uses.'),
            ('toric', 'Toric (astigmatism)', 'Made to correct astigmatism, when a standard lens isn’t enough.'),
            ('multifocal', 'Multifocal', 'For seeing both near and far, when reading starts to need a different power.'),
            ('', 'Coloured', 'With or without power. Try them in store so the colour and fit are right.'),
            ('prosthetic', 'Prosthetic', 'Custom-tinted lenses that match the other eye, to cover a scarred, injured or '
             'discoloured eye.'),
        ],
        'cmp_h': 'Daily or monthly?',
        'cmp_lead': 'Both correct your sight. The difference is how long each lens lasts and how you look after it.',
        'cmp': [
            ('Daily', [('Each lens lasts', 'One day'), ('Cleaning', 'None. A fresh pair every day'),
                       ('Case and solution', 'Not needed'), ('Often chosen for', 'Occasional wear, sport and travel')]),
            ('Bi-weekly &amp; monthly', [('Each lens lasts', 'Two weeks or a month'),
                                         ('Cleaning', 'Clean and store them in solution every night'),
                                         ('Case and solution', 'Needed. Use fresh solution each time'),
                                         ('Often chosen for', 'Wearing lenses most days')]),
        ],
        'cmp_note': 'Not sure? Your optometrist will help you choose at your exam.',
        'col_h': 'Coloured lenses',
        'col_eb': 'With or without power',
        'col_p': 'We fit coloured lenses from Alcon, Rosa Belle and Sama Lenses. Colour and fit are personal, '
                 'so you try them on in store first.',
        'col_alt': 'A portrait showing a blue coloured contact lens.',
        'col_btn': 'See coloured lenses',
        'br_h': 'Brands we offer',
        'br_lead': 'Lenses from leading makers, plus lens care and scleral lenses.',
        'brands': [
            ('Everyday lenses', ['Acuvue', 'Alcon', 'Bausch + Lomb', 'CooperVision'], '', ''),
            ('Coloured lenses', ['Alcon', 'Rosa Belle', 'Sama Lenses'], 'coloured.html', 'See coloured lenses'),
            ('Lens care', ['Menicon'], '', ''),
            ('Scleral lenses', ['EyePal'], 'scleral-lenses.html#brands', 'About EyePal lenses'),
        ],
        'fit_h': 'Your fitting',
        'fit_lead': 'An exam, trial lenses and a how-to lesson.',
        'steps': [('First visit', 'Eye exam', 'A contact lens exam with your optometrist, to check your eyes and prescription.'),
                  ('Same visit', 'Trial lenses', 'Try lenses before you choose, so you know how they feel.'),
                  ('Same visit', 'How-to lesson', 'We show you how to put lenses in, take them out and care for them.')],
        'care_h': 'Looking after your lenses',
        'care_lead': 'A few simple habits keep your eyes healthy.',
        'care': [('i-care', 'Clean hands', 'Wash and dry your hands before you touch your lenses.'),
                 ('i-shield', 'Keep water away', 'Don’t rinse lenses or the case in tap water, and take lenses out before swimming.'),
                 ('i-lens', 'Fresh solution', 'Use new solution every time. Never top up old solution.'),
                 ('i-moon', 'Not overnight', 'Take lenses out before you sleep, unless your optometrist says otherwise.')],
        'care_warn': 'If your eye turns red or painful, take the lens out and call us or see a doctor.',
    },
    'ar': {
        'root': '/ar/',
        'types_h': 'الأنواع التي نركّبها',
        'types_lead': 'نركّب كل عدسة بعد فحص للعين، لتناسب عينيك ويومك.',
        'apply_alt': 'امرأة تضع عدسة لاصقة.',
        'types': [
            ('daily', 'يومية', 'تُرتدى مرة وتُرمى. خيار بسيط إن كنت تفضّل عدم تنظيف العدسات.'),
            ('monthly', 'كل أسبوعين وشهرية', 'تُرتدى وفق جدول وتُنظَّف بين مرات الاستخدام.'),
            ('toric', 'توريك (استجماتيزم)', 'مصمّمة لتصحيح الاستجماتيزم، عندما لا تكفي العدسة القياسية.'),
            ('multifocal', 'متعددة البؤر', 'للرؤية القريبة والبعيدة، عندما تبدأ القراءة تحتاج إلى قوة مختلفة.'),
            ('', 'ملونة', 'بدرجة أو من دون درجة. جرّبها في الفرع حتى يكون اللون والملاءمة مناسبين.'),
            ('prosthetic', 'تعويضية', 'عدسات ملوّنة حسب الطلب تطابق العين الأخرى، لتغطية عين بها ندبة أو إصابة أو '
             'تغيّر في اللون.'),
        ],
        'cmp_h': 'يومية أم شهرية؟',
        'cmp_lead': 'كلاهما يصحّح النظر. الفرق في مدة استخدام العدسة وطريقة العناية بها.',
        'cmp': [
            ('يومية', [('مدة العدسة', 'يوم واحد'), ('التنظيف', 'لا حاجة. زوج جديد كل يوم'),
                       ('العلبة والمحلول', 'غير مطلوبين'), ('يختارها كثيرون لـ', 'الاستخدام من حين لآخر والرياضة والسفر')]),
            ('كل أسبوعين وشهرية', [('مدة العدسة', 'أسبوعان أو شهر'),
                                   ('التنظيف', 'تُنظَّف وتُحفظ في المحلول كل ليلة'),
                                   ('العلبة والمحلول', 'مطلوبان. استخدم محلولاً جديداً في كل مرة'),
                                   ('يختارها كثيرون لـ', 'ارتداء العدسات معظم الأيام')]),
        ],
        'cmp_note': 'لست متأكداً؟ سيساعدك أخصائي البصريات على الاختيار أثناء الفحص.',
        'col_h': 'العدسات الملونة',
        'col_eb': 'بدرجة أو من دون درجة',
        'col_p': 'نركّب عدسات ملونة من ' + LTR('Alcon') + ' و' + LTR('Rosa Belle') + ' و' + LTR('Sama Lenses') +
                 '. اللون والملاءمة أمران شخصيان، لذلك تجرّبها في الفرع أولاً.',
        'col_alt': 'صورة تظهر عدسة لاصقة ملونة زرقاء.',
        'col_btn': 'اطّلع على العدسات الملونة',
        'br_h': 'العلامات التي نوفرها',
        'br_lead': 'عدسات من أبرز الشركات المصنّعة، إلى جانب منتجات العناية والعدسات السكليرالية.',
        'brands': [
            ('عدسات الاستخدام المعتاد', ['Acuvue', 'Alcon', 'Bausch + Lomb', 'CooperVision'], '', ''),
            ('العدسات الملونة', ['Alcon', 'Rosa Belle', 'Sama Lenses'], 'coloured.html', 'اطّلع على العدسات الملونة'),
            ('العناية بالعدسات', ['Menicon'], '', ''),
            ('العدسات السكليرالية', ['EyePal'], 'scleral-lenses.html#brands', 'عن عدسات ' + LTR('EyePal')),
        ],
        'fit_h': 'جلسة التركيب',
        'fit_lead': 'فحص وعدسات تجريبية ودرس عملي.',
        'steps': [('الزيارة الأولى', 'الفحص', 'فحص للعدسات اللاصقة مع أخصائي البصريات للتحقق من عينيك ووصفتك.'),
                  ('في الزيارة نفسها', 'عدسات تجريبية', 'جرّب العدسات قبل أن تختار، لتعرف كيف تشعر بها.'),
                  ('في الزيارة نفسها', 'درس عملي', 'نريك كيفية وضع العدسات وإزالتها والعناية بها.')],
        'care_h': 'العناية بعدساتك',
        'care_lead': 'عادات بسيطة تحافظ على صحة عينيك.',
        'care': [('i-care', 'يدان نظيفتان', 'اغسل يديك وجفّفهما قبل لمس العدسات.'),
                 ('i-shield', 'أبعدها عن الماء', 'لا تشطف العدسات أو العلبة بماء الصنبور، وانزع العدسات قبل السباحة.'),
                 ('i-lens', 'محلول جديد', 'استخدم محلولاً جديداً في كل مرة، ولا تضِف إلى المحلول القديم.'),
                 ('i-moon', 'ليس أثناء النوم', 'انزع العدسات قبل النوم، إلا إذا أخبرك أخصائي البصريات بغير ذلك.')],
        'care_warn': 'إذا احمرّت عينك أو آلمتك، انزع العدسة واتصل بنا أو راجع طبيباً.',
    },
}

# everything between the hero and "Related" (types, brands, coloured, fitting, specialist note)
BODY = re.compile(r'<section class="sec tight cz-det cl-flat" id="types".*?(?=<section class="sec tight" aria-labelledby="h-rel">)',
                  re.S)
REL_COLOURED = re.compile(r'<a class="sp-rel" href="/(?:ar/)?coloured\.html">.*?</a>', re.S)
REL_MYOPIA = ('<a class="sp-rel" href="{root}myopia-control.html"><img decoding="async" src="/theme/assets/img/boy-760.jpg" '
              'alt="" loading="lazy" width="760" height="570"><span><b>{title}</b><span class="lnk">{more}</span></span></a>')
MYOPIA = {'en': ('Myopia control for children', 'Read more'), 'ar': ('السيطرة على قصر النظر لدى الأطفال', 'اقرأ المزيد')}


def head(sid, title, lead, cls=''):
    return (f'<div class="sh{cls}"><div><h2 class="d2" id="h-{sid}">{title}</h2></div>'
            f'<p class="lead">{lead}</p></div>')


def section(sid, cls, inner):
    return (f'<section class="sec clp {cls}" id="{sid}" aria-labelledby="h-{sid}"><div class="wrap">{inner}</div></section>')


def pic(base, alt, sizes):
    return (f'<picture><source type="image/webp" srcset="{T}{base}-800.webp 800w, {T}{base}-1200.webp 1200w" sizes="{sizes}">'
            f'<img src="{T}{base}-800.jpg" srcset="{T}{base}-800.jpg 800w, {T}{base}-1200.jpg 1200w" sizes="{sizes}" '
            f'width="800" height="1000" alt="{alt}" loading="lazy" decoding="async"></picture>')


def types(t):
    items = ''.join(('<li id="%s">' % i if i else '<li>') + f'<span class="clp-n">{n:02d}</span>'
                    f'<div><h3>{h}</h3><p>{p}</p></div></li>' for n, (i, h, p) in enumerate(t['types'], 1))
    return section('types', 'clp-types', '<div class="clp-split">'
                   f'<figure class="clp-ph">{pic("cl-apply", t["apply_alt"], "(max-width:900px) 100vw, 520px")}</figure>'
                   f'<div>{head("types", t["types_h"], t["types_lead"], " clp-sh")}<ol class="clp-list">{items}</ol></div>'
                   '</div>')


def compare(t):
    cards = ''
    for k, (h, rows) in enumerate(t['cmp']):
        dl = ''.join(f'<div><dt>{a}</dt><dd>{b}</dd></div>' for a, b in rows)
        cards += f'<article class="clp-cmp-c{" is-alt" if k else ""}"><h3>{h}</h3><dl>{dl}</dl></article>'
    return section('compare', 'clp-alt', head('compare', t['cmp_h'], t['cmp_lead']) +
                   f'<div class="clp-cmp">{cards}</div><p class="clp-note">{ICO("i-info")}{t["cmp_note"]}</p>')


def coloured(t):
    return section('coloured', 'clp-col', '<div class="clp-feat">'
                   f'<figure class="clp-feat-ph"><img src="{L}cl-colour-800.jpg" srcset="{L}cl-colour-800.jpg 800w, '
                   f'{L}cl-colour-1200.jpg 1200w" sizes="(max-width:900px) 100vw, 560px" width="800" height="1000" '
                   f'alt="{t["col_alt"]}" loading="lazy" decoding="async"></figure>'
                   f'<div class="clp-feat-b"><span class="mono">{t["col_eb"]}</span>'
                   f'<h2 class="d2" id="h-coloured">{t["col_h"]}</h2><p>{t["col_p"]}</p>'
                   f'<a class="btn btn-line clp-btn" href="{t["root"]}coloured.html">{t["col_btn"]} {ICO("i-arrow")}</a>'
                   '</div></div>')


def brands(t, ar):
    cards = ''
    for label, names, link, link_text in t['brands']:
        ul = ''.join(f'<li>{LTR(n) if ar else n}</li>' for n in names)
        more = f'<a class="lnk" href="{t["root"]}{link}">{link_text}</a>' if link else ''
        cards += f'<article class="clp-br"><span class="mono">{label}</span><ul>{ul}</ul>{more}</article>'
    return section('brands', 'clp-alt', head('brands', t['br_h'], t['br_lead']) + f'<div class="clp-brs">{cards}</div>')


def fitting(t):
    steps = ''.join(f'<li><span class="clp-step-n">{n:02d}</span><span class="mono">{w}</span><h3>{h}</h3><p>{p}</p></li>'
                    for n, (w, h, p) in enumerate(t['steps'], 1))
    return section('fitting', 'clp-fit', head('fitting', t['fit_h'], t['fit_lead']) + f'<ol class="clp-steps">{steps}</ol>')


def care(t):
    tips = ''.join(f'<li>{ICO(i)}<h3>{h}</h3><p>{p}</p></li>' for i, h, p in t['care'])
    return section('care', 'clp-alt', head('care', t['care_h'], t['care_lead']) +
                   f'<ul class="clp-care">{tips}</ul><p class="clp-note clp-warn">{ICO("i-info")}{t["care_warn"]}</p>')


def apply(html, ar):
    t = TEXT['ar' if ar else 'en']
    if not BODY.search(html):
        raise ValueError('cl_page: contact lenses body not found')
    new = types(t) + compare(t) + coloured(t) + brands(t, ar) + fitting(t) + care(t)
    html = BODY.sub(lambda m: new, html, count=1)
    title, more = MYOPIA['ar' if ar else 'en']
    html, n = REL_COLOURED.subn(lambda m: REL_MYOPIA.format(root=t['root'], title=title, more=more), html, count=1)
    if not n:
        raise ValueError('cl_page: coloured related card not found')
    return html
