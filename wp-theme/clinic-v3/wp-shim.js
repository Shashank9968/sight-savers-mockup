/* Sight Savers Optics · WordPress shim (theme v3). Loaded before the site scripts.
   The site JS was written for static files (book.html, ../book.html, stores/karama.html). This maps those links to
   WordPress page URLs (window.SSO_WP, printed by functions.php) wherever scripts create them: search dropdown and
   results, booking confirmation, chat. Links the search builds from the theme folder (data-root) are mapped too.
   It also points the chat's booking at the theme's own booking handler. Nothing is sent anywhere by this file. */
(function () {
  'use strict';
  var W = window.SSO_WP;
  if (!W) return;
  var TB = String(W.theme).replace(/\/?$/, '/');
  var LP = W.lang === 'ar' ? 'ar/' : '';
  var CUR = LP + W.page + '.html';      // this page's address in the static site, e.g. ar/stores/karama.html

  /* Chat bookings go to the same WordPress handler as the booking page (inc/booking.php). */
  if (W.book && window.SSO_ASSIST) {
    window.SSO_ASSIST.post = W.book.url;
    window.SSO_ASSIST.nonce = W.book.nonce;
  }

  function resolve(base, rel) {
    var parts = base.split('/'), bad = false;
    parts.pop();
    rel.split('/').forEach(function (s) {
      if (s === '..') { if (!parts.length) bad = true; parts.pop(); }
      else if (s !== '.' && s !== '') parts.push(s);
    });
    return bad ? null : parts.join('/');
  }

  /* 'book.html?s=eye' as written on the current page -> WordPress URL (or null if not a site page). */
  function map(u) {
    if (!u) return null;
    var base = CUR;
    if (u.indexOf(TB) === 0) { u = u.slice(TB.length); base = LP + 'x.html'; } // search links: data-root + url
    var m = /^([a-z0-9.\/-]*\.html)(\?[^#]*)?(#.*)?$/.exec(u);
    if (!m) return null;
    var p = resolve(base, m[1]);
    if (!p) return null;
    var lang = 'en';
    if (p.indexOf('ar/') === 0) { lang = 'ar'; p = p.slice(3); }
    var key = p.replace(/\.html$/, '');
    if (!(W.urls[lang] || {})[key]) lang = 'en';                 // no Arabic copy of this page
    var url = (W.urls[lang] || {})[key];
    if (!url) return null;
    var q = m[2] || '';
    return url + (q ? (url.indexOf('?') < 0 ? q : '&' + q.slice(1)) : '') + (m[3] || '');
  }
  W.map = map;

  function fix(el) {
    if (el.nodeType !== 1) return;
    var list = el.matches('a[href],form[action]') ? [el] : [];
    list = list.concat([].slice.call(el.querySelectorAll('a[href],form[action]')));
    list.forEach(function (n) {
      var at = n.tagName === 'FORM' ? 'action' : 'href';
      var v = map(n.getAttribute(at));
      if (v) n.setAttribute(at, v);
    });
  }
  fix(document.documentElement);
  new MutationObserver(function (recs) {
    recs.forEach(function (r) {
      if (r.type === 'attributes') fix(r.target);
      else r.addedNodes.forEach(fix);
    });
  }).observe(document.documentElement, { childList: true, subtree: true, attributes: true, attributeFilter: ['href', 'action'] });
})();
