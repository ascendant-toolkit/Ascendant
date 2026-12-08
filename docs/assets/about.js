// About page tabs. Without JavaScript every panel simply shows, one after another.
(function () {
  const list = document.querySelector(".ab-tabs");
  if (!list) return;
  const tabs = [...list.querySelectorAll("a")];
  const panels = tabs.map((t) => document.getElementById(t.hash.slice(1)));
  list.setAttribute("role", "tablist");
  tabs.forEach((t) => t.setAttribute("role", "tab"));
  panels.forEach((p) => p.setAttribute("role", "tabpanel"));

  function show(i) {
    tabs.forEach((t, n) => {
      t.setAttribute("aria-selected", n === i);
      t.tabIndex = n === i ? 0 : -1;
      panels[n].hidden = n !== i;
    });
  }
  const fromHash = () => Math.max(0, tabs.findIndex((t) => t.hash === location.hash));

  list.addEventListener("click", (e) => {
    const a = e.target.closest("a");
    if (!a) return;
    e.preventDefault(); // no jump down to the panel
    history.replaceState(null, "", a.hash);
    show(tabs.indexOf(a));
  });
  list.addEventListener("keydown", (e) => {
    const step = { ArrowRight: 1, ArrowLeft: -1 }[e.key];
    if (!step) return;
    e.preventDefault();
    const i = (tabs.indexOf(document.activeElement) + step + tabs.length) % tabs.length;
    tabs[i].focus();
    tabs[i].click();
  });
  window.addEventListener("hashchange", () => show(fromHash()));
  show(fromHash());
})();
