/* Sight Savers Optics · guided booking assistant (BD-12). Button choices only; no AI, no free text chat.
   Data (stores, services, slots, contact, nonce) comes from window.SSO_ASSIST, printed by inc/assistant.php.
   Bookings post to the same WordPress handler as the Book page (action sso_book): same checks, emails and dedupe.
   BD-12m static copy (src/wp/assistant-static, used by the static clinic site): same file plus one branch. Without
   A.post (static pages, data inline from patch_bd12m.py) the booking goes through FormSubmit exactly like the static
   Book page (assets/app.js): same fields, same customer autoresponse, success only when FormSubmit says 'true'. */
(function () {
  'use strict';
  var A = window.SSO_ASSIST;
  if (!A || document.getElementById('sso-assist')) return;
  var AR = A.lang === 'ar';
  var T = AR ? {
    open: 'المساعد: الحجز والمساعدة', close: 'إغلاق',
    menu: ['احجز فحص نظر', 'إيجاد فرع', 'الخدمات', 'العدسات اللاصقة', 'اتصل بنا'],
    back: 'رجوع', main: 'القائمة الرئيسية',
    qSvc: 'ما الخدمة التي تودّ حجزها؟', qStore: 'أي فرع تودّ زيارته؟', qDay: 'أي يوم يناسبك؟', qTime: 'أي وقت يناسبك يوم ',
    noTimes: 'لا توجد أوقات متاحة اليوم. يُرجى اختيار يوم آخر.', otherDay: 'اختر يوماً آخر',
    qDetails: 'بياناتك، ليتواصل معك فريقنا لتأكيد الموعد.', name: 'الاسم الكامل', tel: 'الجوال (واتساب)', cc: 'رمز الدولة', telHint: 'اختر رمز الدولة، ثم اكتب رقمك، مثال: 050 123 4567. يمكنك أيضاً كتابة الرقم كاملاً مع + في أوله.',
    email: 'البريد الإلكتروني', notes: 'ملاحظات (اختياري)', next: 'متابعة',
    eName: 'أدخل اسمك.', eTel: 'أدخل رقم جوال إماراتي، مثل 050 123 4567، أو اختر رمز دولة أخرى.', eTelCc: 'تحقّق من الرقم: اكتبه بعد رمز الدولة المختار، أو اكتبه كاملاً مع + في أوله.', eMail: 'أدخل بريدك الإلكتروني، مثل name@example.com.',
    qReview: 'يُرجى مراجعة طلبك.', rSvc: 'الخدمة', rStore: 'الفرع', rTime: 'الوقت', rName: 'الاسم', rTel: 'الجوال', rMail: 'البريد الإلكتروني', rNotes: 'ملاحظات',
    send: 'اطلب هذا الموعد', sending: 'جارٍ الإرسال…', edit: 'تعديل البيانات',
    no: 'عذراً، تعذّر إرسال طلبك. يُرجى المحاولة مرة أخرى، أو الحجز عبر واتساب.', slow: 'لم نتمكن من التأكد من إرسال طلبك. يُرجى الحجز عبر واتساب، أو المحاولة مرة أخرى بعد قليل.',
    orChat: 'أو احجز في محادثة', openWa: 'افتح واتساب',
    qStores: 'فروعنا الثلاثة في دبي:', hours: 'يومياً ', dir: 'الاتجاهات', wa: 'واتساب', bookHere: 'احجز هنا',
    waStore: function (n) { return 'مرحباً Sight Savers Optics، لدي سؤال عن فرع ' + n + '.'; },
    qServices: 'صفحات العناية بالبصر:',
    qLenses: 'اقرأ عن العدسات اللاصقة.', lensPage: 'عن العدسات اللاصقة',
    qContact: 'راسلنا عبر واتساب، أو اتصل بنا، أو أرسل بريداً إلكترونياً.', chat: 'تحدّث معنا', call: 'الرقم الرئيسي', write: 'راسلنا',
    contactSec: 'اتصل بنا', callStore: 'أو اتصل بأي فرع مباشرة', waHi: 'مرحباً Sight Savers Optics، لدي سؤال.',
    waBook: function (sv, st, when) { return 'مرحباً Sight Savers Optics، أود حجز موعد' + (sv ? ' لخدمة ' + sv : '') + (st ? ' في فرع ' + st : '') + (when ? '، ' + when : '') + '.'; },
    doneTag: 'تم إرسال الطلب', doneH: 'تم إرسال طلب موعدك.',
    done: function (fn, sv, st, when, mail) {
      return '<p>شكراً لك يا ' + fn + '. طلبك لـ <b>' + sv + '</b> في <b>' + st + '</b>، ' + when + '. <b>هذا ليس موعداً مؤكداً بعد.</b> سيتواصل معك فريقنا برسالة أو اتصال لتأكيد الموعد.</p>' +
        '<p>سنرسل تفاصيل طلبك إلى <b dir="ltr">' + mail + '</b>. لا يُعدّ موعدك مؤكداً إلا بعد تواصلنا معك.</p>';
    },
    waDone: 'راسلنا عبر واتساب بخصوص هذا الطلب', waSend: 'أرسل الطلب عبر واتساب',
    dlvGo: 'جارٍ التسليم إلى فريقنا…', dlvOk: '✓ وصل طلبك إلى فريقنا.', dlvNo: 'لم يصل طلبك إلى فريقنا بسبب مشكلة في الاتصال. يُرجى إرساله عبر واتساب حتى لا يفوتنا.',
    bookMsg: function (sv, st, when, nm, tel) { return 'مرحباً Sight Savers Optics، أود حجز موعد: ' + sv + ' في ' + st + '، ' + when + '. الاسم: ' + nm + '، الجوال: ' + tel + '.'; },
    waQ: function (sv, st, when) { return 'مرحباً Sight Savers Optics، لدي سؤال عن طلب موعدي (' + sv + '، ' + st + '، ' + when + ').'; },
    WD: ['الأحد', 'الإثنين', 'الثلاثاء', 'الأربعاء', 'الخميس', 'الجمعة', 'السبت'], WDL: ['الأحد', 'الإثنين', 'الثلاثاء', 'الأربعاء', 'الخميس', 'الجمعة', 'السبت'],
    MO: ['يناير', 'فبراير', 'مارس', 'أبريل', 'مايو', 'يونيو', 'يوليو', 'أغسطس', 'سبتمبر', 'أكتوبر', 'نوفمبر', 'ديسمبر'], comma: '، '
  } : {
    open: 'Assistant: booking and help', close: 'Close',
    menu: ['Book an eye test', 'Find a store', 'Services', 'Contact lenses', 'Contact us'],
    back: 'Back', main: 'Main menu',
    qSvc: 'Which service would you like to book?', qStore: 'Which store would you like to visit?', qDay: 'Which day suits you?', qTime: 'What time suits you on ',
    noTimes: 'No times left today. Please choose another day.', otherDay: 'Choose another day',
    qDetails: 'Your details, so our team can confirm the time.', name: 'Full name', tel: 'Mobile (WhatsApp)', cc: 'Country code', telHint: 'Choose your country code, then type your number, e.g. 050 123 4567. Or type the full number starting with +.',
    email: 'Email', notes: 'Notes (optional)', next: 'Continue',
    eName: 'Enter your name.', eTel: 'Enter a UAE mobile, e.g. 050 123 4567, or choose another country code.', eTelCc: 'Check the number: type it after the country code you chose, or type it in full starting with +.', eMail: 'Enter your email address, e.g. name@example.com.',
    qReview: 'Please check your request.', rSvc: 'Service', rStore: 'Store', rTime: 'Time', rName: 'Name', rTel: 'Mobile', rMail: 'Email', rNotes: 'Notes',
    send: 'Request this appointment', sending: 'Sending…', edit: 'Change details',
    no: 'Sorry, we could not send your request. Please try again, or book on WhatsApp.', slow: 'We could not confirm that your request was sent. Please book on WhatsApp, or try again in a moment.',
    orChat: 'Or book in a chat', openWa: 'Open WhatsApp',
    qStores: 'Our three stores across Dubai:', hours: 'Open daily, ', dir: 'Directions', wa: 'WhatsApp', bookHere: 'Book here',
    waStore: function (n) { return 'Hello Sight Savers Optics, I have a question for the ' + n + ' store.'; },
    qServices: 'Our vision care pages:',
    qLenses: 'Read about contact lenses.', lensPage: 'About contact lenses',
    qContact: 'Message us on WhatsApp, call us or send an email.', chat: 'Chat with us', call: 'Main line', write: 'Write to us',
    contactSec: 'Contact us', callStore: 'Or call a store directly', waHi: 'Hello Sight Savers Optics, I have a question.',
    waBook: function (sv, st, when) { return 'Hello Sight Savers Optics, I’d like to book' + (sv ? ': ' + sv : ' an appointment') + (st ? ' at ' + st : '') + (when ? ', preferably ' + when : '') + '.'; },
    doneTag: 'Request sent', doneH: 'Your appointment request has been sent.',
    done: function (fn, sv, st, when, mail) {
      return '<p>Thank you, ' + fn + '. Your request is for <b>' + sv + '</b> at <b>' + st + '</b>, ' + when + '. <b>This is not a confirmed appointment yet.</b> Our team will message or call you to confirm the time.</p>' +
        '<p>We’ll email the details of your request to <b>' + mail + '</b>. Your appointment is only confirmed once we’ve been in touch with you.</p>';
    },
    waDone: 'WhatsApp us about this request', waSend: 'Send this request on WhatsApp',
    dlvGo: 'Delivering to our team…', dlvOk: '✓ Delivered to our team.', dlvNo: 'Your request did not reach our team because of a connection problem. Please send it on WhatsApp so we don’t miss it.',
    bookMsg: function (sv, st, when, nm, tel) { return 'Hello Sight Savers Optics, I’d like to book: ' + sv + ' at ' + st + ', ' + when + '. Name: ' + nm + ', mobile: ' + tel + '.'; },
    waQ: function (sv, st, when) { return 'Hello Sight Savers Optics, I have a question about my appointment request (' + sv + ', ' + st + ', ' + when + ').'; },
    WD: ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'], WDL: ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'],
    MO: ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'], comma: ', '
  };

  /* ---------- helpers ---------- */
  // store hours: [label, opens, closes] (24h, same every day)
  var ONLY = { kc: 'burjuman', ok: 'burjuman', myo: 'burjuman', lv: 'burjuman', vt: 'burjuman' }; // all vision care: BurJuman only
  var HRS = {karama:['9:30am – 10:00pm','09:30','22:00'],burjuman:['10:00am – 10:00pm','10:00','22:00'],dip:['11:00am – 9:00pm','11:00','21:00']};
  function hrs(id) { return HRS[id] ? esc(T.hours) + '<bdi dir="ltr" translate="no" class="notranslate">' + HRS[id][0] + '</bdi>' : ''; }
  // phone numbers stay LTR and untouched by Google Translate
  function ph(s) { return esc(s).replace(/(\+971(?: \d{1,4}){3,4}|0\d{2} \d{3} \d{4})/g, '<bdi dir="ltr" translate="no" class="notranslate">$1</bdi>'); }
  function esc(s) { return String(s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
  function h(tag, attrs, html) {
    var e = document.createElement(tag);
    for (var k in attrs || {}) if (attrs[k] != null && attrs[k] !== false) e.setAttribute(k, attrs[k] === true ? '' : attrs[k]);
    if (html != null) e.innerHTML = html;
    return e;
  }
  function ico(id) { return '<svg class="sa-ico" aria-hidden="true" focusable="false"><use href="#' + id + '"/></svg>'; }
  function waUrl(msg, num) { return 'https://wa.me/' + (num || A.wa) + '?text=' + encodeURIComponent(msg); }
  function telHref(v) { return 'tel:+' + String(v).replace(/\D/g, ''); }
  function find(list, k) { for (var i = 0; i < list.length; i++) if (list[i][0] === k) return list[i]; return null; }
  /* Dubai is UTC+4 all year: same day list and "already started" rule as the Book page and the server. */
  function dxb() { var d = new Date(Date.now() + 4 * 36e5).toISOString(); return { day: d.slice(0, 10), hm: d.slice(11, 16) }; }
  function dayOf(v) { return new Date(v + 'T00:00:00Z'); }
  function dayLong(v) { var d = dayOf(v); return T.WDL[d.getUTCDay()] + ' ' + d.getUTCDate() + ' ' + T.MO[d.getUTCMonth()]; }
  function whenTxt() { return S.day ? dayLong(S.day) + (S.slot ? T.comma + S.slot : '') : ''; }
  // country codes as on the Book page: code, English name, Arabic name
  var CC = '971:UAE:الإمارات;966:Saudi Arabia:السعودية;968:Oman:عُمان;974:Qatar:قطر;973:Bahrain:البحرين;965:Kuwait:الكويت;91:India:الهند;92:Pakistan:باكستان;880:Bangladesh:بنغلاديش;94:Sri Lanka:سريلانكا;977:Nepal:نيبال;63:Philippines:الفلبين;20:Egypt:مصر;962:Jordan:الأردن;961:Lebanon:لبنان;963:Syria:سوريا;964:Iraq:العراق;970:Palestine:فلسطين;249:Sudan:السودان;212:Morocco:المغرب;216:Tunisia:تونس;213:Algeria:الجزائر;967:Yemen:اليمن;98:Iran:إيران;90:Türkiye:تركيا;44:United Kingdom:المملكة المتحدة;1:USA / Canada:الولايات المتحدة / كندا;7:Russia:روسيا;49:Germany:ألمانيا;33:France:فرنسا;39:Italy:إيطاليا;34:Spain:إسبانيا;31:Netherlands:هولندا;86:China:الصين;81:Japan:اليابان;82:South Korea:كوريا الجنوبية;62:Indonesia:إندونيسيا;60:Malaysia:ماليزيا;65:Singapore:سنغافورة;61:Australia:أستراليا;27:South Africa:جنوب أفريقيا;234:Nigeria:نيجيريا;254:Kenya:كينيا;251:Ethiopia:إثيوبيا;255:Tanzania:تنزانيا;256:Uganda:أوغندا'.split(';').map(function (x) { return x.split(':'); });
  var CCS = CC.map(function (c) { return c[0]; }).sort(function (a, b) { return b.length - a.length; });
  // '+971501234567' style, or '' when not a valid mobile. cc = the chosen country code (UAE by default).
  var telNorm = function (v, cc) {
    var c = cc || (S && S.cc) || '971', d = String(v).replace(/[\s().\/-]/g, ''), intl = /^(\+|00)/.test(d), k = null, i;
    d = d.replace(/^(\+|00)/, '');
    if (!/^\d+$/.test(d)) return '';
    if (intl) {
      for (i = 0; i < CCS.length; i++) { if (d.indexOf(CCS[i]) === 0) { k = CCS[i]; break; } }
      if (!k) return /^[1-9]\d{7,14}$/.test(d) ? '+' + d : '';
      c = k; d = d.slice(k.length);
    } else {
      d = d.replace(/^0/, '');
      if (d.indexOf(c) === 0 && d.length >= c.length + 7) d = d.slice(c.length);
    }
    if (c !== '39') d = d.replace(/^0/, '');
    if (c === '971') return /^5\d{8}$/.test(d) ? '+971' + d : '';
    return /^\d{6,13}$/.test(d) && (c + d).length <= 15 ? '+' + c + d : '';
  };
  var telOk = function (v) { return !!telNorm(v); };
  var mailOk = function (v) { return /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(v); };

  /* ---------- state ---------- */
  var S = { svc: '', store: '', day: '', slot: '', name: '', tel: '', cc: '971', email: '', notes: '' };
  var stack = [{ id: 'menu' }];
  var busy = false;

  /* ---------- markup ---------- */
  var root = h('div', { id: 'sso-assist', class: 'sa', lang: AR ? 'ar' : 'en', dir: AR ? 'rtl' : 'ltr' });
  var launch = h('button', { type: 'button', class: 'sa-launch', 'aria-expanded': 'false', 'aria-controls': 'sa-panel', 'aria-label': T.open, hidden: true },
    '<svg class="sa-i-chat" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M4.5 5.5h15a1.5 1.5 0 0 1 1.5 1.5v9a1.5 1.5 0 0 1-1.5 1.5H10l-4.5 3.5V17.5h-1A1.5 1.5 0 0 1 3 16V7a1.5 1.5 0 0 1 1.5-1.5z"/><path d="M8 10.5h8M8 13.5h5"/></svg>');
  var panel = h('div', { id: 'sa-panel', class: 'sa-panel', role: 'dialog', 'aria-modal': 'true', 'aria-labelledby': 'sa-title', hidden: true });
  panel.innerHTML = '<div class="sa-hd"><div class="sa-brand"><span class="sa-mark" aria-hidden="true"></span><p id="sa-title" class="sa-title" lang="en">Sight Savers Optics</p></div>' +
    '<button type="button" class="sa-x" aria-label="' + esc(T.close) + '">' + ico('i-x') + '</button></div>' +
    '<div class="sa-log"></div><div class="sa-ft"><button type="button" class="sa-nav" data-back>' + ico('i-arrow') + esc(T.back) + '</button><button type="button" class="sa-nav" data-main>' + esc(T.main) + '</button></div>';
  var live = h('p', { class: 'sa-sr', 'aria-live': 'polite', 'aria-atomic': 'true' });
  root.appendChild(launch); root.appendChild(panel); root.appendChild(live);
  var log = panel.querySelector('.sa-log'), btnBack = panel.querySelector('[data-back]'), btnMain = panel.querySelector('[data-main]');

  /* ---------- steps: each returns { say: bot text (html), body: node | null } ---------- */
  function choices(list) { // [label html, onclick, extra attrs]
    var w = h('div', { class: 'sa-choices' });
    list.forEach(function (c) {
      var b = h('button', Object.assign({ type: 'button', class: 'sa-ch' }, c[2] || {}), c[0]);
      b.addEventListener('click', c[1]);
      w.appendChild(b);
    });
    return w;
  }
  function linkRow(cls, href, html, ext) {
    return '<a class="sa-btn ' + cls + '" href="' + esc(href) + '"' + (ext ? ' target="_blank" rel="noopener"' : '') + '>' + html + '</a>';
  }
  function waAlt(msg) {
    return h('div', { class: 'sa-alt' }, '<span>' + esc(T.orChat) + '</span>' + linkRow('sa-wa', waUrl(msg), ico('i-wa') + esc(T.openWa), true));
  }
  function svcName() { var s = find(A.svc, S.svc); return s ? s[1] : ''; }
  function storeName() { var s = find(A.store, S.store); return s ? s[1] : ''; }
  function waBookMsg() { return T.waBook(svcName(), storeName(), whenTxt()); }

  var STEPS = {
    menu: function () {
      return { say: esc(A.greet), body: choices([
        [esc(T.menu[0]), function () { S.svc = S.store = S.day = S.slot = ''; go('svc', T.menu[0]); }],
        [esc(T.menu[1]), function () { go('stores', T.menu[1]); }],
        [esc(T.menu[2]), function () { go('services', T.menu[2]); }],
        [esc(T.menu[3]), function () { go('lenses', T.menu[3]); }],
        [esc(T.menu[4]), function () { go('contact', T.menu[4]); }]
      ]) };
    },
    svc: function () {
      var w = choices(A.svc.map(function (s) { return [esc(s[1]), function () { S.svc = s[0]; S.day = S.slot = ''; if (ONLY[s[0]]) S.store = ONLY[s[0]]; go(S.store ? 'day' : 'store', s[1]); }]; }));
      var f = document.createDocumentFragment(); f.appendChild(w); f.appendChild(waAlt(waBookMsg()));
      return { say: esc(T.qSvc), body: f };
    },
    store: function () {
      return { say: esc(T.qStore), body: choices(A.store.filter(function (s) { return !ONLY[S.svc] || s[0] === ONLY[S.svc]; }).map(function (s) {
        return ['<b>' + esc(s[1]) + '</b><small>' + esc(s[2]) + '</small>', function () { S.store = s[0]; go('day', s[1]); }];
      })) };
    },
    day: function () {
      var t0 = dayOf(dxb().day), w = h('div', { class: 'sa-grid sa-days' }), ds = [];
      for (var i = 0; i < 14; i++) ds.push(new Date(t0.getTime() + i * 864e5));
      ds.forEach(function (d) {
        var v = d.toISOString().slice(0, 10);
        var b = h('button', { type: 'button', class: 'sa-ch sa-day', 'aria-label': dayLong(v), 'aria-pressed': S.day === v ? 'true' : 'false' },
          '<span>' + esc(T.WD[d.getUTCDay()]) + '</span><b>' + d.getUTCDate() + '</b>');
        b.addEventListener('click', function () { S.day = v; S.slot = ''; go('time', dayLong(v)); });
        w.appendChild(b);
      });
      var ml = function (d) { return T.MO[d.getUTCMonth()] + ' ' + d.getUTCFullYear(); }, a = ml(ds[0]), z = ml(ds[13]);
      return { say: esc(T.qDay) + '<small class="sa-cap">' + esc(a === z ? a : a + ' – ' + z) + '</small>', body: w };
    },
    time: function () {
      var n = dxb(), today = S.day === n.day, left = 0, w = h('div', { class: 'sa-grid sa-times' });
      A.slots.forEach(function (sl) {
        var hr = HRS[S.store], off = (today && sl <= n.hm) || !!(hr && (sl < hr[1] || sl >= hr[2]));
        if (!off) left++;
        var b = h('button', { type: 'button', class: 'sa-ch sa-time', disabled: off, dir: 'ltr' }, esc(sl));
        b.addEventListener('click', function () { S.slot = sl; go('details', sl); });
        w.appendChild(b);
      });
      var f = document.createDocumentFragment(); f.appendChild(w);
      if (!left) {
        f.appendChild(h('p', { class: 'sa-note' }, esc(T.noTimes)));
        f.appendChild(choices([[esc(T.otherDay), back]]));
      }
      return { say: esc(T.qTime + dayLong(S.day)) + (AR ? '؟' : '?'), body: f };
    },
    details: function () {
      var fm = h('form', { class: 'sa-form', novalidate: true });
      var fld = function (k, label, type, extra, hint) {
        return '<div class="sa-f"><label for="sa-' + k + '">' + esc(label) + '</label>' +
          (k === 'notes' ? '<textarea id="sa-' + k + '" name="' + k + '" rows="2" maxlength="1000"></textarea>'
            : '<input id="sa-' + k + '" name="' + k + '" type="' + type + '"' + extra + '>') +
          (hint ? '<small id="sa-' + k + '-h">' + ph(hint) + '</small>' : '') + '<small class="sa-err" id="sa-' + k + '-e"></small></div>';
      };
      fm.innerHTML = fld('name', T.name, 'text', ' autocomplete="name" maxlength="100" required aria-describedby="sa-name-e"') +
        '<div class="sa-f"><label for="sa-tel">' + esc(T.tel) + '</label><div class="sa-telrow" dir="ltr">' +
          '<select id="sa-cc" name="cc" aria-label="' + esc(T.cc) + '" autocomplete="tel-country-code">' +
          CC.map(function (c) { return '<option value="' + c[0] + '" title="' + esc(AR ? c[2] : c[1]) + '">+' + c[0] + '</option>'; }).join('') + '</select>' +
          '<input id="sa-tel" name="tel" type="tel" inputmode="tel" autocomplete="tel-national" required aria-describedby="sa-tel-h sa-tel-e"></div>' +
          '<small id="sa-tel-h">' + ph(T.telHint) + '</small><small class="sa-err" id="sa-tel-e"></small></div>' +
        fld('email', T.email, 'email', ' autocomplete="email" dir="ltr" required aria-describedby="sa-email-e"') +
        fld('notes', T.notes) + '<button type="submit" class="sa-btn sa-next">' + esc(T.next) + '</button>';
      ['name', 'tel', 'email', 'notes'].forEach(function (k) { fm.elements[k].value = S[k]; fm.elements[k].addEventListener('input', function () { S[k] = this.value; }); });
      fm.elements.cc.value = S.cc;
      fm.elements.cc.addEventListener('change', function () { S.cc = this.value; });
      fm.addEventListener('submit', function (e) {
        e.preventDefault();
        var first = null;
        [['name', !!S.name.trim(), T.eName], ['tel', telOk(S.tel), S.cc !== '971' && !/^\s*(\+|00)/.test(S.tel) ? T.eTelCc : T.eTel], ['email', mailOk(S.email.trim()), T.eMail]].forEach(function (c) {
          var el = fm.elements[c[0]], er = fm.querySelector('#sa-' + c[0] + '-e');
          er.innerHTML = c[1] ? '' : ph(c[2]);
          if (c[1]) el.removeAttribute('aria-invalid'); else { el.setAttribute('aria-invalid', 'true'); first = first || el; }
        });
        if (first) { first.focus(); return; }
        go('review', S.name.trim());
      });
      return { say: esc(T.qDetails), body: fm };
    },
    review: function () {
      var rows = [[T.rSvc, svcName()], [T.rStore, storeName()], [T.rTime, whenTxt()], [T.rName, S.name.trim()], [T.rTel, telNorm(S.tel)], [T.rMail, S.email.trim()]];
      if (S.notes.trim()) rows.push([T.rNotes, S.notes.trim()]);
      var w = h('div', { class: 'sa-review' });
      w.innerHTML = '<dl>' + rows.map(function (r) { return '<div><dt>' + esc(r[0]) + '</dt><dd' + (r[0] === T.rTel || r[0] === T.rMail ? ' dir="ltr"' : '') + '>' + esc(r[1]) + '</dd></div>'; }).join('') + '</dl>' +
        '<p class="sa-err" role="alert"></p><button type="button" class="sa-btn sa-book">' + esc(T.send) + '</button>';
      var b = w.querySelector('.sa-book'), er = w.querySelector('.sa-err');
      b.addEventListener('click', function () { submit(b, er); });
      w.appendChild(choices([[esc(T.edit), back]]));
      w.appendChild(waAlt(waBookMsg()));
      return { say: esc(T.qReview), body: w };
    },
    done: function () {
      var d = stack[stack.length - 1].data, w = h('div', { class: 'sa-done' });
      var no = d.dlv === 'no';
      w.innerHTML = '<span class="sa-tag">' + esc(T.doneTag) + '</span><h3>' + esc(T.doneH) + '</h3>' + T.done(d.fn, d.sv, d.st, d.when, d.mail) +
        '<p class="sa-dlv' + (no ? ' sa-err' : '') + '" aria-live="polite"' + (no ? ' role="alert"' : '') + '>' + esc(d.dlv === 'ok' ? T.dlvOk : no ? T.dlvNo : T.dlvGo) + '</p>' +
        linkRow('sa-wa', waUrl(no ? d.bmsg : d.cmsg), ico('i-wa') + esc(no ? T.waSend : T.waDone), true);
      return { say: '', body: w };
    },
    stores: function () {
      var w = h('div', { class: 'sa-stores' });
      A.store.forEach(function (s) {
        var c = h('div', { class: 'sa-store' });
        c.innerHTML = '<h3>' + esc(s[1]) + '</h3><p>' + esc(s[2]) + '<br>' + hrs(s[0]) + '</p>' +
          '<p class="sa-tels"><a href="' + telHref(s[3]) + '" dir="ltr">' + esc(s[3]) + '</a><a href="' + telHref(s[4]) + '" dir="ltr">' + esc(s[4]) + '</a></p>' +
          '<div class="sa-row">' + linkRow('sa-line', s[5], ico('i-pin') + esc(T.dir), true) + linkRow('sa-wa', waUrl(T.waStore(s[1]), s[4].replace(/\D/g, '')), ico('i-wa') + esc(T.wa), true) + '</div>';
        var b = h('button', { type: 'button', class: 'sa-btn sa-line' }, esc(T.bookHere));
        b.addEventListener('click', function () { S.svc = S.day = S.slot = ''; S.store = s[0]; go('svc', T.bookHere + T.comma + s[1]); });
        c.querySelector('.sa-row').appendChild(b);
        w.appendChild(c);
      });
      return { say: esc(T.qStores), body: w };
    },
    services: function () {
      var w = h('div', { class: 'sa-links' }, A.pages.map(function (p) { return '<a class="sa-ch sa-link" href="' + esc(p[1]) + '">' + esc(p[0]) + ico('i-arrow') + '</a>'; }).join(''));
      w.appendChild(choices([[esc(T.menu[0]), function () { S.svc = S.store = S.day = S.slot = ''; go('svc', T.menu[0]); }]]));
      return { say: esc(T.qServices), body: w };
    },
    lenses: function () {
      var w = h('div', { class: 'sa-links' }, '<a class="sa-ch sa-link" href="' + esc(A.lenses) + '">' + esc(T.lensPage) + ico('i-arrow') + '</a>');
      return { say: esc(T.qLenses), body: w };
    },
    contact: function () {
      var w = h('div', { class: 'sa-contact' },
        linkRow('sa-wa', waUrl(T.waHi), ico('i-wa') + esc(T.chat), true) +
        '<a class="sa-ch sa-link" href="' + telHref(A.tel) + '">' + ico('i-phone') + '<span>' + esc(T.call) + '<small dir="ltr">' + esc(A.tel) + '</small></span></a>' +
        '<a class="sa-ch sa-link" href="mailto:' + esc(A.email) + '">' + ico('i-mail') + '<span>' + esc(T.write) + '<small dir="ltr">' + esc(A.email) + '</small></span></a>' +
        '<a class="sa-ch sa-link" href="' + esc(A.contact) + '">' + esc(T.contactSec) + ico('i-arrow') + '</a>');
      w.appendChild(choices([[esc(T.callStore), function () { go('stores', T.callStore); }]]));
      return { say: esc(T.qContact), body: w };
    }
  };

  /* ---------- flow ---------- */
  function go(id, echo) { stack[stack.length - 1].echo = echo; stack.push({ id: id }); render(); }
  function back() { if (stack.length > 1 && !busy) { stack.pop(); delete stack[stack.length - 1].echo; render(); } }
  function home() { if (busy) return; stack = [{ id: 'menu' }]; render(); }

  function render() {
    log.innerHTML = '';
    var cur = null;
    stack.forEach(function (st, i) {
      var last = i === stack.length - 1, r = STEPS[st.id]();
      var g = h('div', { class: 'sa-step' + (last ? ' is-cur' : '') });
      if (r.say) g.appendChild(h('p', { class: 'sa-msg' }, r.say));
      if (last) { if (r.body) g.appendChild(r.body); cur = g; }
      else if (st.echo) g.appendChild(h('p', { class: 'sa-me' }, esc(st.echo)));
      log.appendChild(g);
    });
    var top = stack[stack.length - 1].id;
    btnBack.hidden = stack.length < 2 || top === 'done';
    btnMain.hidden = top === 'menu';
    var say = cur.querySelector('.sa-msg, h3');
    live.textContent = say ? say.textContent : '';
    log.scrollTop = Math.max(0, cur.offsetTop - 8);
    if (!panel.hidden) focusIn(cur);
  }
  function focusIn(el) {
    var f = el.querySelector('input, [aria-pressed="true"], button:not([disabled]), a[href]');
    (f || panel.querySelector('.sa-x')).focus({ preventScroll: true });
  }

  function submit(btn, er) {
    if (busy) return;
    busy = true; er.textContent = '';
    /* the confirmation shows at once; the request goes in the background and the done view reports delivery.
       FormSubmit can be slow, so stop waiting after 45 s */
    var ac = window.AbortController ? new AbortController() : null, tmo = setTimeout(function () { if (ac) ac.abort(); }, 45000);
    var sv = svcName(), st = storeName(), when = whenTxt(), mail = S.email.trim();
    var f = { name: S.name.trim(), email: mail, tel: telNorm(S.tel), svc: S.svc, store: S.store, day: S.day, slot: S.slot,
      lang: AR ? 'العربية' : 'English', notes: S.notes.trim(), remind: 'no', _honey: '' };
    var data = { fn: esc(S.name.trim().split(' ')[0]), sv: esc(sv), st: esc(st), when: esc(when), mail: esc(mail), cmsg: T.waQ(sv, st, when),
      bmsg: T.bookMsg(sv, st, when, f.name, f.tel), dlv: 'go' };
    S.svc = S.store = S.day = S.slot = S.notes = '';
    stack = [{ id: 'menu', echo: T.menu[0] }, { id: 'done', data: data }];
    render(); busy = false;
    function mark(state) {
      data.dlv = state;
      var top = stack[stack.length - 1];
      if (top && top.data === data) render(); // only if the visitor is still looking at this confirmation
    }
    var req;
    if (A.post) {
      req = fetch(A.post, { method: 'POST', credentials: 'same-origin', keepalive: true, signal: ac && ac.signal, body: new URLSearchParams(Object.assign({ action: 'sso_book', _wpnonce: A.nonce, page_lang: AR ? 'ar' : 'en' }, f)) })
        .then(function (r) { return r.json(); })
        .then(function (j) { if (!j || j.success !== true) throw { m: j && j.data && j.data.msg }; });
    } else {
      /* static site: the Book page's FormSubmit request (assets/app.js), same payload and autoresponse text */
      var so = find(A.store, f.store), SP = [so[3], so[4], so[5]], adr = so[2];
      var bw = new Date(f.day + 'T12:00:00').toLocaleDateString('en-GB', { weekday: 'short', day: 'numeric', month: 'short' }) + ', ' + f.slot;
      var arWhen = new Date(f.day + 'T12:00:00').toLocaleDateString('ar-u-nu-latn', { weekday: 'long', day: 'numeric', month: 'long', year: 'numeric' }) + '، ' + f.slot;
      var L = '‎'; // keeps "+971 …" in order inside Arabic plain text
      var auto = AR
        ? 'عزيزي/عزيزتي ' + f.name + '،\n\nشكراً لاختيارك سايت سيفرز للبصريات. لقد استلمنا طلب موعدك لخدمة ' + sv + ' في فرع ' + st + '، ' + arWhen + '.\n\nهذا ليس موعداً مؤكداً بعد. سيتواصل معك فريقنا برسالة أو اتصال لتأكيد الموعد.\n\nالفرع الذي اخترته\n' + st + '\n' + adr + '\nعرض على خرائط Google: ' + SP[2] + '\nالهاتف: ' + L + SP[0] + '\nواتساب: ' + L + SP[1] + '\nساعات العمل: يومياً ' + L + (HRS[f.store] ? HRS[f.store][0] : '') + '\n\nمع أطيب التحيات،\nفريق سايت سيفرز للبصريات\nhttps://sightsaversoptics.ae/'
        : 'Dear ' + f.name + ',\n\nThank you for choosing Sight Savers Optics. We have received your appointment request for ' + sv + ' at ' + st + ', ' + bw + '.\n\nThis is not a confirmed appointment yet. Our team will message or call you to confirm the time.\n\nYour chosen store\n' + st + '\n' + adr + '\nView on Google Maps: ' + SP[2] + '\nPhone: ' + SP[0] + '\nWhatsApp: ' + SP[1] + '\nOpening hours: Open daily, ' + (HRS[f.store] ? HRS[f.store][0] : '') + '\n\nWarm regards,\nThe Sight Savers Optics Team\nhttps://sightsaversoptics.ae/';
      /* form-encoded, not JSON: no CORS pre-check round trip; keepalive lets it finish if the visitor leaves */
      req = fetch('https://formsubmit.co/ajax/info@sightsaversoptics.ae', { method: 'POST', keepalive: true, signal: ac && ac.signal, headers: { Accept: 'application/json' },
        body: new URLSearchParams({ name: f.name, email: f.email, phone: f.tel, service: sv, store: st, preferred_time: bw, language: f.lang, notes: f.notes, whatsapp_reminder: f.remind,
          page: AR ? 'Arabic booking assistant' : 'English booking assistant', _subject: 'Booking request: ' + sv + ' at ' + st, _template: 'table', _captcha: 'false', _honey: f._honey, _autoresponse: auto }) })
        .then(function (r) { return r.json(); })
        .then(function (j) { if (String(j && j.success) !== 'true') { console.warn('FormSubmit:', j && j.message); throw {}; } });
    }
    req
      .then(function () { clearTimeout(tmo); mark('ok'); })
      .catch(function () { clearTimeout(tmo); mark('no'); });
  }

  /* ---------- open / close, focus trap ---------- */
  var closing = 0;
  /* phones: the sheet starts below the sticky header (whose bottom moves while the top strip scrolls away) */
  var hdr = document.querySelector('.hdr');
  function top() { root.style.setProperty('--sa-top', Math.max(0, Math.round(hdr ? hdr.getBoundingClientRect().bottom : 0)) + 'px'); }
  addEventListener('scroll', function () { if (!panel.hidden) top(); }, { passive: true });
  addEventListener('resize', function () { if (!panel.hidden) top(); });
  function open() {
    clearTimeout(closing); top();
    panel.hidden = false; panel.classList.remove('is-closing');
    root.classList.add('is-open');
    launch.setAttribute('aria-expanded', 'true');
    requestAnimationFrame(function () { panel.classList.add('is-in'); });
    render();
  }
  function close() {
    if (panel.hidden) return;
    panel.classList.remove('is-in'); panel.classList.add('is-closing');
    root.classList.remove('is-open');
    launch.setAttribute('aria-expanded', 'false');
    var ms = matchMedia('(prefers-reduced-motion: reduce)').matches ? 0 : 160;
    var done = function () { panel.hidden = true; panel.classList.remove('is-closing'); };
    if (ms) closing = setTimeout(done, ms); else done();
    launch.focus();
  }
  launch.addEventListener('click', function () { if (panel.hidden || panel.classList.contains('is-closing')) open(); else close(); });
  panel.querySelector('.sa-x').addEventListener('click', close);
  btnBack.addEventListener('click', back);
  btnMain.addEventListener('click', home);
  panel.addEventListener('keydown', function (e) {
    if (e.key === 'Escape') { e.preventDefault(); close(); return; }
    if (e.key !== 'Tab') return;
    var f = [].filter.call(panel.querySelectorAll('button, a[href], input, textarea'), function (x) { return !x.disabled && !x.hidden && x.offsetParent !== null; });
    if (!f.length) return;
    var a = f[0], z = f[f.length - 1];
    if (e.shiftKey && document.activeElement === a) { e.preventDefault(); z.focus(); }
    else if (!e.shiftKey && document.activeElement === z) { e.preventDefault(); a.focus(); }
  });

  /* The launcher is always visible (never fades). When the page is at rest and its corner spot would sit on a link, button or field,
     it lifts just above that control (up to 35% of the viewport); otherwise it stays in the corner. */
  var TAP = 'a[href],button,input,select,textarea,label,summary,[role=button],[role=option],[tabindex]:not([tabindex="-1"])';
  var idle = 0;
  function onControl(b, dy) {
    for (var i = 0; i < 5; i++) for (var j = 0; j < 5; j++) {
      var x = b.left - 4 + (b.width + 8) * i / 4, y = b.top - dy - 4 + (b.height + 8) * j / 4;
      if (y < 0) return true;
      var els = document.elementsFromPoint(Math.min(Math.max(x, 0), innerWidth - 1), Math.min(y, innerHeight - 1));
      for (var e = 0; e < els.length; e++) { if (root.contains(els[e])) continue; if (els[e].closest(TAP)) return true; break; }
    }
    return false;
  }
  function place() {
    idle = 0;
    if (launch.hidden || root.classList.contains('is-open')) return;
    var r = launch.getBoundingClientRect(); if (!r.width) return;
    var t = getComputedStyle(launch).transform, m = t && t !== 'none' ? new DOMMatrix(t).m42 : 0;
    var b = { left: r.left, width: r.width, height: r.height, top: r.top - m }, dy = 0, max = innerHeight * 0.35; // b = corner spot
    while (dy <= max && onControl(b, dy)) dy += 8;
    var lift = dy > max ? 0 : dy;
    launch.style.setProperty('--sa-lift', -lift + 'px');
  }
  function rest() { clearTimeout(idle); idle = setTimeout(place, 160); }
  addEventListener('scroll', rest, { passive: true }); addEventListener('resize', rest); addEventListener('load', rest);
  if (/(?:^|\/)(?:book|search)\.html$/.test(location.pathname)) root.classList.add('sa-formpage'); // hidden on phones there (CSS)

  /* Own stylesheet, loaded after the page; the launcher shows once it has its styles (it is fixed, so nothing moves). */
  var css = h('link', { rel: 'stylesheet', href: A.css });
  css.onload = function () { launch.hidden = false; place(); };
  document.head.appendChild(css);
  document.body.appendChild(root);
})();
