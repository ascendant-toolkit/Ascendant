// Chapter page: Review / Resources / Printables tabs. Cards start where site_data.py puts them; admin overrides
// from the artifact_roles table (and the admin toggle) move them between tabs.
(function () {
  const tabs = [...document.querySelectorAll(".chtabs button")];
  const panels = [...document.querySelectorAll("[data-p]")];
  const cards = [...document.querySelectorAll(".card.art")];
  if (!tabs.length) return;  // the access gate replaced the page
  const el = (t) => document.querySelector(`[data-p="${t}"]`);

  function show(t) {
    tabs.forEach((b) => b.classList.toggle("on", b.dataset.t === t));
    panels.forEach((p) => (p.hidden = p.dataset.p !== t));
    try { history.replaceState(null, "", "#" + t); } catch (e) {}
  }
  tabs.forEach((b) => (b.onclick = () => show(b.dataset.t)));
  const want = ["rev", "res", "print"].find((t) => location.hash === "#" + t);
  if (want) show(want);

  function place(c, role) {
    const other = "print" in c.dataset ? "print" : "res";
    const t = role === "review" ? "rev" : role === "hidden" ? "del" : other, grid = el(t).querySelector(".grid");
    c.dataset.role = role;
    const after = [...grid.children].find((x) => +x.dataset.ord > +c.dataset.ord);
    grid.insertBefore(c, after || null);
    const btn = c.querySelector("[data-done-slug]");
    if (btn) btn.hidden = role !== "review" || !btn.dataset.bound;
    if (btn && role === "review" && window.Site) Site.bindButtons();
  }

  function refresh() {
    tabs.forEach((b) => {
      const t = b.dataset.t;
      const n = el(t).querySelectorAll(".card.art").length;
      b.querySelector("span").textContent = n;
      const m = el(t).querySelector(".emptymsg");
      if (m) m.hidden = n > 0;
      if (t === "print") b.hidden = !n;
      if (t === "del") b.hidden = !(n > 0 && window.Site && Site.me && Site.me.is_admin);
    });
    // If the open tab emptied out, switch to the other one.
    const open = panels.find((p) => !p.hidden);
    if (open && !open.querySelector(".card.art")) {
      const other = panels.find((p) => p !== open && p.querySelector(".card.art"));
      if (other) show(other.dataset.p);
    }
  }

  document.addEventListener("site:rolechange", (e) => {
    const c = cards.find((x) => x.dataset.slug === e.detail.slug);
    if (c) { place(c, e.detail.role); refresh(); }
  });

  // Apply saved overrides on load. The last known ones go on at once, before the page is drawn, so cards do not
  // jump between tabs on every visit; the fresh ones follow when the database answers.
  function applyRoles(roles) {
    cards.forEach((c) => {
      const r = roles[c.dataset.slug];
      if (r && r !== c.dataset.role) place(c, r);
    });
    refresh();
  }
  (async function () {
    if (!window.Site || !Site.configured) return;
    try { const saved = JSON.parse(localStorage.getItem("site.roles") || "null"); if (saved) applyRoles(saved); } catch (e) {}
    const cat = await Site.catalog();
    await Site.whoami();
    try { localStorage.setItem("site.roles", JSON.stringify(cat.roles)); } catch (e) {}
    applyRoles(cat.roles);
  })();
})();

// Topic test block. Students see their best score; teachers get the mark scheme and, on a licence, how their students did.
(async function () {
  const block = document.querySelector(".ttest");
  if (!block || !window.Site || !Site.configured) return;
  try {
    const me = await Site.whoami();
    if (!me) return;
    const box = block.querySelector(".ttscore"), id = block.dataset.test;
    if (me.is_admin || me.is_teacher || me.is_school_teacher) {
      const btn = block.querySelector("a.btn");
      btn.textContent = "View test and mark scheme";
      block.querySelector("p.hint").textContent = "The full paper with the answer key, mark points and model answers. You can print it as a mark scheme or as a student copy.";
      if (me.is_school_teacher) {
        const { data } = await Site.sb.rpc("school_test_attempts");
        const mine = (data || []).filter((r) => r.test === id);
        if (mine.length) {
          const who = new Set(mine.map((r) => r.email)).size, avg = Math.round(mine.reduce((t, r) => t + r.pct, 0) / mine.length);
          box.textContent = `${who} student${who === 1 ? "" : "s"} taken it · ${mine.length} attempt${mine.length === 1 ? "" : "s"} · average ${avg}%`;
        } else box.textContent = "No attempts from your students yet.";
      }
      return;
    }
    const { data } = await Site.sb.rpc("my_test_attempts");
    const mine = (data || []).filter((r) => r.test === id);
    if (mine.length) box.textContent = `Best ${Math.max(...mine.map((r) => r.pct))}% · ${mine.length} attempt${mine.length === 1 ? "" : "s"}`;
  } catch (e) {}
})();
