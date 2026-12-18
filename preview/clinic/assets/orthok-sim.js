/* Sight Savers Optics · "How Ortho-K works overnight" interactive (adapted from the Cosmos i-Night widget).
   Markup: <div class="oks" data-orthok data-phases='[...]' data-labels='{...}'> with canvas, step texts and a range input.
   Drag the slider from bedtime to morning: the lens gently flattens the cornea and focus moves onto the retina. */
(function () {
  'use strict';
  var C = {
    bg: '#F6F9FD', grid: 'rgba(29,62,104,.05)', sclera: '#FFFFFF', scleraLine: 'rgba(29,62,104,.18)',
    iris: 'rgba(74,127,193,.45)', pupil: '#1D242B', retina: 'rgba(29,62,104,.28)', label: 'rgba(74,85,96,.85)',
    cornea: '#2E3A46', lens: '74,127,193', press: '150,28,49', ray: '74,127,193', off: 'rgba(150,28,49,.85)', on: 'rgba(30,107,70,.95)'
  };
  function lerp(a, b, t) { return a + (b - a) * t; }
  function clamp(v, lo, hi) { return Math.max(lo, Math.min(hi, v)); }
  function ease(t) { return t < 0.5 ? 2 * t * t : -1 + (4 - 2 * t) * t; }
  function clock(pct) {
    var mins = Math.round(pct / 100 * 540), h = 22 + Math.floor(mins / 60), m = mins % 60;
    if (h >= 24) h -= 24;
    var ap = h >= 12 && h < 24 ? 'PM' : 'AM'; if (h >= 22) ap = 'PM';
    var h12 = h === 0 ? 12 : (h > 12 ? h - 12 : h);
    return h12 + ':' + (m < 10 ? '0' : '') + m + ' ' + ap;
  }

  function init(root) {
    var canvas = root.querySelector('canvas'), slider = root.querySelector('input[type=range]');
    var stepEl = root.querySelector('[data-oks-step]'), titleEl = root.querySelector('[data-oks-title]'), subEl = root.querySelector('[data-oks-sub]');
    var fill = root.querySelector('[data-oks-fill]');
    var phases = JSON.parse(root.getAttribute('data-phases') || '[]');
    var L = JSON.parse(root.getAttribute('data-labels') || '{}');
    var font = getComputedStyle(root).fontFamily || 'sans-serif';
    var W = 480, H = 280, ctx = canvas.getContext('2d'), last = -1;

    function size() {
      var dpr = Math.min(window.devicePixelRatio || 1, 3);
      canvas.width = W * dpr; canvas.height = H * dpr;
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    }
    function text(s, x, y, px, color, align) {
      ctx.fillStyle = color; ctx.font = '500 ' + px + 'px ' + font; ctx.textAlign = align || 'center'; ctx.fillText(s, x, y);
    }
    function draw(pct) {
      var t = clamp(pct / 100, 0, 1), cx = W / 2, cy = H / 2 + 4, ERX = 100, ERY = 72;
      ctx.clearRect(0, 0, W, H);
      ctx.fillStyle = C.bg; ctx.fillRect(0, 0, W, H);
      ctx.strokeStyle = C.grid; ctx.lineWidth = 1;
      for (var x = 0; x < W; x += 32) { ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, H); ctx.stroke(); }
      for (var y = 0; y < H; y += 32) { ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(W, y); ctx.stroke(); }
      var glow = ctx.createRadialGradient(cx, cy, 0, cx, cy, 150);
      glow.addColorStop(0, 'rgba(205,225,247,' + (0.35 + t * 0.35) + ')'); glow.addColorStop(1, 'rgba(205,225,247,0)');
      ctx.fillStyle = glow; ctx.fillRect(0, 0, W, H);
      // eye
      ctx.beginPath(); ctx.ellipse(cx, cy, ERX, ERY, 0, 0, Math.PI * 2);
      ctx.fillStyle = C.sclera; ctx.fill(); ctx.strokeStyle = C.scleraLine; ctx.lineWidth = 1.5; ctx.stroke();
      ctx.beginPath(); ctx.arc(cx, cy, 36, 0, Math.PI * 2); ctx.strokeStyle = C.iris; ctx.lineWidth = 10; ctx.stroke();
      ctx.beginPath(); ctx.arc(cx, cy, 18, 0, Math.PI * 2); ctx.fillStyle = C.pupil; ctx.fill();
      ctx.beginPath(); ctx.arc(cx - 6, cy - 6, 3, 0, Math.PI * 2); ctx.fillStyle = 'rgba(255,255,255,.3)'; ctx.fill();
      // retina
      var retX = cx + ERX - 10;
      ctx.beginPath(); ctx.moveTo(retX, cy - 48); ctx.lineTo(retX, cy + 48);
      ctx.strokeStyle = C.retina; ctx.lineWidth = 1.5; ctx.setLineDash([3, 5]); ctx.stroke(); ctx.setLineDash([]);
      text(L.retina || 'retina', retX, cy + 64, 12, C.label);
      // cornea flattens overnight
      var cornX = cx - ERX + 2, bulge = lerp(52, 10, ease(t)), cornH = 80;
      ctx.beginPath(); ctx.moveTo(cornX, cy - cornH / 2); ctx.quadraticCurveTo(cornX - bulge, cy, cornX, cy + cornH / 2);
      ctx.strokeStyle = C.cornea; ctx.lineWidth = 3; ctx.lineCap = 'round'; ctx.stroke();
      text(L.cornea || 'cornea', cornX - bulge - 22, cy - cornH / 2 - 8, 12, C.label);
      // lens, fades out when removed in the morning
      if (pct < 97) {
        var la = clamp(1 - (pct - 87) / 10, 0, 1), loff = 14, lb = lerp(64, 24, ease(t));
        ctx.beginPath(); ctx.moveTo(cornX - loff, cy - cornH / 2 + 10); ctx.quadraticCurveTo(cornX - loff - lb, cy, cornX - loff, cy + cornH / 2 - 10);
        ctx.strokeStyle = 'rgba(' + C.lens + ',' + (la * 0.9).toFixed(2) + ')'; ctx.lineWidth = 2.5; ctx.stroke();
        text(L.lens || 'Ortho-K lens', cornX - loff - lb - 22, cy + cornH / 2 + 16, 11, 'rgba(' + C.lens + ',' + (la * 0.85).toFixed(2) + ')');
      }
      // gentle pressure
      if (pct > 8 && pct < 90) {
        var pa = clamp(Math.min((pct - 8) / 12, (90 - pct) / 12), 0, 0.6);
        ctx.strokeStyle = 'rgba(' + C.press + ',' + pa.toFixed(2) + ')'; ctx.lineWidth = 1.5;
        [-26, 0, 26].forEach(function (oy) {
          var a1 = cornX - 22, a2 = cornX - 5;
          ctx.beginPath(); ctx.moveTo(a1, cy + oy); ctx.lineTo(a2, cy + oy); ctx.stroke();
          ctx.beginPath(); ctx.moveTo(a2, cy + oy); ctx.lineTo(a2 - 5, cy + oy - 3); ctx.moveTo(a2, cy + oy); ctx.lineTo(a2 - 5, cy + oy + 3); ctx.stroke();
        });
      }
      // light rays and where they focus
      var focusX = lerp(cx - 16, retX - 3, ease(t)), onRetina = t > 0.9;
      ctx.setLineDash([4, 5]); ctx.strokeStyle = 'rgba(' + C.ray + ',' + (onRetina ? 0.6 : 0.3) + ')'; ctx.lineWidth = 1.2;
      ctx.beginPath(); ctx.moveTo(cornX - 90, cy - 18); ctx.lineTo(focusX, cy); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(cornX - 90, cy + 18); ctx.lineTo(focusX, cy); ctx.stroke(); ctx.setLineDash([]);
      ctx.beginPath(); ctx.arc(focusX, cy, 5, 0, Math.PI * 2); ctx.fillStyle = onRetina ? C.on : C.off; ctx.fill();
      ctx.save(); ctx.direction = 'ltr'; text(clock(pct), W - 14, 22, 12, C.label, 'right'); ctx.restore();
    }
    function phaseAt(pct) { var p = phases[0]; for (var i = 0; i < phases.length; i++) if (pct >= phases[i].at) p = phases[i]; return p; }
    function update() {
      var pct = parseInt(slider.value, 10) || 0;
      draw(pct);
      if (fill) fill.style.width = pct + '%';
      slider.setAttribute('aria-valuetext', clock(pct));
      var ph = phaseAt(pct);
      if (ph && ph.at !== last) { last = ph.at; stepEl.textContent = ph.step; titleEl.textContent = ph.title; subEl.textContent = ph.sub; syncSteps(ph.at); }
    }
    // Boxed step list beside the diagram: highlights the current step; a click moves the slider there.
    var sec = root.closest('section'), stepBtns = sec ? sec.querySelectorAll('[data-ok-at]') : [];
    function syncSteps(at) {
      Array.prototype.forEach.call(stepBtns, function (b) { var on = parseInt(b.getAttribute('data-ok-at'), 10) === at; b.classList.toggle('on', on); b.setAttribute('aria-pressed', on ? 'true' : 'false'); });
    }
    Array.prototype.forEach.call(stepBtns, function (b) {
      b.addEventListener('click', function () { slider.value = Math.min(100, parseInt(b.getAttribute('data-ok-at'), 10) + 2); update(); });
    });
    size(); update();
    slider.addEventListener('input', update);
    window.addEventListener('resize', function () { size(); draw(parseInt(slider.value, 10) || 0); });
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(function () { draw(parseInt(slider.value, 10) || 0); });
  }
  function boot() { Array.prototype.forEach.call(document.querySelectorAll('[data-orthok]'), init); }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot); else boot();
})();
