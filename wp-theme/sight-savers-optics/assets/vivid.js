/* Sight Savers Optics · site-wide finishing behaviour.
   1. Brand ribbon pause control (moving content needs a pause, WCAG 2.2.2).
   2. Phone action bar: Book / WhatsApp / Call, shown after the first screen, hidden near the footer.
   3. "Come into focus": photos sharpen as they enter view, the site's optical motif. */
(function () {
  'use strict';
  var d = document, root = d.documentElement;
  var AR = (root.getAttribute('lang') || '').indexOf('ar') === 0;
  var reduced = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* 1. ribbon pause */
  Array.prototype.forEach.call(d.querySelectorAll('[data-vv-rb]'), function (btn) {
    var rib = btn.closest('.vv-ribbon');
    btn.addEventListener('click', function () {
      var paused = !rib.classList.contains('is-paused');
      rib.classList.toggle('is-paused', paused);
      btn.setAttribute('aria-pressed', paused ? 'true' : 'false');
    });
  });

  /* 2. phone action bar */
  function buildBar() {
    if (/\/book(\.html)?\/?$/.test(location.pathname) || d.querySelector('form[data-book], .bk-form')) return;
    // the page's own booking link first (it pre-selects this page's service), the header's as a fallback
    var book = d.querySelector('main a.btn-book[href]') || d.querySelector('header a.btn-book[href]');
    var wa = d.querySelector('a.btn-wa[href^="https://wa.me"]');
    if (!book) return;
    var L = AR ? { book: 'احجز زيارة', wa: 'واتساب', call: 'اتصل', label: 'إجراءات سريعة' }
               : { book: 'Book a visit', wa: 'WhatsApp', call: 'Call', label: 'Quick actions' };
    var bar = d.createElement('nav');
    bar.className = 'vv-bar'; bar.setAttribute('aria-label', L.label);
    bar.innerHTML =
      '<a class="vv-bar-b vv-bar-book" href="' + book.getAttribute('href') + '"><svg class="ico" aria-hidden="true"><use href="#i-cal"/></svg><span>' + L.book + '</span></a>' +
      (wa ? '<a class="vv-bar-b vv-bar-wa" href="' + wa.getAttribute('href') + '" target="_blank" rel="noopener"><svg class="ico" aria-hidden="true"><use href="#i-wa"/></svg><span>' + L.wa + '</span></a>' : '') +
      '<a class="vv-bar-b vv-bar-call" href="tel:+971567103775"><svg class="ico" aria-hidden="true"><use href="#i-phone"/></svg><span>' + L.call + '</span></a>';
    d.body.appendChild(bar);
    root.classList.add('has-vv-bar');
    var foot = d.querySelector('footer'), nearFoot = false, ticking = false;
    function sync() {
      ticking = false;
      var show = window.scrollY > window.innerHeight * 0.6 && !nearFoot;
      bar.classList.toggle('is-on', show);
      bar.toggleAttribute('inert', !show);
    }
    if (foot && 'IntersectionObserver' in window) {
      new IntersectionObserver(function (es) { nearFoot = es[0].isIntersecting; sync(); }).observe(foot);
    }
    window.addEventListener('scroll', function () { if (!ticking) { ticking = true; requestAnimationFrame(sync); } }, { passive: true });
    sync();
  }

  /* 3. photos come into focus as they enter the view */
  function focusIn() {
    if (reduced || !('IntersectionObserver' in window)) return;
    var sel = 'main figure img, main .hs-sv-ph img, main .bf-i img, main .hs-st img, main .lx-pillar-ph img, main .lx-ph img, main .sp-rel img';
    var imgs = Array.prototype.filter.call(d.querySelectorAll(sel), function (i) {
      return i.getBoundingClientRect().top > window.innerHeight; // only what is still below the first screen
    });
    if (!imgs.length) return;
    imgs.forEach(function (i) { i.classList.add('vv-blur'); });
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) {
        if (!e.isIntersecting) return;
        e.target.classList.add('vv-sharp');
        io.unobserve(e.target);
      });
    }, { rootMargin: '0px 0px -8% 0px', threshold: 0.15 });
    imgs.forEach(function (i) { io.observe(i); });
    // safety: when the visitor reaches the end of the page, nothing stays blurred
    window.addEventListener('scroll', function () {
      if (window.innerHeight + window.scrollY >= d.documentElement.scrollHeight - 40) {
        imgs.forEach(function (i) { i.classList.add('vv-sharp'); });
      }
    }, { passive: true });
  }

  /* 4. specialist pages: mark the section being read in the "On this page" list */
  function tocSpy() {
    var links = Array.prototype.slice.call(d.querySelectorAll('.sp-toc a[href^="#"]'));
    if (!links.length || !('IntersectionObserver' in window)) return;
    var map = {}, current = null;
    links.forEach(function (a) { var t = d.getElementById(a.getAttribute('href').slice(1)); if (t) map[t.id] = a; });
    function mark(id) {
      if (id === current) return; current = id;
      links.forEach(function (a) { if (map[id] === a) a.setAttribute('aria-current', 'true'); else a.removeAttribute('aria-current'); });
    }
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) mark(e.target.id); });
    }, { rootMargin: '-35% 0px -55% 0px' });
    Object.keys(map).forEach(function (id) { io.observe(d.getElementById(id)); });
  }

  function boot() { buildBar(); focusIn(); tocSpy(); }
  if (d.readyState === 'loading') d.addEventListener('DOMContentLoaded', boot); else boot();
})();
