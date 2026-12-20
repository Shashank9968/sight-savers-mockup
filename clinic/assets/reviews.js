/* Reviews slider: scroll-snap track of peeking cards + prev/next + dots + "Read more". No autoplay. */
(function () {
  var rm = matchMedia("(prefers-reduced-motion: reduce)");
  document.querySelectorAll("[data-rv]").forEach(function (root) {
    var tr = root.querySelector(".rv-track"), sl = [].slice.call(tr.children), n = sl.length,
        dots = [].slice.call(root.querySelectorAll(".rv-dot")),
        prev = root.querySelector(".rv-prev"), next = root.querySelector(".rv-next"),
        st = root.querySelector(".rv-status"),
        fmt = root.getAttribute("data-rv-status") || "Review {n} of {t}",
        more = root.getAttribute("data-rv-more") || "Read more",
        less = root.getAttribute("data-rv-less") || "Show less", cur = -1,
        dir = getComputedStyle(tr).direction === "rtl" ? -1 : 1; // RTL: scrollLeft runs 0 → negative
    function off(i) { return Math.abs(sl[i].offsetLeft - sl[0].offsetLeft); }
    function max() { return tr.scrollWidth - tr.clientWidth; }
    function idx() {
      var x = Math.abs(tr.scrollLeft), best = 0;
      if (x >= max() - 2 && max() > 2) return n - 1; // last card can't reach the start edge
      for (var k = 1; k < n; k++) if (Math.abs(off(k) - x) < Math.abs(off(best) - x)) best = k;
      return best;
    }
    function go(i) {
      i = Math.max(0, Math.min(n - 1, i));
      tr.scrollTo({ left: dir * Math.min(off(i), max()), behavior: rm.matches ? "auto" : "smooth" });
    }
    function sync() {
      root.classList.toggle("rv-fit", max() <= 2);
      var i = idx(); if (i === cur) return; cur = i;
      dots.forEach(function (d, k) { if (k === i) d.setAttribute("aria-current", "true"); else d.removeAttribute("aria-current"); });
      prev.setAttribute("aria-disabled", i === 0); next.setAttribute("aria-disabled", i === n - 1);
      st.textContent = fmt.replace("{n}", i + 1).replace("{t}", n);
    }
    // "Read more" only where the 5-line clamp actually cuts the quote.
    function clampCheck() {
      sl.forEach(function (s) {
        var q = s.querySelector(".rv-q"), b = s.querySelector(".rv-more");
        if (!q || !b || b.getAttribute("aria-expanded") === "true") return;
        b.hidden = q.scrollHeight <= q.clientHeight + 1;
      });
    }
    sl.forEach(function (s) {
      var q = s.querySelector(".rv-q"), b = s.querySelector(".rv-more");
      if (!q || !b) return;
      b.addEventListener("click", function () {
        var open = b.getAttribute("aria-expanded") !== "true";
        b.setAttribute("aria-expanded", open);
        q.classList.toggle("is-open", open);
        b.textContent = open ? less : more;
      });
    });
    tr.addEventListener("scroll", sync, { passive: true });
    prev.addEventListener("click", function () { go(idx() - 1); });
    next.addEventListener("click", function () { go(idx() + 1); });
    dots.forEach(function (d, k) { d.addEventListener("click", function () { go(k); }); });
    tr.addEventListener("keydown", function (e) {
      var k = e.key;
      if (k === "ArrowRight") go(idx() + dir); else if (k === "ArrowLeft") go(idx() - dir);
      else if (k === "Home") go(0); else if (k === "End") go(n - 1); else return;
      e.preventDefault();
    });
    addEventListener("resize", function () { var i = cur; cur = -1; tr.scrollLeft = dir * Math.min(off(Math.max(0, i)), max()); clampCheck(); sync(); });
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(clampCheck);
    clampCheck();
    sync();
  });
})();
