/* Low vision · "Seeing around the blind spot" side-by-side animation.
   Left: normal view with a central blind spot. Right: the same view through a magnifying aid,
   zooming smoothly 1x -> 3x so the tree grows out from behind the spot. Runs on requestAnimationFrame
   with GPU transforms only, pauses off-screen, honours reduced motion and has a pause button. */
(function () {
  'use strict';
  var fig = document.getElementById('lv-video'); if (!fig) return;
  var img = fig.querySelector('[data-lvz-img]'), readout = fig.querySelector('[data-lvz-x]');
  var btn = fig.querySelector('[data-lvz-toggle]');
  if (!img || !readout || !btn) return;

  var MAX = 3, HOLD_IN = 1200, ZOOM_IN = 2600, HOLD_OUT = 1800, ZOOM_OUT = 1800, CYCLE = HOLD_IN + ZOOM_IN + HOLD_OUT + ZOOM_OUT;
  var reduced = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var running = false, userPaused = reduced, visible = true, raf = 0, start = 0, offset = 0, lastLabel = '';

  function ease(t) { return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2; }   // easeInOutCubic
  function scaleAt(ms) {
    var t = ms % CYCLE;
    if (t < HOLD_IN) return 1;
    t -= HOLD_IN; if (t < ZOOM_IN) return 1 + (MAX - 1) * ease(t / ZOOM_IN);
    t -= ZOOM_IN; if (t < HOLD_OUT) return MAX;
    t -= HOLD_OUT; return MAX - (MAX - 1) * ease(t / ZOOM_OUT);
  }
  function render(s) {
    img.style.transform = 'scale(' + s.toFixed(4) + ')';
    var label = (Math.round(s * 10) / 10).toFixed(1).replace(/\.0$/, '') + '×';
    if (label !== lastLabel) { readout.textContent = label; lastLabel = label; }
  }
  function frame(now) {
    if (!start) start = now - offset;
    offset = now - start;
    render(scaleAt(offset));
    raf = requestAnimationFrame(frame);
  }
  function sync() {
    var want = visible && !userPaused && !document.hidden;
    if (want && !running) { running = true; start = 0; raf = requestAnimationFrame(frame); }
    else if (!want && running) { running = false; cancelAnimationFrame(raf); }
    btn.setAttribute('aria-pressed', userPaused ? 'true' : 'false');
    fig.classList.toggle('is-paused', userPaused);
  }

  btn.addEventListener('click', function () { userPaused = !userPaused; sync(); });
  document.addEventListener('visibilitychange', sync);
  if ('IntersectionObserver' in window) {
    new IntersectionObserver(function (es) { visible = es[0].isIntersecting; sync(); }, { rootMargin: '100px' }).observe(fig);
  }
  if (reduced) { offset = HOLD_IN + ZOOM_IN; render(MAX); }   // still image: the aided view at full magnification
  else render(1);
  sync();
})();
