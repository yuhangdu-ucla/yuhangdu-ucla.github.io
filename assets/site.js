/* Yuhang Du: personal homepage. Small progressive enhancements; the page reads fine without this file. */
(function () {
  var doc = document.documentElement;

  // theme: follows the system until the visitor picks one
  var sysLight = window.matchMedia("(prefers-color-scheme: light)");
  function isLight() { return doc.dataset.theme ? doc.dataset.theme === "light" : sysLight.matches; }

  // the sky dial on the first screen: night on top, dusk below; each switch turns it half a revolution, always the
  // same way round. --turn is on the root so the small dial in the switch turns with it.
  var hero = document.getElementById("hero"), sky = document.getElementById("sky");
  var turn = isLight() ? 180 : 0;
  function setTurn() { doc.style.setProperty("--turn", turn + "deg"); }
  setTurn();
  if (hero && sky) {
    var planet = hero.querySelector(".planet");
    var layout = function () {
      var h = hero.getBoundingClientRect(), p = planet.getBoundingClientRect();
      var W = h.width, H = h.height, D = 0.1 * H;
      var st = sky.style;
      st.setProperty("--W", W + "px"); st.setProperty("--H", H + "px"); st.setProperty("--D", D + "px");
      st.setProperty("--R", Math.ceil(Math.hypot(W / 2, H + D)) + 4 + "px");
      st.setProperty("--px", p.left - h.left + p.width / 2 + "px"); st.setProperty("--py", p.top - h.top + p.height / 2 + "px");
    };
    layout();
    if ("ResizeObserver" in window) new ResizeObserver(layout).observe(hero); else window.addEventListener("resize", layout);
    sky.classList.add("ready");
    // animate only changes made after the first paint
    requestAnimationFrame(function () { requestAnimationFrame(function () { sky.classList.add("anim"); doc.classList.add("theme-anim"); }); });
  }
  function follow() { if ((turn % 360 === 180) !== isLight()) { turn += 180; setTurn(); } }
  if (sysLight.addEventListener) sysLight.addEventListener("change", follow);

  var btn = document.getElementById("theme");
  if (btn) btn.addEventListener("click", function () {
    var next = isLight() ? "dark" : "light";
    doc.dataset.theme = next;
    try { localStorage.setItem("theme", next); } catch (e) {}
    follow();
  });

  // the bar turns solid once the first screen starts to scroll away
  var nav = document.getElementById("nav");
  function onScroll() { if (nav) nav.classList.toggle("solid", window.scrollY > 24 || !document.querySelector(".hero")); }
  window.addEventListener("scroll", onScroll, { passive: true }); onScroll();

  // blogs: listed in blog/posts.js, newest first; the section stays hidden while the list is empty.
  // A post either lives here (slug -> blog/<slug>.md, shown by post.html) or elsewhere (url).
  var posts = (window.POSTS || []).filter(function (n) {
    return n && n.title && (/^[a-z0-9-]+$/.test(n.slug || "") || /^https?:\/\//.test(n.url || ""));
  }).sort(function (a, b) { return (a.date || "") < (b.date || "") ? 1 : -1; });
  window.fmtDate = function (iso) {
    var m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(iso || ""); if (!m) return iso || "";
    return ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"][+m[2] - 1] + " " + (+m[3]) + ", " + m[1];
  };
  var list = document.getElementById("posts-list");
  if (list && posts.length) {
    posts.forEach(function (n) {
      var li = document.createElement("li"), t = document.createElement("time"), a = document.createElement("a");
      t.dateTime = n.date || ""; t.textContent = window.fmtDate(n.date);
      a.textContent = n.title;
      if (n.url) { a.href = n.url; a.rel = "noopener"; a.target = "_blank"; a.className = "ext"; }
      else a.href = "post.html?p=" + encodeURIComponent(n.slug);
      if (n.lang) a.lang = n.lang;
      li.appendChild(t); li.appendChild(a);
      if (n.summary) { var p = document.createElement("p"); p.textContent = n.summary; if (n.lang) p.lang = n.lang; li.appendChild(p); }
      list.appendChild(li);
    });
    document.getElementById("blogs").hidden = false;
    var nl = document.getElementById("nav-blogs"); if (nl) nl.hidden = false;
  }

  // highlight the section in view
  var links = Array.prototype.slice.call(document.querySelectorAll(".nav nav a[href^='#']"));
  if ("IntersectionObserver" in window) {
    var spy = new IntersectionObserver(function (es) {
      es.forEach(function (e) {
        if (e.isIntersecting) links.forEach(function (a) { a.classList.toggle("on", a.getAttribute("href") === "#" + e.target.id); });
      });
    }, { rootMargin: "-40% 0px -55% 0px" });
    document.querySelectorAll("section.block[id]").forEach(function (s) { spy.observe(s); });
    // sections fade in as they come into view. A section is hidden only once the observer has reported it as out of
    // view, and shown again by the same observer, so nothing can stay hidden if observing does not work.
    if (!window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
      var io = new IntersectionObserver(function (es) {
        es.forEach(function (e) {
          if (e.isIntersecting) { e.target.classList.remove("pre"); io.unobserve(e.target); }
          else e.target.classList.add("pre");
        });
      }, { threshold: 0.01 });
      document.querySelectorAll(".reveal").forEach(function (el) { io.observe(el); });
    }
  }
})();
