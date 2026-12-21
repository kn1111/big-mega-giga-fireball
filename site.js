// 動く絵: 画面に入ったときだけ読み込んで流す。「視差効果を減らす」の人には止めたまま、操作を出す
(function () {
  var vids = [].slice.call(document.querySelectorAll("video[data-src]"));
  var btn = document.querySelector(".motion");
  var paused = matchMedia("(prefers-reduced-motion: reduce)").matches;
  var seen = new Set();
  function update(v) {
    if (paused || !seen.has(v)) { v.pause(); return; }
    if (!v.src) v.src = v.dataset.src;
    v.play().catch(function () {});
  }
  function label() { btn.textContent = paused ? btn.dataset.resume : btn.dataset.pause; }
  btn.addEventListener("click", function () { paused = !paused; label(); vids.forEach(update); });
  label();
  var io = new IntersectionObserver(function (es) {
    es.forEach(function (e) { if (e.isIntersecting) seen.add(e.target); else seen.delete(e.target); update(e.target); });
  }, { threshold: 0.35 });
  vids.forEach(function (v) { io.observe(v); });
})();
