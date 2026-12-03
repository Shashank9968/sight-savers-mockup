/* Sight Savers Optics · WordPress shim. Loaded before the site scripts.
   The site JS was written for static files (book.html, ar/book.html, ../book.html). This maps those
   links to WordPress page URLs (window.SSO_WP, printed by functions.php) wherever scripts create them
   (search dropdown and results, booking confirmation), and replaces the static site's sso-lang redirect,
   which derived the page from location.pathname. Nothing is sent anywhere. */
(function () {
  'use strict';
  var W = window.SSO_WP;
  if (!W) return;
  /* Scripts build image and data URLs as SSO_A + 'assets/…' (see build_theme.py). */
  window.SSO_A = String(W.theme).replace(/\/?$/, '/');
  var RE = /^(\.\.\/|ar\/)?([a-z0-9-]+)\.html(\?[^#]*)?(#.*)?$/;

  /* 'book.html?s=eye' as written on the current page -> WordPress URL (or null if not a site page). */
  function map(u) {
    var m = RE.exec(u || '');
    if (!m) return null;
    var lang = m[1] === '../' ? 'en' : m[1] === 'ar/' ? 'ar' : W.lang;
    var key = m[2];
    if (key === 'ar' && !m[1]) { lang = 'ar'; key = 'index'; }      // ar.html = Arabic home
    if (!(W.urls[lang] || {})[key]) lang = 'en';                     // no Arabic copy of this page yet
    var base = (W.urls[lang] || {})[key];
    if (!base) return null;
    var q = m[3] || '';
    return base + (q ? (base.indexOf('?') < 0 ? q : '&' + q.slice(1)) : '') + (m[4] || '');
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

  /* Language preference, as in the static site: remember the EN/ع choice and send returning
     visitors to the same page in their language. */
  var KEY = 'sso-lang';
  var isAr = W.lang === 'ar';
  document.querySelectorAll('.info-lang-btn, a.lang, a[hreflang]').forEach(function (a) {
    a.addEventListener('click', function () {
      try { localStorage.setItem(KEY, a.getAttribute('lang') === 'ar' ? 'ar' : 'en'); } catch (e) {}
    });
  });
  var forced = new URLSearchParams(location.search).get('lang');
  if (forced === 'en' || forced === 'ar') {
    try { localStorage.setItem(KEY, forced); } catch (e) {}
    return;
  }
  try {
    var pref = localStorage.getItem(KEY);
    var other = pref === 'ar' && !isAr ? W.urls.ar[W.page] : pref === 'en' && isAr ? W.urls.en[W.page] : '';
    if (other) location.replace(other + location.search + location.hash);
  } catch (e) {}
})();
