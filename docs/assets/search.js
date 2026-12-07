// Site search over assets/search.json. Runs in the browser: titles, descriptions, headings and key words only.
(function () {
  const root = document.getElementById("search-root");
  if (!root) return;
  const input = root.querySelector("input"), chips = [...root.querySelectorAll("[data-c]")];
  const status = root.querySelector(".s-status"), list = root.querySelector(".s-results"), more = root.querySelector(".s-more");
  const params = new URLSearchParams(location.search);
  let items = [], courses = {}, hidden = new Set(), mine = null, course = params.get("c") || "", limit = 30;

  const norm = (s) => (s || "").toLowerCase().normalize("NFKD").replace(/[̀-ͯ’']/g, "").replace(/[^a-z0-9.]+/g, " ").replace(/\.(?!\d)/g, " ");
  const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
  const STOP = new Set("a an and the of to in on is are for how what why does do".split(" "));
  const WEIGHT = [["_t", 12], ["_k", 5], ["_w", 5], ["_d", 3], ["_h", 2]];

  // 0 = no match, 1 = start of a word, 1.5 = whole word. A trailing "s" is forgiven so "tariffs" finds "tariff".
  function hit(hay, w) {
    const alt = w.length > 3 && w.endsWith("s") ? w.slice(0, -1) : w;
    if (hay.includes(" " + w + " ")) return 1.5;
    return hay.includes(" " + alt) ? 1 : 0;
  }

  function score(it, words, phrase) {
    let total = 0;
    for (const w of words) {
      let best = 0;
      for (const [f, n] of WEIGHT) best = Math.max(best, n * hit(it[f], w));
      if (!best) return 0;
      total += best;
    }
    if (it._t.includes(" " + phrase)) total += 20;
    else if (words.length > 1 && (it._k + it._w + it._d + it._h).includes(" " + phrase)) total += 8;
    return total + (it.y === "chapter" ? 3 : it.y === "review" ? 2 : 0);
  }

  // Spelling help: a word found nowhere is swapped for the commonest word one letter away.
  let vocab = null;
  function near(a, b) {
    if (a === b || Math.abs(a.length - b.length) > 1) return false;
    let i = 0;
    while (a[i] === b[i]) i++;
    return a.slice(i + 1) === b.slice(i + 1) || a.slice(i) === b.slice(i + 1) || a.slice(i + 1) === b.slice(i)
      || (a[i] === b[i + 1] && a[i + 1] === b[i] && a.slice(i + 2) === b.slice(i + 2));
  }
  function correct(w) {
    if (!vocab) {
      vocab = new Map();
      items.forEach((it) => (it._t + it._k + it._w + it._d + it._h).split(" ").forEach((v) => v && vocab.set(v, (vocab.get(v) || 0) + 1)));
    }
    if (w.length < 4 || /\d/.test(w) || [...vocab.keys()].some((v) => v.startsWith(w))) return w;
    let best = w, n = 0;
    vocab.forEach((count, v) => { if (count > n && near(w, v)) { best = v; n = count; } });
    return best;
  }

  function matches(words, phrase) {
    const found = [];
    for (const it of items) {
      if (hidden.has(it.s) || (course ? !it.c.includes(course) : mine && !it.c.some((c) => mine.includes(c)))) continue;
      const n = score(it, words, phrase);
      if (n) found.push([n, it]);
    }
    return found.sort((a, b) => b[0] - a[0] || a[1].i - b[1].i);
  }

  function row(it) {
    const label = { chapter: "Chapter", review: "Chapter review", resource: it.kind || "Resource" }[it.y];
    const names = it.c.map((c) => courses[c]).join(" · ");
    return `<li><a class="card slim" href="../${esc(it.u)}" data-accent="${esc(it.a)}">
      <span class="s-tags"><span class="tag">${esc(label)}</span>${it.f ? '<span class="tag">Free</span>' : ""}</span>
      <span class="t">${esc(it.t)}</span><span class="sub">${esc(names)}${it.k ? " · " + esc(it.k) : ""}</span>
      ${it.d ? `<span class="sub">${esc(it.d)}</span>` : ""}</a></li>`;
  }

  function render() {
    const phrase = norm(input.value).trim().replace(/\s+/g, " ");
    let words = phrase.split(" ").filter(Boolean);
    if (words.some((w) => !STOP.has(w))) words = words.filter((w) => !STOP.has(w));
    chips.forEach((b) => { b.classList.toggle("on", b.dataset.c === course); b.setAttribute("aria-pressed", b.dataset.c === course); });
    more.hidden = true;
    if (!words.length) { list.innerHTML = ""; status.textContent = "Type a topic, key word or syllabus number, for example elasticity, binary or 7.7."; return; }
    let found = matches(words, phrase), meant = "";
    if (!found.length && items.length) {
      const fixed = words.map(correct);
      if (fixed.join(" ") !== words.join(" ")) { found = matches(fixed, fixed.join(" ")); if (found.length) meant = ` for “${fixed.join(" ")}”`; }
    }
    status.textContent = found.length ? `${found.length} result${found.length === 1 ? "" : "s"}${meant}` : "Nothing found. Try fewer or different words, or another subject.";
    list.innerHTML = found.slice(0, limit).map((x) => row(x[1])).join("");
    more.hidden = found.length <= limit;
  }

  function changed() {
    limit = 30;
    const p = new URLSearchParams();
    if (input.value.trim()) p.set("q", input.value.trim());
    if (course) p.set("c", course);
    history.replaceState(null, "", p.toString() ? "?" + p : location.pathname);
    render();
  }

  input.value = params.get("q") || "";
  input.addEventListener("input", changed);
  root.querySelector("form").addEventListener("submit", (e) => { e.preventDefault(); input.blur(); });
  chips.forEach((b) => (b.onclick = () => { course = b.dataset.c; changed(); }));
  more.onclick = () => { limit += 30; render(); };
  input.focus();
  status.textContent = "Loading…";

  fetch("../assets/search.json", { cache: "no-cache" }).then((r) => r.json()).then(async (data) => {
    courses = data.courses;
    vocab = null;
    items = data.items.map((it, i) => ({ ...it, i, _t: ` ${norm(it.t)} `, _k: ` ${norm(it.k + " " + it.c.map((c) => courses[c]).join(" "))} `,
      _w: ` ${norm(it.w)} `, _d: ` ${norm(it.d)} `, _h: ` ${norm(it.h)} ` }));
    render();
    // Drop admin-deleted lessons and, for enrolled students, other subjects. Search works without either.
    if (!window.Site || !Site.configured) return;
    try {
      const cat = await Site.catalog(), me = await Site.whoami();
      hidden = new Set(Object.keys(cat.roles).filter((s) => cat.roles[s] === "hidden"));
      items.forEach((it) => { if (it.s && cat.roles[it.s]) it.y = cat.roles[it.s] === "review" ? "review" : "resource"; });
      if (me && !me.is_admin && me.subjects && me.subjects.length) {
        mine = me.subjects;
        chips.forEach((b) => { if (b.dataset.c) b.hidden = !mine.includes(b.dataset.c); });
        if (course && !mine.includes(course)) course = "";
      }
      render();
    } catch (e) {}
  }).catch(() => { status.textContent = "Search could not load. Check your connection and reload."; });
})();
