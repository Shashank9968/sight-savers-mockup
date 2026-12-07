"""Live booking (BD-14..18, commit 689d9b7 on main), kept in the source so a rebuild does not undo it.

  app.js     -> src/clinic/booking/app.js. It sends requests for real (the WordPress handler or FormSubmit) and
                emails the customer a formal "request received" message. Days are listed from today in Dubai time,
                and slots already past today are disabled.
  book.html  -> (EN + AR) the day list is an empty [data-days] box filled by app.js, the month label is set by
                app.js, the email is required, and there is a honeypot field against spam.

booking/app.js was written against the app.js this build made at commit 40bf2f8 (md5 BASE_MD5). patch_assets() checks
that the build still makes that file before swapping it in, so a change upstream stops the build instead of being lost.
"""
import hashlib
import os
import re
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
BASE_MD5 = 'af9a345529c378f692489b4a605525ff'
HONEYPOT = ('<div style="display:none" aria-hidden="true"><!-- BD-14 honeypot --><label for="f-hp">Leave empty</label>'
            '<input id="f-hp" name="_honey" tabindex="-1" autocomplete="off"></div>')
EDITS = [   # (pattern, replacement), each must match exactly once on each booking page
    (re.compile(r'(<h2>(?:Preferred time|الوقت المفضّل)</h2><span class="mono")>[^<]*(</span>)'), r'\1 data-month>\2'),
    (re.compile(r'(<div class="days" role="radiogroup" aria-label="[^"]+")>(?:<label>.*?</label>)+</div>', re.S),
     r'\1 data-days></div>'),
    (re.compile(r'(<label class="mono" for="f-mail">(?:Email|البريد الإلكتروني)) \((?:optional|اختياري)\)(</label>'
                r'<input class="in" id="f-mail" name="email" type="email") (autocomplete=)'), r'\1\2 required \3'),
    (re.compile(r'(<p class="ferr" data-err="details"></p></div></fieldset>)(</form>)'), r'\1' + HONEYPOT + r'\2'),
]


def patch_assets(assets):
    path = os.path.join(assets, 'app.js')
    with open(path, 'rb') as f:
        got = hashlib.md5(f.read().replace(b'\r\n', b'\n')).hexdigest()
    if got != BASE_MD5:
        raise ValueError('app.js: the build no longer makes the file booking/app.js was based on; merge the change '
                         'into src/clinic/booking/app.js and update BASE_MD5')
    shutil.copyfile(os.path.join(HERE, 'booking', 'app.js'), path)


def apply(html, rel):
    if not rel.endswith('book.html'):
        return html
    for pattern, new in EDITS:
        html, n = pattern.subn(new, html)
        if n != 1:
            raise ValueError(f'{rel}: booking edit matched {n} times: {pattern.pattern[:60]}')
    return html
