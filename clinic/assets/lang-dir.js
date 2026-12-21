/* Keep <html dir> in step with the language actually shown, incl. Google Translate (proxy + Chrome built-in). */
(function () {
  var html = document.documentElement;
  var prim = function (l) { return (l || '').toLowerCase().split('-')[0]; };
  var rtlLang = function (l) { return /^(ar|he|iw|fa|ur)$/.test(prim(l)); };
  // Captured once, before Google can rewrite dir/lang.
  var origLang = html.getAttribute('lang');
  var origDir = html.getAttribute('dir') || (rtlLang(origLang) ? 'rtl' : 'ltr');

  function want() {
    var c = ' ' + html.className + ' ';
    if (c.indexOf(' translated-rtl ') > -1) return 'rtl';
    if (c.indexOf(' translated-ltr ') > -1) return 'ltr';
    var l = html.getAttribute('lang');
    if (l && prim(l) !== prim(origLang)) return rtlLang(l) ? 'rtl' : 'ltr';
    return origDir;
  }

  /* A browser translating our Arabic page to English (or English to Arabic) gives wrong names and wording
     (Karama became "dignity"). We have our own page in that language, so open it instead. */
  var moved = false;
  function ownPage() {
    var from = prim(origLang), to = prim(html.getAttribute('lang'));
    if (moved || from === to || !/^(en|ar)$/.test(from) || !/^(en|ar)$/.test(to)) return;
    var a = document.querySelector('a.info-lang-btn[hreflang="' + to + '"]');
    if (!a) return; // header not parsed yet: apply() runs again when it is
    try {
      if (Date.now() - (+sessionStorage.getItem('sso-own') || 0) < 5000) return; // never bounce back and forth
      sessionStorage.setItem('sso-own', String(Date.now()));
    } catch (e) { return; }
    moved = true;
    location.replace(a.href);
  }

  function apply() {
    ownPage();
    var d = want();
    if (html.getAttribute('dir') !== d) html.setAttribute('dir', d); // guarded: no observer loop
    var a = document.getElementById('sso-assist');
    if (a && a.getAttribute('dir') !== d) a.setAttribute('dir', d);
  }

  apply();
  if (!window.MutationObserver) return;
  new MutationObserver(apply).observe(html, { attributes: true, attributeFilter: ['lang', 'class', 'dir'] });
  function onReady() {
    apply();
    // Assistant root is appended straight to <body>; catch it arriving.
    if (document.body) new MutationObserver(apply).observe(document.body, { childList: true });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', onReady); else onReady();
  window.addEventListener('load', apply);
})();
