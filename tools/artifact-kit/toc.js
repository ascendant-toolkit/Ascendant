/* Runs on every published page (build.py injects it). "On this page" menu for tabbed lessons: jump buttons built from the
   open tab's h2 headings (a dropdown on phones), shown only when the tab has 4 or more. Pages without tabs are left alone. */
(() => {
  const start = () => {
    const list = document.querySelector(".tablist"), panels = [...document.querySelectorAll("[role=tabpanel]")];
    if (!list || !panels.length) return;
    const css = document.createElement("style");
    css.textContent = `.toc{position:sticky;z-index:4;display:flex;gap:10px;align-items:center;margin:-10px 0 18px;padding:6px 0 2px;background:var(--bg);border-bottom:1px solid var(--line)}
.toc[hidden]{display:none}
.toc>span{flex:none;font:700 .68rem var(--sans);letter-spacing:.1em;text-transform:uppercase;color:var(--muted)}
.toc>div{display:flex;gap:6px;overflow-x:auto;scrollbar-width:thin;padding:2px 2px 7px;position:relative}
.toc button{flex:none;font:600 .82rem var(--sans);padding:5px 11px;border-radius:99px;border:1px solid var(--line);background:var(--surface);color:var(--muted);cursor:pointer;white-space:nowrap}
.toc button:hover{color:var(--ink)}
.toc button[aria-current]{background:var(--accent-soft);border-color:var(--accent);color:var(--accent)}
.toc select{display:none;flex:1;min-width:0;font:600 .9rem var(--sans);padding:8px;border-radius:9px;border:1px solid var(--line);background:var(--surface);color:var(--ink)}
@media (max-width:640px){.toc>div{display:none}.toc select{display:block}}
@media print{.toc{display:none}}`;
    document.head.appendChild(css);
    const nav = document.createElement("nav");
    nav.className = "toc"; nav.hidden = true; nav.setAttribute("aria-label", "On this page");
    nav.innerHTML = "<span>On this page</span><div></div><select aria-label=\"On this page\"></select>";
    list.after(nav);
    const row = nav.querySelector("div"), sel = nav.querySelector("select");
    let heads = [], cur = -1;
    // height of whatever is stuck to the top of the window
    const stuck = () => (getComputedStyle(list).position === "sticky" ? list.offsetHeight : 0);
    const spy = () => {
      if (nav.hidden) return;
      const line = stuck() + nav.offsetHeight + 40;
      let i = 0;
      heads.forEach((h, k) => { if (h.getBoundingClientRect().top <= line) i = k; });
      if (innerHeight + scrollY >= document.documentElement.scrollHeight - 4) i = heads.length - 1;
      if (i === cur) return;
      cur = i;
      [...row.children].forEach((b, k) => (k === i ? b.setAttribute("aria-current", "true") : b.removeAttribute("aria-current")));
      sel.selectedIndex = i;
      const b = row.children[i];
      if (b) row.scrollLeft = b.offsetLeft - (row.clientWidth - b.offsetWidth) / 2;
    };
    const go = (i) => {
      scrollTo({ top: heads[i].getBoundingClientRect().top + scrollY - stuck() - nav.offsetHeight - 12, behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth" });
    };
    const build = () => {
      const p = panels.find((x) => !x.hidden);
      const next = p ? [...p.querySelectorAll("h2")].filter((h) => !h.closest("details,.stp,.qz,[hidden]:not([role=tabpanel])") && h.textContent.trim()) : [];
      if (next.length === heads.length && next.every((h, k) => h === heads[k])) return;
      heads = next; cur = -1;
      nav.hidden = heads.length < 4;
      nav.style.top = stuck() + "px";
      row.textContent = ""; sel.textContent = "";
      heads.forEach((h, i) => {
        const full = h.textContent.trim(), b = document.createElement("button");
        b.type = "button"; b.textContent = full.length > 42 ? full.slice(0, 40).trimEnd() + "…" : full; b.title = full;
        b.onclick = () => go(i);
        row.appendChild(b); sel.add(new Option(full, i));
      });
      spy();
    };
    sel.onchange = () => go(sel.selectedIndex);
    let queued = false;
    const queue = () => { if (!queued) { queued = true; setTimeout(() => { queued = false; build(); spy(); }, 60); } };
    new MutationObserver(queue).observe(list.parentNode, { subtree: true, childList: true, attributes: true, attributeFilter: ["hidden"] });
    addEventListener("scroll", spy, { passive: true });
    addEventListener("resize", () => { nav.style.top = stuck() + "px"; queue(); });
    queue();
  };
  document.readyState === "loading" ? document.addEventListener("DOMContentLoaded", start) : start();
})();
