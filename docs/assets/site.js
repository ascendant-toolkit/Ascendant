// Wrapped so these names cannot clash with a lesson's own scripts. On lessons the header lives in a shadow root.
(function () {
const ui = document.querySelector("site-chrome")?.shadowRoot || document;
const btn = ui.querySelector(".menu");
const nav = ui.querySelector("nav.main");
btn?.addEventListener("click", () => {
  const open = nav.classList.toggle("open");
  btn.setAttribute("aria-expanded", open);
});

// Subject dropdowns close on an outside click or Escape. composedPath sees through the lessons' shadow root.
const drops = () => ui.querySelectorAll("nav.main details.drop[open]");
document.addEventListener("click", (e) => {
  drops().forEach((d) => { if (!e.composedPath().includes(d)) d.open = false; });
});
document.addEventListener("keydown", (e) => {
  if (e.key !== "Escape") return;
  drops().forEach((d) => { d.open = false; d.querySelector("summary").focus(); });
});

// Light/dark toggle. The choice is stored per browser; with nothing stored the system setting applies.
const themeBtn = ui.querySelector(".theme");
const root = document.documentElement;
const currentTheme = () => root.dataset.theme || (matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light");
function paintTheme() {
  if (!themeBtn) return;
  const dark = currentTheme() === "dark";
  themeBtn.textContent = dark ? "☀" : "☾";
  themeBtn.setAttribute("aria-label", dark ? "Switch to light mode" : "Switch to dark mode");
  themeBtn.title = themeBtn.getAttribute("aria-label");
}
themeBtn?.addEventListener("click", () => {
  const next = currentTheme() === "dark" ? "light" : "dark";
  root.dataset.theme = next;
  try { localStorage.setItem("site.theme", next); } catch (e) {}
  paintTheme();
});
paintTheme();

// Sign-in state for the navbar on every page, without loading Supabase: read the session Supabase saves in localStorage.
// Signed in: the account button shows the first name. Signed out: Dashboard goes to the sign-in page.
// app.js corrects the name from the database on pages that load it.
(function () {
  const join = ui.querySelector("nav.main a.join");
  if (!join) return;
  let s = null;
  try { const k = Object.keys(localStorage).find((x) => /^sb-.+-auth-token$/.test(x)); s = k && JSON.parse(localStorage.getItem(k)); } catch (e) {}
  const signedIn = !!(s && s.user && (s.refresh_token || (s.expires_at && s.expires_at * 1000 > Date.now())));
  if (signedIn) {
    let name = "";
    try { name = localStorage.getItem("site.name") || ""; } catch (e) {}
    join.textContent = name.trim().split(/\s+/)[0] || (s.user.email || "").split("@")[0] || "Account";
    join.title = "Your profile" + (s.user.email ? " · " + s.user.email : "");
    // Hide straight away what was hidden last time (app.js and gate.js re-check and remember it).
    let saved = {};
    try { saved = JSON.parse(localStorage.getItem("site.nav")) || {}; } catch (e) {}
    if (saved.uid === s.user.id) {
      (saved.courses || []).forEach((c) => ui.querySelectorAll(`nav.main a[data-course="${c}"]`).forEach((a) => { a.hidden = true; }));
      const plans = ui.querySelector('nav.main a[href$="pricing/"]');
      if (saved.noPlans && plans && !plans.classList.contains("on")) plans.hidden = true;
    }
  } else {
    try { localStorage.removeItem("site.name"); localStorage.removeItem("site.nav"); } catch (e) {}
    const dash = ui.querySelector('nav.main a[href$="dashboard/"]');
    if (dash) dash.href = join.href;
  }
})();

// "/" opens search from any page that has the header button.
document.addEventListener("keydown", (e) => {
  const find = ui.querySelector("header.site a.find");
  if (e.key !== "/" || !find || e.ctrlKey || e.metaKey || e.altKey || /^(INPUT|TEXTAREA|SELECT)$/.test(document.activeElement.tagName) || document.activeElement.isContentEditable) return;
  e.preventDefault();
  const box = document.querySelector(".s-input");
  if (box) box.focus(); else location.href = find.href;
});
})();
