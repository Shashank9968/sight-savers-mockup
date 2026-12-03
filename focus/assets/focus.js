/* Sight Savers Optics · "Focus" home: the lens in the hero and the lens cards. */
(function () {
  'use strict';
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* ---- 1 · Hero lens: a sharp circle over a blurred photo ---- */
  function initLens(stage) {
    var HOME = { x: 63, y: 47 };
    var pos = { x: HOME.x, y: HOME.y };
    var userUntil = 0, raf = 0, t0 = performance.now(), visible = true;

    function set(x, y) {
      pos.x = Math.max(12, Math.min(88, x));
      pos.y = Math.max(12, Math.min(88, y));
      stage.style.setProperty('--x', pos.x.toFixed(2) + '%');
      stage.style.setProperty('--y', pos.y.toFixed(2) + '%');
    }
    function fromEvent(e) {
      var r = stage.getBoundingClientRect();
      set((e.clientX - r.left) / r.width * 100, (e.clientY - r.top) / r.height * 100);
    }
    stage.addEventListener('pointermove', function (e) {
      if (e.pointerType === 'mouse' || e.buttons) { userUntil = performance.now() + 2600; fromEvent(e); }
    });
    stage.addEventListener('pointerdown', function (e) { userUntil = performance.now() + 4000; fromEvent(e); });
    set(HOME.x, HOME.y);
    if (reduce) return;

    /* idle drift: a slow figure-of-eight between the two frame lenses */
    function tick(now) {
      raf = 0;
      if (!visible) return;
      if (now > userUntil) {
        var t = (now - t0) / 1000;
        var tx = 50 + 15 * Math.sin(t * 0.45), ty = 48 + 9 * Math.sin(t * 0.9);
        set(pos.x + (tx - pos.x) * 0.04, pos.y + (ty - pos.y) * 0.04);
      }
      raf = requestAnimationFrame(tick);
    }
    if ('IntersectionObserver' in window) {
      new IntersectionObserver(function (es) {
        visible = es[0].isIntersecting;
        if (visible && !raf) raf = requestAnimationFrame(tick);
      }).observe(stage);
    } else {
      raf = requestAnimationFrame(tick);
    }
  }

  /* ---- 2 · Lens cards with cost per day ---- */
  var DAYS_PER_PAIR = { 'Daily': 1, '2-weekly': 14, 'Monthly': 30 };
  var FILTERS = {
    daily: function (p) { return p.rep === 'Daily' && p.type === 'Clear'; },
    monthly: function (p) { return (p.rep === 'Monthly' || p.rep === '2-weekly') && p.type === 'Clear'; },
    toric: function (p) { return p.type === 'Toric'; },
    coloured: function (p) { return p.type === 'Coloured'; }
  };
  var MAX_CARDS = 4;

  function esc(s) {
    return String(s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }
  function lasts(days) {
    if (days >= 60 && days % 30 === 0) return days / 30 + ' months';
    if (days === 30) return '1 month';
    if (days % 7 === 0 && days >= 14) return days / 7 + ' weeks';
    return days + ' days';
  }
  function card(p) {
    var per = DAYS_PER_PAIR[p.rep];
    var days = per && p.pack >= 2 ? Math.floor(p.pack / 2) * per : 0;
    var rows = [['Replace', p.rep], ['Box', p.pack + ' lenses']];
    if (days) rows.push(['Lasts', lasts(days)], ['Per day', 'AED ' + (p.price / days).toFixed(2)]);
    var url = 'lens.html?p=' + encodeURIComponent(p.id), title = p.brand + ' ' + p.name;
    return '<article class="fx-card"><a class="fx-ci" href="' + url + '" tabindex="-1" aria-hidden="true"><img src="' + esc(p.img) + '" alt="" loading="lazy" decoding="async"></a>' +
      '<div class="fx-cb"><p class="fx-brand">' + esc(p.brand) + '</p><h3><a href="' + url + '">' + esc(p.name) + '</a></h3>' +
      '<dl class="fx-spec">' + rows.map(function (r) { return '<div><dt>' + r[0] + '</dt><dd>' + esc(r[1]) + '</dd></div>'; }).join('') + '</dl>' +
      '<div class="fx-buy"><b>AED ' + Math.round(p.price) + '</b><a class="btn btn-ink btn-sm" href="' + url + '" aria-label="Choose power: ' + esc(title) + '">Choose power</a></div></div></article>';
  }
  function initShop(grid) {
    var all = (window.SSO && window.SSO.lenses || []).filter(function (p) { return !p.example; });
    if (!all.length) return;                                   // keep the static card if the data did not load
    var tabs = Array.prototype.slice.call(document.querySelectorAll('.fx-tabs button'));
    function show(key) {
      tabs.forEach(function (b) { b.setAttribute('aria-pressed', String(b.dataset.f === key)); });
      var list = all.filter(FILTERS[key]).sort(function (a, b) { return (b.pop || 0) - (a.pop || 0); }).slice(0, MAX_CARDS);
      grid.innerHTML = list.length ? list.map(card).join('') : '<p class="fx-note">No lenses of this type online yet. Ask us in store.</p>';
    }
    tabs.forEach(function (b) { b.addEventListener('click', function () { show(b.dataset.f); }); });
    show('daily');
  }

  function start() {
    var stage = document.querySelector('[data-lens] .fx-stage');
    if (stage) initLens(stage);
    var grid = document.getElementById('fx-grid');
    if (grid) initShop(grid);
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start); else start();
})();
