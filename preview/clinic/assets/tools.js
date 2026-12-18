/* Sight Savers Optics · visitor tools engine (P2-14 lens advisor, P2-15 myopia habits quiz, P2-16 next eye test).
   Markup is server-rendered (fieldset per question) so the page reads without JS; this script turns it
   into one question per step. Per-tool copy lives in the page's <script type="application/json" class="tl-data">.
   Answers stay in memory only. */
(function () {
  'use strict';
  var COMPUTE = {
    // P2-14 rules: tools-spec.md "Result logic"; order = priority, then table order
    lens: function (a, D) {
      var R = D.results, out = [];
      var ag = /^(2-6|6\+)$/.test(a.q1) || /^(often|some)$/.test(a.q2);
      if (ag) out.push('antiglare');
      if (a.q6 === 'yes') out.push('progressive');
      if (/^(1-3|3\+)$/.test(a.q3)) out.push('photochromic');
      if (a.q5 === 'high') out.push('thin');
      if (a.q4 === 'often' || a.q3 === '3+') out.push('polarised');
      if (a.q1 === '6+') out.push('bluelight');
      // fallback: nothing matched, or a low/unknown prescription with no anti-glare or progressive line yet
      if (!out.length || (/^(low|dk)$/.test(a.q5) && !ag && a.q6 !== 'yes')) out.push('standard');
      out = out.slice(0, 5);
      var top = R[out[0]];
      return { title: D.ui.resTitle, summary: D.ui.resSummary, img: top.img,
        list: out.map(function (k) { return { h: R[k].h, p: R[k].p }; }),
        notes: [D.ui.resNote, D.ui.brands], disclaimer: D.ui.disclaimer, keys: out,
        x: join(out.map(function (k) { return text(R[k].h).replace(/\.$/, ''); }), D.ui.hand) };
    },
    // P2-15 rules: tools-spec.md "Result logic" (awareness points, not a medical score)
    myopia: function (a, D) {
      var P = { q2: { '1-3': 1, '3+': 2 }, q3: { '1-2': 1, lt1: 2 }, q4: { one: 1, both: 2 }, q5: { some: 2, often: 3 }, q6: { some: 2, often: 3 } };
      var total = 0;
      for (var q in P) total += P[q][a[q]] || 0;
      // any "often" on Q5/Q6 is 3 points, so it already lifts A to at least B
      var lv = a.q7 === 'yes' ? 'D' : (total >= 6 || (a.q5 === 'often' && a.q6 === 'often')) ? 'C' : total >= 3 ? 'B' : 'A';
      var R = D.results[lv], U = D.ui, notes = [];
      if (lv === 'B' || lv === 'C') notes.push(a.q1 === 'u7' ? U.ageUnder7 : U.ageMyo);
      if (a.q8 === 'gt1' || a.q8 === 'never') notes.push(U.regular);
      notes.push(U.habits);
      return { title: R.h, summary: R.p, img: R.img, strip: R.strip, notes: notes,
        disclaimer: U.disclaimer, keys: [lv, 'pts' + total], book: lv === 'D' ? 'myo' : 'eye', x: U.hand.age[a.q1] };
    },
    // P2-16 rules: tools-spec.md "Result logic" (College of Optometrists intervals, general guidance)
    eyetest: function (a, D) {
      var U = D.ui, glasses = a.i2 === 'yes', months = a.i1 === '16+' ? 24 : glasses ? 6 : 12, notes = [];
      if (a.i1 === '7-15' && glasses) notes.push(U.progressing);
      if (a.i3 === 'yes') { months = Math.min(months, 12); notes.push(U.diabetes); }
      if (a.i4 === 'yes') notes.push(U.family);
      var now = new Date(), thisMonth = new Date(now.getFullYear(), now.getMonth(), 1), due = null, m;
      if (a.i5 === 'date' && (m = /^(\d{4})-(\d{2})$/.exec(a.i5m || ''))) due = new Date(+m[1], +m[2] - 1 + months, 1);
      var past = !due || due < thisMonth, mon = function (d) { return U.months[d.getMonth()] + ' ' + bdi(d.getFullYear()); };
      var x = past ? U.hand.now : U.hand.around.replace('{m}', U.months[due.getMonth()] + ' ' + due.getFullYear());
      var title = past ? U.headNow : U.headAround.replace('{m}', mon(due));
      var summary = !due ? U.unsure : past ? U.dueNow : U.dueLine.replace('{m}', mon(due));
      notes.unshift(U.intervalLine.replace('{i}', U.intervals[months]));
      // reminder: all-day event on the due month, or next month when it may already be due
      var on = past ? new Date(now.getFullYear(), now.getMonth() + 1, 1) : due;
      return { title: title, summary: summary, img: D.img, notes: notes, disclaimer: U.disclaimer,
        cal: calendar(on, past ? U.remind : U.addCal, U), keys: [months + 'm', past ? 'now' : ymd(due)], book: 'eye', x: x };
    }
  };
  function bdi(n) { return '<bdi dir="ltr" translate="no" class="notranslate">' + n + '</bdi>'; }
  function text(h) { var d = document.createElement('div'); d.innerHTML = h; return d.textContent.replace(/\s+/g, ' ').trim(); }
  function join(l, E) { return l.length < 2 ? l.join('') : l.slice(0, -1).join(E.sep || ', ') + (E.and || ' and ') + l[l.length - 1]; }
  // "Based on your answers ..." line: {qN} -> phrase for that answer, {list} -> every answered phrase joined
  function echo(a, U) {
    var E = U.echo, M = E.m, ph = function (k) {
      var v = M[k][a[k]] || '', m = k === 'i5' && /^(\d{4})-(\d{2})$/.exec(a.i5m || '');
      return m ? v.replace('{m}', U.months[+m[2] - 1] + ' ' + bdi(m[1])) : v;
    };
    if (E.t.indexOf('{list}') > -1) return E.t.replace('{list}', join(Object.keys(M).map(ph).filter(Boolean), E));
    return E.t.replace(/\{(\w+)\}/g, function (_, k) { return ph(k); });
  }
  function pad(n) { return (n < 10 ? '0' : '') + n; }
  function ymd(d) { return d.getFullYear() + pad(d.getMonth() + 1) + pad(d.getDate()); }
  function calendar(on, label, U) {
    var end = new Date(on.getFullYear(), on.getMonth(), on.getDate() + 1), book = new URL(U.bookUrl, location.href).href;
    var esc = function (s) { return s.replace(/([\\;,])/g, '\\$1'); }, now = new Date().toISOString().replace(/[-:]|\.\d+/g, '');
    var ics = ['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//Sight Savers Optics//Eye test reminder//EN', 'CALSCALE:GREGORIAN', 'METHOD:PUBLISH',
      'BEGIN:VEVENT', 'UID:eye-test-' + ymd(on) + '-' + now + '@sightsaversoptics', 'DTSTAMP:' + now, 'DTSTART;VALUE=DATE:' + ymd(on),
      'DTEND;VALUE=DATE:' + ymd(end), 'SUMMARY:' + esc(U.calTitle), 'DESCRIPTION:' + esc(U.calDesc + ' ' + book), 'TRANSP:TRANSPARENT',
      'END:VEVENT', 'END:VCALENDAR', ''].join('\r\n');
    return { label: label, google: U.google, file: U.calFile,
      ics: 'data:text/calendar;charset=utf-8,' + encodeURIComponent(ics),
      gcal: 'https://calendar.google.com/calendar/render?action=TEMPLATE&text=' + encodeURIComponent(U.calTitle) +
        '&dates=' + ymd(on) + '/' + ymd(end) + '&details=' + encodeURIComponent(U.calDesc + ' ' + book) };
  }

  function boot(card) {
    var D = JSON.parse(card.querySelector('.tl-data').textContent);
    var form = card.querySelector('.tl-form'), steps = [].slice.call(form.querySelectorAll('.tl-step'));
    var count = card.querySelector('.tl-count'), fill = card.querySelector('.tl-fill');
    var back = card.querySelector('.tl-back'), next = card.querySelector('.tl-next'), err = card.querySelector('.tl-err');
    var res = card.querySelector('.tl-result'), prog = card.querySelector('.tl-prog');
    var i = 0, book = card.querySelector('.btn-book'), bookHref = book && book.getAttribute('href');
    var t0 = new Date(), thisMonth = t0.getFullYear() + '-' + pad(t0.getMonth() + 1);
    card.classList.add('tl-js');
    [].forEach.call(card.querySelectorAll('input[type=month]'), function (el) { el.max = thisMonth; });
    var wa = card.querySelector('.tl-cta .btn-wa'), wa0 = wa && [wa.getAttribute('href'), wa.dataset.wa];

    function needs(s) {  // a chosen option that needs a companion field (month of last test); valid = YYYY-MM, not in the future
      var r = s.querySelector('input[data-needs]:checked'), f = r && document.getElementById(r.getAttribute('data-needs'));
      return f && !(/^\d{4}-\d{2}$/.test(f.value) && f.value <= thisMonth) ? f : null;
    }
    function answered(s) {
      if (needs(s)) return false;
      if (s.hasAttribute('data-optional')) return true;
      return [].some.call(s.querySelectorAll('input'), function (el) {
        return el.type === 'radio' || el.type === 'checkbox' ? el.checked : !!el.value;
      });
    }
    function answers() {  // radio -> value, checkbox -> [values], month -> 'YYYY-MM' (a chosen radio such as "never" wins)
      var a = {};
      steps.forEach(function (s) {
        [].forEach.call(s.querySelectorAll('input'), function (el) {
          if (el.type === 'checkbox') { (a[el.name] = a[el.name] || []); if (el.checked) a[el.name].push(el.value); }
          else if (el.type === 'radio') { if (el.checked) a[el.name] = el.value; }
          else if (el.value && !(el.name in a)) a[el.name] = el.value;
        });
      });
      return a;
    }
    function animate(el, cls) {
      el.classList.remove('tl-fwd', 'tl-bwd'); void el.offsetWidth; el.classList.add(cls);
    }
    function show(n, cls) {
      i = n;
      steps.forEach(function (s, k) { s.hidden = k !== n; });
      count.innerHTML = D.ui.qOf.replace('{n}', bdi(n + 1)).replace('{t}', bdi(steps.length));
      fill.style.transform = 'scaleX(' + (n + 1) / steps.length + ')';
      back.classList.toggle('tl-off', n === 0);
      back.disabled = n === 0;
      next.querySelector('span').textContent = n === steps.length - 1 ? D.ui.see : D.ui.next;
      setErr(false);
      if (cls) { animate(steps[n], cls); steps[n].querySelector('legend').focus(); }
    }
    function setErr(on, msg) { err.textContent = on ? msg || D.ui.need : ''; err.hidden = !on; }

    form.addEventListener('change', function (e) {
      var el = e.target, s = el.closest('.tl-step');
      if (el.type === 'month' && el.value) { var r = s.querySelector('input[data-needs="' + el.id + '"]'); if (r) r.checked = true; }
      if (answered(steps[i])) setErr(false);
    });
    back.addEventListener('click', function () { if (i > 0) show(i - 1, 'tl-bwd'); });
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      if (!answered(steps[i])) { var m = needs(steps[i]); setErr(true, m && D.ui.needMonth); (m || steps[i].querySelector('input')).focus(); return; }
      if (i < steps.length - 1) return show(i + 1, 'tl-fwd');
      render(COMPUTE[D.tool](answers(), D));
    });
    card.querySelector('.tl-restart').addEventListener('click', function () {
      form.reset(); if (book) book.setAttribute('href', bookHref);
      if (wa) { wa.setAttribute('href', wa0[0]); wa.dataset.wa = wa0[1]; }
      try { sessionStorage.removeItem('sso-visit-note'); } catch (e) {}
      res.hidden = true; res.innerHTML = ''; form.hidden = false; prog.hidden = false;
      card.classList.remove('tl-done'); show(0, 'tl-bwd');
    });

    function render(r) {
      var h = '', pic = function (im) {
        return '<img src="' + im.src + '" width="' + im.w + '" height="' + im.h + '" alt="' + (im.alt || '') + '" decoding="async">';
      };
      var U = D.ui, now = new Date(), a = answers(), ec = echo(a, U);
      h += '<div class="tl-vn-meta"><p class="tl-label">' + U.label + '</p><time datetime="' + now.toISOString().slice(0, 10) + '">' +
        now.toLocaleDateString(document.documentElement.lang === 'ar' ? 'ar-u-nu-latn' : 'en-GB', { day: 'numeric', month: 'long', year: 'numeric' }) +
        '</time></div><p class="tl-echo">' + ec + '</p>';
      h += '<div class="tl-res-top">' + (r.strip ? '<figure class="tl-media tl-strip">' + r.strip.map(pic).join('') + '</figure>'
          : '<figure class="tl-media' + (r.img.fit === 'contain' ? ' tl-contain' : '') + '">' + pic(r.img) + '</figure>') +
        '<div class="tl-res-txt">' +
        '<h2 class="tl-rh" tabindex="-1">' + r.title + '</h2><p class="tl-sum">' + r.summary + '</p></div></div>';
      if (r.list) h += '<ol class="gf-ol tl-list">' + r.list.map(function (x, k) {
        return '<li><span class="n">' + (k < 9 ? '0' : '') + (k + 1) + '</span><h3>' + x.h + '</h3><p>' + x.p + '</p></li>';
      }).join('') + '</ol>';
      (r.notes || []).forEach(function (n) { h += '<p class="tl-note">' + n + '</p>'; });
      if (r.disclaimer) h += '<p class="tl-disc">' + r.disclaimer + '</p>';
      if (r.cal) h += '<div class="tl-cal"><a class="btn btn-line" href="' + r.cal.ics + '" download="' + r.cal.file + '">' + r.cal.label + '</a>' +
        '<a class="btn btn-line" href="' + r.cal.gcal + '" target="_blank" rel="noopener">' + r.cal.google + '</a></div>';
      h += '<div class="tl-vn-foot"><button type="button" class="tl-copy"><span aria-live="polite">' + U.copy + '</span></button></div>';
      res.innerHTML = h;
      // handoff carries only general context (r.x: age group / lens options / timing), never health answers
      var bn = U.hand.book.replace('{x}', r.x), wm = U.hand.wa.replace('{x}', r.x), keep = function () {
        try { sessionStorage.setItem('sso-visit-note', bn); } catch (e) {}
      };
      keep();
      if (book) {
        book.setAttribute('href', (r.book ? bookHref.replace(/([?&]s=)[^&#]*/, '$1' + r.book) : bookHref) + (bookHref.indexOf('?') > -1 ? '&' : '?') + 'note=' + encodeURIComponent(bn));
        book.onclick = keep;
      }
      if (wa) { wa.dataset.wa = wm; wa.setAttribute('href', wa0[0].replace(/\?.*$/, '') + '?text=' + encodeURIComponent(wm)); }
      var plain = [U.label + ' · ' + text(res.querySelector('time').textContent), '', text(ec), '', text(r.title), text(r.summary)]
        .concat((r.list || []).map(function (x, k) { return (k + 1) + '. ' + text(x.h) + ' ' + text(x.p); }))
        .concat([''], (r.notes || []).map(text), [text(r.disclaimer || ''), '', U.site + ' · ' + location.href.split(/[?#]/)[0]]).join('\n');
      var cb = res.querySelector('.tl-copy'), cl = cb.firstChild, ct;
      cb.addEventListener('click', function () {
        var done = function () { cl.textContent = U.copied; cb.classList.add('tl-ok'); clearTimeout(ct);
          ct = setTimeout(function () { cl.textContent = U.copy; cb.classList.remove('tl-ok'); }, 2500); };
        var old = function () {  // fallback for http:// previews and older browsers
          var t = document.createElement('textarea'); t.value = plain; t.setAttribute('readonly', ''); t.style.cssText = 'position:fixed;opacity:0';
          document.body.appendChild(t); t.select(); try { if (document.execCommand('copy')) done(); } catch (e) {} t.remove(); cb.focus();
        };
        if (navigator.clipboard && window.isSecureContext) navigator.clipboard.writeText(plain).then(done, old); else old();
      });
      res.setAttribute('data-keys', (r.keys || []).join(' '));
      form.hidden = true; prog.hidden = true; res.hidden = false;
      card.classList.add('tl-done');
      animate(res, 'tl-fwd');
      res.querySelector('.tl-rh').focus();
    }
    show(0);
  }
  [].forEach.call(document.querySelectorAll('.tl-card'), boot);
})();
