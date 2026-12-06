"""No phone numbers scattered through the pages (EN + AR): "get in touch" blocks end in three action cards instead.

  Contact us      -> the Contact us section of the Stores page (phone, email, hours)
  WhatsApp        -> the same prefilled WhatsApp message as before
  Book an eye test

The phone number and email stay on the Stores page, in the header and in the footer. check() stops the build if a
"tel:" link shows up in the main content of any other page. Styles: clinic.css section 25.
"""
import re

LABELS = {   # (title, line) per card, EN / AR
    'contact': (('Contact us', 'Phone, email and opening hours'),
                ('تواصل معنا', 'الهاتف والبريد الإلكتروني وساعات العمل')),
    'wa': (('WhatsApp', 'Message our team'), ('واتساب', 'راسل فريقنا')),
    'book': (('Book an eye test', 'Choose a store and a time'), ('احجز فحص نظر', 'اختر الفرع والموعد')),
}
ICON = {'contact': 'i-phone', 'wa': 'i-wa', 'book': 'i-cal'}
BLOCK = re.compile(r'(<section class="info-contact"[^>]*>\s*<div class="wrap">.*?<p class="lead">.*?</p>)(.*?)'
                   r'(\s*</div>\s*</section>)', re.S)
CONTACT_PAGE = 'stores'           # its "Contact us" section (id="contact") holds the phone, email and hours


def _svg(name, cls='ico'):
    return f'<svg class="{cls}" aria-hidden="true" focusable="false"><use href="#{name}"/></svg>'


def _card(kind, href, ar, extra=''):
    title, line = LABELS[kind][ar]
    return (f'<a class="act-card act-{kind}" href="{href}"{extra}><span class="act-ic">{_svg(ICON[kind])}</span>'
            f'<span class="act-t"><b>{title}</b><span>{line}</span></span>{_svg("i-arrow", "ico act-go")}</a>')


def cards(wa, ar):
    """wa: the attributes after href of the old WhatsApp button (href, data-wa, target, rel)."""
    up = '/ar/' if ar else '/'
    return ('<div class="act-cards">'
            + _card('contact', f'{up}{CONTACT_PAGE}.html#contact', ar)
            + _card('wa', wa[0], ar, wa[1])
            + _card('book', f'{up}book.html', ar)
            + '</div>')


def apply(html, key, ar):
    if key == CONTACT_PAGE:
        return html

    def fix(m):
        wa = re.search(r'<a class="btn btn-wa" href="([^"]*)"([^>]*)>', m.group(2))
        if not wa:
            raise ValueError(f'{key}: contact block without a WhatsApp button')
        return m.group(1) + cards((wa.group(1), wa.group(2)), ar) + m.group(3)
    return BLOCK.sub(fix, html)


def check(html, name, key):
    if key == CONTACT_PAGE:
        return
    a, b = html.find('<main'), html.find('</main>')
    if a >= 0 and 'href="tel:' in html[a:b]:
        raise ValueError(f'{name}: phone number link in the page content (link to the contact page instead)')
