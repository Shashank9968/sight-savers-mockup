/* Reviews slider: scroll-snap track + prev/next + dots. No autoplay. */
(function () {
  var rm = matchMedia("(prefers-reduced-motion: reduce)");
  document.querySelectorAll("[data-rv]").forEach(function (root) {
    var tr = root.querySelector(".rv-track"), n = tr.children.length,
        dots = [].slice.call(root.querySelectorAll(".rv-dot")),
        prev = root.querySelector(".rv-prev"), next = root.querySelector(".rv-next"),
        st = root.querySelector(".rv-status"),
        fmt = root.getAttribute("data-rv-status") || "Review {n} of {t}", cur = -1;
    function idx() { return Math.max(0, Math.min(n - 1, Math.round(tr.scrollLeft / tr.clientWidth))); }
    function go(i) {
      i = Math.max(0, Math.min(n - 1, i));
      tr.scrollTo({ left: i * tr.clientWidth, behavior: rm.matches ? "auto" : "smooth" });
    }
    function sync() {
      var i = idx(); if (i === cur) return; cur = i;
      dots.forEach(function (d, k) { if (k === i) d.setAttribute("aria-current", "true"); else d.removeAttribute("aria-current"); });
      prev.setAttribute("aria-disabled", i === 0); next.setAttribute("aria-disabled", i === n - 1);
      st.textContent = fmt.replace("{n}", i + 1).replace("{t}", n);
    }
    tr.addEventListener("scroll", sync, { passive: true });
    prev.addEventListener("click", function () { go(idx() - 1); });
    next.addEventListener("click", function () { go(idx() + 1); });
    dots.forEach(function (d, k) { d.addEventListener("click", function () { go(k); }); });
    tr.addEventListener("keydown", function (e) {
      var k = e.key;
      if (k === "ArrowRight") go(idx() + 1); else if (k === "ArrowLeft") go(idx() - 1);
      else if (k === "Home") go(0); else if (k === "End") go(n - 1); else return;
      e.preventDefault();
    });
    addEventListener("resize", function () { tr.scrollLeft = idx() * tr.clientWidth; });
    sync();
  });
})();
