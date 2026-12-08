// Classroom gate: students only see the subjects they are approved for. This is a front-end gate on public
// files, so it keeps the site tidy for students but is not a hard lock.
(function () {
  const S = window.Site;
  const el = document.currentScript;
  const courses = (el.dataset.courses || "").split(",").filter(Boolean);
  const html = document.documentElement;
  const reveal = () => html.classList.remove("gated");

  function deny(title, text, linkText) {
    const nav = "font:600 14px/1.2 -apple-system,Segoe UI,sans-serif;padding:9px 16px;border:1px solid #ddd8cc;border-radius:8px;background:#fff;color:#16202a";
    document.body.innerHTML = `<div style="max-width:460px;margin:12vh auto;padding:24px;font:16px/1.5 -apple-system,Segoe UI,sans-serif;color:#16202a;background:#fff;border:1px solid #ddd8cc;border-radius:12px">
      <h2 style="margin:0 0 8px;font-family:Georgia,serif">${title}</h2><p>${text}</p>
      <p><a href="${S.profileUrl}" style="color:#2b5d7c;font-weight:700">${linkText}</a></p>
      <p style="display:flex;gap:10px;margin:18px 0 0;padding-top:16px;border-top:1px solid #ddd8cc">${history.length > 1 ? `<button type="button" onclick="history.back()" style="${nav};cursor:pointer">&larr; Back</button>` : ""}<a href="${S.profileUrl.replace(/profile\/.*$/, "")}" style="${nav};text-decoration:none">Home</a></p></div>`;
    document.body.style.cssText = "background:#f6f4ef;visibility:visible";
    reveal();
  }

  const all = (sel) => [document, document.querySelector("site-chrome")?.shadowRoot].flatMap((r) => (r ? [...r.querySelectorAll(sel)] : []));

  function filterNav(me) {
    const admin = !!(me && me.is_admin);
    all("[data-admin]").forEach((a) => { a.hidden = !admin; });
    // Signed-out visitors can browse every subject; only registered students get a trimmed menu.
    // Sets both ways, because site.js may have hidden a subject the student has since been given.
    const hidden = [];
    all("[data-course]").forEach((a) => {
      a.hidden = !!me && !admin && !me.subjects.includes(a.dataset.course);
      if (a.hidden && a.closest("nav.main")) hidden.push(a.dataset.course);
    });
    if (me && S.rememberNav) S.rememberNav({ courses: hidden });
  }

  async function run() {
    if (!S || !S.configured) return reveal();
    const timer = courses.length && setTimeout(() => deny("Could not check your access", "Check your connection, then sign in on your profile page.", "Go to Profile"), 8000);
    const me = await S.whoami();
    clearTimeout(timer);
    filterNav(me);
    if (!courses.length) return reveal();
    if (courses.includes("admin")) return me && me.is_admin ? reveal() : deny("Page not available", "This page is not open to your account.", "Go to Profile");
    if (!me) {
      try { sessionStorage.setItem("site.next", location.href); } catch (e) {}
      return deny("Sign in to open this lesson", "Lessons are for registered students. Sign in with your school email.", "Sign in");
    }
    if (me.is_admin || courses.some((c) => me.subjects.includes(c))) return reveal();
    deny("You are not registered for this subject", "Ask for it from your profile page. Your teacher will approve it.", "Go to Profile");
  }
  run().catch(() => courses.length && deny("Could not check your access", "Please try again.", "Go to Profile"));
})();
