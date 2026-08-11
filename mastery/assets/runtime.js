/* mastery runtime — vanilla, no deps, works from file://
 *
 * Every interactive block here is a *gate*: it takes a committed answer before
 * it reveals anything. That is the whole point — a page you can read straight
 * through is a page that teaches recognition instead of recall.
 *
 * Injected by the renderer:
 *   window.MASTERY_PAGE  - string key used to namespace saved state
 *   window.MASTERY_CARDS - array of card objects (review page only)
 */
(function () {
  "use strict";

  var PAGE = window.MASTERY_PAGE || location.pathname.split("/").pop() || "page";
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };

  /* ---------------- persistence ----------------
   * file:// pages share one localStorage origin, so keys carry the page name. */

  function key(id) { return "mastery:" + PAGE + ":" + id; }

  function save(id, value) {
    try { localStorage.setItem(key(id), JSON.stringify(value)); } catch (e) { /* private mode */ }
  }

  function load(id) {
    try {
      var raw = localStorage.getItem(key(id));
      return raw ? JSON.parse(raw) : null;
    } catch (e) { return null; }
  }

  function clearPage() {
    try {
      Object.keys(localStorage)
        .filter(function (k) { return k.indexOf("mastery:" + PAGE + ":") === 0; })
        .forEach(function (k) { localStorage.removeItem(k); });
    } catch (e) { /* ignore */ }
  }

  /* ---------------- progress ---------------- */

  var tracked = [];

  function register(el) { tracked.push(el); }

  function markDone(el) {
    el.classList.add("done");
    updateProgress();
  }

  function updateProgress() {
    var fill = $(".progress-fill");
    var label = $(".progress-label");
    if (!fill || !tracked.length) return;
    var done = tracked.filter(function (e) { return e.classList.contains("done"); }).length;
    var pct = Math.round((done / tracked.length) * 100);
    fill.style.width = pct + "%";
    if (label) label.textContent = done + " / " + tracked.length;
    if (done === tracked.length && !updateProgress.celebrated) {
      updateProgress.celebrated = true;
      toast("All " + tracked.length + " checks answered");
    }
  }

  function toast(msg) {
    var el = $(".done-toast");
    if (!el) return;
    el.textContent = msg;
    el.classList.add("show");
    setTimeout(function () { el.classList.remove("show"); }, 3600);
  }

  /* ---------------- predict: commit before reveal ----------------
   * The signature component. Nothing unlocks until an attempt exists, because
   * a correction that lands on an unprimed mind has nowhere to go. */

  function initPredict(blk) {
    var id = blk.dataset.predict;
    var area = $("textarea.answer", blk);
    var btn = $("[data-commit]", blk);
    var panel = $(".locked", blk);
    var mirror = $("[data-yours]", blk);
    var confBtns = $$(".conf", blk);
    var markBtns = $$(".mark", blk);
    if (!area || !btn || !panel) return;

    register(blk);
    var state = load(id) || { text: "", confidence: "", mark: "", open: false };

    function reveal(animate) {
      panel.classList.add("open");
      if (!animate) panel.style.animation = "none";
      area.disabled = true;
      btn.disabled = true;
      btn.textContent = "Committed";
      confBtns.forEach(function (b) { b.disabled = true; });
      if (mirror) mirror.textContent = state.text;
      state.open = true;
      save(id, state);
      if (state.mark) markDone(blk);
    }

    area.value = state.text;
    area.addEventListener("input", function () {
      state.text = area.value;
      btn.disabled = !area.value.trim();
      save(id, state);
    });
    btn.disabled = !state.text.trim();

    confBtns.forEach(function (b) {
      if (b.dataset.conf === state.confidence) b.setAttribute("aria-pressed", "true");
      b.addEventListener("click", function () {
        confBtns.forEach(function (o) { o.setAttribute("aria-pressed", "false"); });
        b.setAttribute("aria-pressed", "true");
        state.confidence = b.dataset.conf;
        save(id, state);
      });
    });

    markBtns.forEach(function (b) {
      if (b.dataset.mark === state.mark) b.setAttribute("aria-pressed", "true");
      b.addEventListener("click", function () {
        markBtns.forEach(function (o) { o.setAttribute("aria-pressed", "false"); });
        b.setAttribute("aria-pressed", "true");
        state.mark = b.dataset.mark;
        save(id, state);
        markDone(blk);
        // Confident + wrong is the state worth flagging: everything built on
        // top of it inherits the fault, and you can't feel it from the inside.
        if (state.mark === "miss" && state.confidence === "high") {
          var warn = $("[data-misconception]", blk);
          if (warn) warn.classList.add("open");
        }
      });
    });

    btn.addEventListener("click", function () { reveal(true); });
    if (state.open) reveal(false);
  }

  /* ---------------- quiz ----------------
   * Distractors should be real misconceptions, so every option carries a
   * "why this is tempting" explanation, not just right/wrong. */

  function initQuiz(blk) {
    var id = blk.dataset.quiz;
    var opts = $$(".opt", blk);
    var panel = $(".locked", blk);
    if (!opts.length) return;

    register(blk);
    var chosen = load(id);

    function settle(pick, animate) {
      opts.forEach(function (o) {
        o.disabled = true;
        var right = o.dataset.correct === "true";
        if (right) o.classList.add("correct");
        else if (o.dataset.opt === pick) o.classList.add("wrong");
        else o.classList.add("dim");
      });
      var why = $('[data-why="' + pick + '"]', blk);
      if (why) why.classList.add("open");
      var picked = opts.filter(function (o) { return o.dataset.opt === pick; })[0];
      if (picked && picked.dataset.correct !== "true") {
        var right = $("[data-why-correct]", blk);
        if (right) right.classList.add("open");
      }
      if (panel) panel.classList.add("open");
      if (!animate && why) why.style.animation = "none";
      markDone(blk);
    }

    opts.forEach(function (o) {
      o.addEventListener("click", function () {
        save(id, o.dataset.opt);
        settle(o.dataset.opt, true);
      });
    });
    if (chosen) settle(chosen, false);
  }

  /* ---------------- trace stepper ----------------
   * Walking execution one step at a time, with state visible, is how a mental
   * model gets built. Reading the finished output builds nothing. */

  function initTrace(blk) {
    var id = blk.dataset.trace;
    var steps = $$(".trace-step", blk);
    var prev = $("[data-prev]", blk);
    var next = $("[data-next]", blk);
    var count = $(".trace-count", blk);
    if (!steps.length) return;

    // Persist the furthest step reached, so a reload doesn't silently walk
    // the progress bar backwards on work already done.
    var furthest = load(id) || 0;
    var i = 0;
    function show(n) {
      i = Math.max(0, Math.min(steps.length - 1, n));
      steps.forEach(function (s, k) { s.classList.toggle("on", k === i); });
      if (prev) prev.disabled = i === 0;
      if (next) next.disabled = i === steps.length - 1;
      if (count) count.textContent = "step " + (i + 1) + " of " + steps.length;
      if (i > furthest) { furthest = i; save(id, furthest); }
      if (furthest === steps.length - 1) { blk.classList.add("done"); updateProgress(); }
    }
    register(blk);
    if (prev) prev.addEventListener("click", function () { show(i - 1); });
    if (next) next.addEventListener("click", function () { show(i + 1); });
    blk.addEventListener("keydown", function (e) {
      if (e.key === "ArrowLeft") { show(i - 1); e.preventDefault(); }
      if (e.key === "ArrowRight") { show(i + 1); e.preventDefault(); }
    });
    show(0);
  }

  /* ---------------- magnitude drill ----------------
   * Experts estimate before they measure. Scoring by order of magnitude
   * rather than exact value is deliberate: the ratio is the skill. */

  function initMag(blk) {
    var id = blk.dataset.mag;
    var input = $("input", blk);
    var btn = $("[data-check]", blk);
    var out = $(".mag-res", blk);
    var panel = $(".locked", blk);
    var truth = parseFloat(blk.dataset.answer);
    if (!input || !btn || isNaN(truth)) return;

    register(blk);

    function settle(val, animate) {
      var guess = parseFloat(val);
      input.disabled = true;
      btn.disabled = true;
      if (panel) panel.classList.add("open");
      if (!animate && panel) panel.style.animation = "none";
      if (!isNaN(guess) && guess > 0) {
        var orders = Math.abs(Math.log10(guess / truth));
        var within = orders < 0.5;
        if (out) {
          out.className = "mag-res " + (within ? "close" : "off");
          out.textContent = within
            ? "Within the right order of magnitude — actual " + truth
            : "Off by ~" + orders.toFixed(1) + " orders of magnitude — actual " + truth;
        }
      } else if (out) {
        out.className = "mag-res off";
        out.textContent = "Actual: " + truth;
      }
      markDone(blk);
    }

    var saved = load(id);
    input.addEventListener("input", function () { btn.disabled = !input.value.trim(); });
    btn.disabled = true;
    btn.addEventListener("click", function () {
      save(id, input.value);
      settle(input.value, true);
    });
    if (saved !== null) { input.value = saved; settle(saved, false); }
  }

  /* ---------------- checkpoint ----------------
   * The mastery gate. All three or it isn't passed — "makes sense" is not
   * evidence, and a partial pass is exactly how a shaky node gets promoted. */

  function initCheckpoint(blk) {
    var id = blk.dataset.checkpoint;
    var boxes = $$('input[type="checkbox"]', blk);
    var verdict = $(".gate-verdict", blk);
    if (!boxes.length) return;

    register(blk);
    var state = load(id) || [];

    function refresh() {
      var done = boxes.filter(function (b) { return b.checked; }).length;
      var all = done === boxes.length;
      if (verdict) {
        verdict.classList.toggle("pass", all);
        verdict.textContent = all
          ? "Gate passed. Tell your tutor — this node moves to solid."
          : done + " of " + boxes.length + " cleared. The node stays shaky until all three do.";
      }
      blk.classList.toggle("done", all);
      updateProgress();
      save(id, boxes.map(function (b) { return b.checked; }));
    }

    boxes.forEach(function (b, k) {
      if (state[k]) b.checked = true;
      b.addEventListener("change", refresh);
    });
    refresh();
  }

  /* ---------------- flashcard reviewer ----------------
   * Grades leave as a paste-back string so the scheduler on disk stays the
   * single source of truth for intervals. */

  function initCards() {
    var stage = $("[data-cards]");
    if (!stage || !window.MASTERY_CARDS) return;

    var cards = window.MASTERY_CARDS;
    var front = $(".card-front", stage);
    var back = $(".card-back", stage);
    var meta = $(".card-meta", stage);
    var showBtn = $("[data-show]");
    var grades = $(".grades");
    var exportBox = $(".export");
    var doneWrap = $("[data-cards-done]");
    var i = 0;
    var results = [];

    function render() {
      if (i >= cards.length) return finish();
      var c = cards[i];
      meta.textContent = (c.concept || "—") + "  ·  " + (c.type || "other") + "  ·  card " + (i + 1) + " of " + cards.length;
      front.textContent = c.front;
      back.textContent = c.back;
      back.style.display = "none";
      grades.style.display = "none";
      showBtn.style.display = "";
      showBtn.disabled = false;
    }

    function finish() {
      stage.style.display = "none";
      grades.style.display = "none";
      showBtn.style.display = "none";
      if (!doneWrap) return;
      doneWrap.classList.add("open");
      var line = results.map(function (r) { return r.id + "=" + r.score; }).join(" ");
      if (exportBox) exportBox.value = line;
      var lapses = results.filter(function (r) { return r.score < 3; }).length;
      var summary = $("[data-cards-summary]");
      if (summary) {
        summary.textContent = results.length + " reviewed, " + lapses + " lapsed" +
          (lapses ? " — those concepts are not solid; ask to re-teach them." : ".");
      }
    }

    showBtn.addEventListener("click", function () {
      back.style.display = "";
      grades.style.display = "grid";
      showBtn.style.display = "none";
    });

    $$(".grade").forEach(function (g) {
      g.addEventListener("click", function () {
        results.push({ id: cards[i].id, score: parseInt(g.dataset.score, 10) });
        i++;
        render();
      });
    });

    document.addEventListener("keydown", function (e) {
      if (i >= cards.length) return;
      if (e.key === " " && showBtn.style.display !== "none") { showBtn.click(); e.preventDefault(); }
      else if (/^[0-5]$/.test(e.key) && grades.style.display === "grid") {
        var g = $('.grade[data-score="' + e.key + '"]');
        if (g) g.click();
      }
    });

    var copy = $("[data-copy]");
    if (copy) {
      copy.addEventListener("click", function () {
        exportBox.select();
        try { document.execCommand("copy"); } catch (e) { /* fall back to manual */ }
        copy.textContent = "Copied";
        setTimeout(function () { copy.textContent = "Copy for your tutor"; }, 1800);
      });
    }

    render();
  }

  /* ---------------- theme + toc ---------------- */

  function initTheme() {
    var btn = $("[data-theme-toggle]");
    var saved = null;
    try { saved = localStorage.getItem("mastery:theme"); } catch (e) { /* ignore */ }
    if (saved) document.documentElement.setAttribute("data-theme", saved);
    if (!btn) return;
    btn.addEventListener("click", function () {
      var cur = document.documentElement.getAttribute("data-theme");
      if (!cur) cur = matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light";
      var next = cur === "dark" ? "light" : "dark";
      document.documentElement.setAttribute("data-theme", next);
      try { localStorage.setItem("mastery:theme", next); } catch (e) { /* ignore */ }
    });
  }

  function initToc() {
    var links = $$(".toc a");
    if (!links.length || !("IntersectionObserver" in window)) return;
    var map = {};
    links.forEach(function (a) {
      var t = document.getElementById(a.getAttribute("href").slice(1));
      if (t) map[t.id] = a;
    });
    var obs = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting) {
          links.forEach(function (a) { a.classList.remove("on"); });
          if (map[en.target.id]) map[en.target.id].classList.add("on");
        }
      });
    }, { rootMargin: "-70px 0px -72% 0px" });
    Object.keys(map).forEach(function (id) { obs.observe(document.getElementById(id)); });
  }

  function initReset() {
    var btn = $("[data-reset]");
    if (!btn) return;
    btn.addEventListener("click", function () {
      if (confirm("Clear your answers on this page and start over?")) {
        clearPage();
        location.reload();
      }
    });
  }

  /* ---------------- boot ---------------- */

  function boot() {
    $$("[data-predict]").forEach(initPredict);
    $$("[data-quiz]").forEach(initQuiz);
    $$("[data-trace]").forEach(initTrace);
    $$("[data-mag]").forEach(initMag);
    $$("[data-checkpoint]").forEach(initCheckpoint);
    initCards();
    initTheme();
    initToc();
    initReset();
    updateProgress();
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", boot);
  else boot();
})();
