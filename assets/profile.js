// Profile page: sign in, student dashboard, admin console.
(function () {
  const S = window.Site;
  const root = document.getElementById("profile-root");
  const EMAIL_RE = /^[^@\s]+@[^@\s]+\.[^@\s]+$/;
  const COURSE_KEYS = ["ig-econ", "ig-cs", "a-econ", "a-cs"];
  let catalog, adminMe = "", adminTab = (() => { try { const t = sessionStorage.getItem("site.admintab"); sessionStorage.removeItem("site.admintab"); return t; } catch (e) { return null; } })(), openClass = null;

  // Three classes, five class-subject groups. Student membership is stored per group (the ids below);
  // joining a group gives the student that group's course.
  const CLASS_LIST = [
    { id: "ig1", title: "IG1", groups: [{ id: "ig1-cs", label: "CS", subject: "ig-cs" }] },
    { id: "ig2", title: "IG2", groups: [{ id: "ig2-cs", label: "CS", subject: "ig-cs" }, { id: "ig2-econ", label: "Econ", subject: "ig-econ" }] },
    { id: "al", title: "AL", groups: [{ id: "a-cs", label: "CS", subject: "a-cs" }, { id: "a-econ", label: "Econ", subject: "a-econ" }] },
  ];
  const CLASSES = CLASS_LIST.flatMap((c) => c.groups.map((g) => ({ ...g, cls: c.title, title: `${c.title} ${g.label}` })));
  const classSubjects = (ids) => [...new Set(CLASSES.filter((c) => ids.includes(c.id)).map((c) => c.subject))];
  const union = (a, b) => [...new Set([...a, ...b])];

  const TIERS = ["free", "basic", "full", "vip"], TIER_NAMES = { free: "Free", basic: "Basic", full: "Full", vip: "All-Access" };
  // The student plans on sale are Basic and Full; other levels are listed only where a record already has one.
  const tierSelect = (name, v = "full", label = "Tier") =>
    `<label>${label}<select name="${name}">${TIERS.filter((t) => t === "basic" || t === "full" || t === v).map((t) => `<option value="${t}" ${t === v ? "selected" : ""}>${TIER_NAMES[t]}</option>`).join("")}</select></label>`;
  const isLive = (sc) => !sc.expires_at || new Date(sc.expires_at) > new Date();
  // Seats: old-style licences cap total students; per-subject licences cap each subject (seat_limits overrides seats).
  const seatCap = (sc, k) => (sc.per_subject ? Number(sc.seat_limits?.[k] ?? sc.seats) : sc.seats);
  const schoolSubs = (sc, p) => (p.school_subjects == null ? sc.products : p.school_subjects.filter((k) => sc.products.includes(k)));
  const seatsUsed = (sc, studs, k) => studs.filter((p) => schoolSubs(sc, p).includes(k)).length;
  const seatsFull = (sc, studs) => (sc.per_subject ? sc.products.some((k) => seatsUsed(sc, studs, k) >= seatCap(sc, k)) : studs.length >= sc.seats);
  const shortTitle = (k) => (catalog.courses[k]?.title || k).replace("A-Level", "A").replace("IGCSE", "IG").replace("Computer Science", "CS").replace("Economics", "Econ");
  const seatText = (sc, studs) => (sc.per_subject
    ? sc.products.map((k) => `${shortTitle(k)} ${seatsUsed(sc, studs, k)}/${seatCap(sc, k)}`).join(", ") + " seats used"
    : `${studs.length} of ${sc.seats} seats used`);
  const licenceLine = (sc, studs) => `${planName(sc)} · ${seatText(sc, studs)} · ${sc.expires_at ? (isLive(sc) ? "ends " : "ended ") + fmt(sc.expires_at) : "no end date"}`;

  const { genPassword, parseStudentLines } = window.Roster;  // assets/roster.js

  const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const fmt = (d) => (d ? new Date(d).toLocaleDateString("en-GB", { day: "numeric", month: "short", year: "numeric" }) : "");
  const $ = (sel, el = root) => el.querySelector(sel);
  const msg = (el, text, ok) => { el.textContent = text; el.className = "msg " + (ok ? "ok" : "err"); el.hidden = !text; };

  if (!S.configured) {
    root.innerHTML = `<div class="placeholder"><h2>Accounts are not switched on yet</h2>
      <p>The site owner still needs to connect the account service. See <b>README.md</b>, section "Profile setup".</p></div>`;
    return;
  }
  const sb = S.sb;

  // A reset link lands back on the Profile page carrying a recovery token. Catch it before the normal boot
  // so the user sets a new password instead of being bounced to the dashboard.
  let recovering = location.hash.includes("type=recovery");
  const confirming = location.hash.includes("type=signup");   // arrived from the sign-up confirmation email
  sb.auth.onAuthStateChange((event) => { if (event === "PASSWORD_RECOVERY") { recovering = true; viewRecovery(); } });

  // ---------- signed-out view ----------
  // Class logins are created by the admin panel; anyone with a real email can reset their own password.
  function viewSignedOut() {
    root.innerHTML = `
      <div class="auth-card"><h2>Sign in</h2>
        <form id="f-in">
          <label>Email<input type="email" name="email" autocomplete="username" required></label>
          <label>Password<input type="password" name="password" autocomplete="current-password" required></label>
          <button class="btn" type="submit">Sign in</button><p class="msg" hidden></p>
          <p class="hint"><strong>Just bought a plan?</strong> First create your account using the link we emailed you.</p>
          <p class="hint">Class students: use the email and password your teacher gave you. If you cannot sign in, ask your teacher.</p>
          <p class="hint"><a href="#" id="forgot">Forgot your password?</a></p>
        </form>
        <div class="auth-alt"><p><strong>New here?</strong></p>
          <p><a class="btn ghost" href="#signup" id="tosignup">Create a free account</a></p>
          <p class="hint">Got a class code from your teacher? <a href="${S.base}join/">Join your class</a> instead.</p></div>
      </div>`;
    $("#forgot").addEventListener("click", (e) => { e.preventDefault(); viewForgot(); });
    $("#tosignup").addEventListener("click", (e) => { e.preventDefault(); history.replaceState(null, "", "#signup"); viewSignUp(); });
    $("#f-in").addEventListener("submit", async (e) => {
      e.preventDefault();
      const f = e.target, m = $(".msg", f), btn = $("button", f);
      const email = f.email.value.trim().toLowerCase(), password = f.password.value;
      btn.disabled = true;
      const { error } = await sb.auth.signInWithPassword({ email, password });
      if (error) { btn.disabled = false; return msg(m, "Wrong email or password.", false); }
      // First page after signing in is the dashboard; the admin lands on the Profile console.
      const who = await S.whoami(true);
      const next = sessionStorage.getItem("site.next");
      if (next && next.startsWith(S.base)) { sessionStorage.removeItem("site.next"); location.href = next; return; }
      if (who && !who.is_admin) { location.href = S.base + "dashboard/"; return; }
      boot();
    });
  }

  const storedRef = () => { try { return JSON.parse(localStorage.getItem("site.ref") || "null")?.code || ""; } catch (e) { return ""; } };

  // Free account. free_signup puts them on the roster, then Supabase sign-up emails a confirmation link.
  function viewSignUp() {
    root.innerHTML = `
      <div class="auth-card"><h2>Create a free account</h2>
        <form id="f-up">
          <label>Your name<input name="name" autocomplete="name" maxlength="80" required></label>
          <label>Email<input type="email" name="email" autocomplete="email" required></label>
          <label>Choose a password <span class="hint">(at least 8 characters)</span><input type="password" name="password" autocomplete="new-password" minlength="8" required></label>
          <label>Referral code <span class="hint">(if a friend gave you one)</span><input name="ref" maxlength="16" autocomplete="off" value="${esc(storedRef())}"></label>
          <label class="chk"><input type="checkbox" name="news"> Email me the monthly newsletter: what is new, a study tip and offers.</label>
          <input name="website" tabindex="-1" autocomplete="off" aria-hidden="true" style="position:absolute;left:-9999px;opacity:0">
          <button class="btn" type="submit">Create account</button><p class="msg" hidden></p>
          <p class="hint">Free: open the sample lessons and exam technique samplers, save your progress, and join your teacher's class with a code. Full courses come with a <a href="${S.base}pricing/">plan</a>.</p>
          <p class="hint">Already have an account? <a href="#" id="tosignin">Sign in</a></p>
        </form>
      </div>`;
    $("#tosignin").addEventListener("click", (e) => { e.preventDefault(); history.replaceState(null, "", location.pathname); viewSignedOut(); });
    $("#f-up").addEventListener("submit", async (e) => {
      e.preventDefault();
      const f = e.target, m = $(".msg", f), btn = $("button", f);
      if (f.website.value) return;   // filled only by bots
      const email = f.email.value.trim().toLowerCase(), password = f.password.value;
      btn.disabled = true; msg(m, "Creating your account…", true);
      let attr = null; try { attr = JSON.parse(localStorage.getItem("site.attr") || "null"); } catch (e) {}
      const args = { _name: f.name.value, _email: email, _password: password };
      let { error: e1 } = await sb.rpc("free_signup", attr ? { ...args, _attr: { s: attr.s, m: attr.m, c: attr.c, r: attr.r, l: attr.l } } : args);
      // If the v17 SQL has not been applied yet, the extra argument is unknown: sign up without it.
      if (e1 && /_attr|schema cache|could not find the function/i.test(e1.message)) ({ error: e1 } = await sb.rpc("free_signup", args));
      if (e1) { btn.disabled = false; return msg(m, e1.message, false); }
      if (f.news.checked) await sb.rpc("news_join", { _email: email });
      // The code is kept on the login itself, so confirming the email on another device does not lose it.
      const ref = f.ref.value.trim().toUpperCase();
      const { data, error: e2 } = await sb.auth.signUp({ email, password, options: { ...(ref && { data: { ref } }), emailRedirectTo: new URL(S.base + "profile/", location.href).href } });
      if (e2) {
        btn.disabled = false;
        return msg(m, /rate|limit|too many/i.test(e2.message) ? "Too many attempts. Wait a few minutes and try again." : e2.message, false);
      }
      if (data.session) { location.href = S.base + "dashboard/"; return; }
      viewCheckEmail(email);
    });
  }

  function viewCheckEmail(email) {
    root.innerHTML = `
      <div class="auth-card"><h2>Check your email</h2>
        <p>We sent a link to <b>${esc(email)}</b>. Open it to confirm your address and you are signed straight in.</p>
        <p class="hint">Nothing after a few minutes? Check spam or junk, or send it again.</p>
        <p><button class="btn ghost" id="resend">Send the link again</button></p><p class="msg" hidden></p>
        <p class="hint"><a href="#" id="tosignin">Back to sign in</a></p></div>`;
    $("#tosignin").addEventListener("click", (e) => { e.preventDefault(); history.replaceState(null, "", location.pathname); viewSignedOut(); });
    $("#resend").addEventListener("click", async (e) => {
      e.target.disabled = true;
      const { error } = await sb.auth.resend({ type: "signup", email, options: { emailRedirectTo: new URL(S.base + "profile/", location.href).href } });
      msg($(".msg", root), error ? (/rate|limit|too many/i.test(error.message) ? "Too many attempts. Wait a few minutes." : error.message) : "Sent again.", !error);
      setTimeout(() => { e.target.disabled = false; }, 30000);
    });
  }

  // Ask Supabase to email a reset link. The reply never says whether the email exists, to avoid leaking accounts.
  function viewForgot() {
    root.innerHTML = `
      <div class="auth-card"><h2>Reset your password</h2>
        <form id="f-forgot">
          <label>Email<input type="email" name="email" autocomplete="username" required></label>
          <button class="btn" type="submit">Email me a reset link</button><p class="msg" hidden></p>
          <p class="hint">We'll send a link to set a new password. If it doesn't arrive, check your spam folder. Class students can also ask their teacher.</p>
          <p class="hint"><a href="#" id="back">Back to sign in</a></p>
        </form>
      </div>`;
    $("#back").addEventListener("click", (e) => { e.preventDefault(); viewSignedOut(); });
    $("#f-forgot").addEventListener("submit", async (e) => {
      e.preventDefault();
      const f = e.target, m = $(".msg", f), btn = $("button", f);
      const email = f.email.value.trim().toLowerCase();
      btn.disabled = true;
      // The server decides routing: school students go to their teacher; everyone else gets an emailed link.
      const { data } = await sb.rpc("request_password_reset", { _email: email });
      if (data && data.email_reset === false) {
        btn.disabled = false;
        return msg(m, "Your teacher has been notified and will reset your password for you.", true);
      }
      const { error } = await sb.auth.resetPasswordForEmail(email, { redirectTo: new URL(S.base + "profile/", location.href).href });
      btn.disabled = false;
      if (error && /rate|limit|too many/i.test(error.message)) return msg(m, "Too many attempts. Wait a few minutes and try again.", false);
      msg(m, "If that email has an account, a reset link is on its way.", true);
    });
  }

  // Reached from the emailed link: Supabase signs the user in just long enough to set a new password.
  // New buyers (flagged "welcome" by the payment webhook) see it worded as creating their account.
  function viewRecovery() {
    let welcome = false, user_email = "";
    root.innerHTML = `
      <div class="auth-card"><h2>Set a new password</h2>
        <form id="f-rec">
          <p class="intro" hidden></p>
          <label><span class="pwl">New password</span><input type="password" name="password" autocomplete="new-password" minlength="8" required></label>
          <label>Confirm<input type="password" name="confirm" autocomplete="new-password" minlength="8" required></label>
          <button class="btn" type="submit">Save password</button><p class="msg" hidden></p>
        </form>
      </div>`;
    // Deferred: calling getSession inside the auth state callback can deadlock supabase-js.
    setTimeout(async () => {
      const { data } = await sb.auth.getSession();
      const user = data.session?.user, form = $("#f-rec");
      if (!user?.user_metadata?.welcome || !form) return;
      welcome = true;
      user_email = user.email;
      root.querySelector("h2").textContent = "Create your account";
      const intro = $(".intro", form);
      intro.textContent = `Payment received. Choose a password for ${user.email} to finish.`;
      intro.hidden = false;
      $(".pwl", form).textContent = "Password";
      $("button", form).textContent = "Create account";
    }, 0);
    $("#f-rec").addEventListener("submit", async (e) => {
      e.preventDefault();
      const f = e.target, m = $(".msg", f), btn = $("button", f);
      if (f.password.value !== f.confirm.value) return msg(m, "Passwords do not match.", false);
      btn.disabled = true;
      const { error } = await sb.auth.updateUser({ password: f.password.value, ...(welcome && { data: { welcome: false } }) });
      if (error) { btn.disabled = false; return msg(m, error.message, false); }
      history.replaceState(null, "", location.pathname);  // drop the token from the URL
      recovering = false;
      if (welcome) {
        const me = await S.whoami(true);
        const next = S.base + (me && !me.is_admin ? "dashboard/" : "profile/");
        root.innerHTML = `<div class="auth-card done-card" role="status"><div class="tick" aria-hidden="true">&#10003;</div>
          <h2>Your account is ready</h2><p>You are signed in as <strong>${esc(user_email)}</strong>. Next time, sign in with this email and your new password.</p>
          <p><a class="btn" href="${next}">Start learning</a></p></div>`;
        return;
      }
      msg(m, "Password saved. Signing you in…", true);
      const who = await S.whoami(true);
      location.href = who && !who.is_admin ? S.base + "dashboard/" : S.base + "profile/";
    });
  }

  // ---------- progress helpers ----------
  const subjectSlugs = (subjects) => {
    const out = new Set();
    subjects.forEach((k) => catalog.courses[k]?.slugs.forEach((s) => out.add(s)));
    return out;
  };
  const pct = (done, total) => (total ? Math.round((100 * done) / total) : 0);

  function pills(subjects) {
    return subjects.length
      ? subjects.filter((k) => catalog.courses[k]).map((k) => `<a class="pill" data-accent="${catalog.courses[k].accent}" href="${S.base}${catalog.courses[k].url}">${esc(catalog.courses[k].title)}</a>`).join("")
      : `<span class="hint">No subjects yet.</span>`;
  }

  function subjectPanel(me) {
    const pend = (me.requested || []).filter((k) => catalog.courses[k]);
    const avail = COURSE_KEYS.filter((k) => !me.subjects.includes(k) && !pend.includes(k));
    const pendHtml = pend.map((k) => `<span class="pill pending" data-accent="${catalog.courses[k].accent}">${esc(catalog.courses[k].title)} · waiting for approval <button class="x" data-cancel="${k}" title="Cancel request">×</button></span>`).join("");
    const managed = me.plan_view === "managed" || (me.plan_view === undefined && me.school);
    const req = !me.is_admin && !me.is_teacher && avail.length
      ? `<p class="hint subj-more">Need another subject? Ask your teacher${managed ? "." : `, or see <a class="lnk" href="#plan">your plan</a> below.`}</p>` : "";
    return `<div class="pills">${pills(me.subjects.filter((k) => catalog.courses[k]))}${pendHtml}</div>${req}`;
  }

  function chapterMap(course, done) {
    return course.groups.map((g) => `
      <div class="mapgroup"><h4>${esc(g.title)}</h4><div class="tiles">
      ${g.chapters.map((ch) => {
        const total = ch.slugs.length, n = ch.slugs.filter((s) => done.has(s)).length;
        const st = !total ? "empty" : n === total ? "full" : n ? "part" : "none";
        return `<a class="tile ${st}" href="${S.base}${ch.url}" title="${esc(ch.title)}${total ? ` (${n}/${total} done)` : " (nothing yet)"}">${esc(ch.label)}</a>`;
      }).join("")}</div></div>`).join("");
  }

  const accountCard = () => `<section class="card block"><h3>Account</h3>
        <form id="f-pw" class="inline"><label>New password<input type="password" name="password" autocomplete="new-password" minlength="8" required></label>
        <label>Confirm<input type="password" name="confirm" autocomplete="new-password" minlength="8" required></label>
        <button class="btn" type="submit">Change password</button><p class="msg" hidden></p></form>
        <p><button class="btn ghost" id="signout">Sign out</button></p></section><div id="refer-root"></div><div id="news-root"></div>`;

  const courseTitle = (p) => catalog.courses[p]?.title || (p === "school-all" ? "All subjects" : p);
  // ---------- student dashboard ----------
  function viewDashboard(me, done, attempts = []) {
    const mine = me.subjects.filter((k) => catalog.courses[k]);
    const all = subjectSlugs(mine);
    const doneN = [...all].filter((s) => done.has(s)).length;
    const next = mine.flatMap((k) => catalog.courses[k].slugs).find((s) => !done.has(s));
    const recent = [...done.entries()].filter(([s]) => catalog.artifacts[s]).sort((a, b) => b[1].localeCompare(a[1])).slice(0, 5);
    const perSubject = mine.map((k) => {
      const c = catalog.courses[k], t = c.slugs.length, n = c.slugs.filter((s) => done.has(s)).length;
      return `<section class="card block" data-accent="${c.accent}">
        <div class="row"><h3><a href="${S.base}${c.url}">${esc(c.title)}</a></h3><span class="big">${pct(n, t)}%</span></div>
        <div class="bar2"><i style="width:${pct(n, t)}%"></i></div>
        <p class="hint">${n} of ${t} activities done. Each square is a chapter or syllabus section: filled is all done, half is started, grey has nothing yet.</p>
        ${chapterMap(c, done)}</section>`;
    }).join("");
    const nextA = next && catalog.artifacts[next];

    const account = accountCard();

    // Teachers get the chapter map only: no percentages, up next, history or scores.
    if (me.is_admin || me.is_teacher) {
      const maps = mine.map((k) => {
        const c = catalog.courses[k];
        return `<section class="card block" data-accent="${c.accent}"><h3><a href="${S.base}${c.url}">${esc(c.title)}</a></h3>${chapterMap(c, done)}</section>`;
      }).join("");
      return `<section class="idcard"><h1>${esc(me.name)}</h1><p class="email">${esc(me.email)}${me.email2 ? ` · ${esc(me.email2)}` : ""}</p>${me.is_teacher ? '<p class="hint">Co-teacher: every subject is open to you.</p>' : ""}${subjectPanel(me)}
        <p class="idcard-cta"><a class="btn" href="${S.base}dashboard/">Open your dashboard →</a>${me.is_admin ? ` <a class="btn ghost" href="${S.base}newsletter/">Newsletter</a>` : ""}</p></section><!--split-->
        <p class="hint">Course map. Each square is a chapter or syllabus section: filled means every activity is done, half means started, grey means nothing there yet.</p>${maps}${account}`;
    }

    // The progress overview lives on the dashboard now; the profile keeps subjects, plan and account.
    return `
      <section class="idcard"><h1>${esc(me.name)}</h1><p class="email">${esc(me.email)}${me.email2 ? ` · ${esc(me.email2)}` : ""}${me.school ? ` · ${esc(me.school)}` : ""}</p>${subjectPanel(me)}
        <p class="idcard-cta"><a class="btn" href="${S.base}dashboard/">Open your dashboard →</a></p></section><!--split-->
      <div id="plan-root" class="plan-root"></div>
      ${account}`;
  }

  function wireAccount() {
    window.Referral?.mount(S.me);
    window.News?.mount();
    root.querySelectorAll("[data-req],[data-cancel]").forEach((b) => b.addEventListener("click", async () => {
      b.disabled = true;
      const { error } = b.dataset.req ? await sb.rpc("request_subject", { subject: b.dataset.req }) : await sb.rpc("cancel_request", { subject: b.dataset.cancel });
      if (error) { alert(error.message); b.disabled = false; return; }
      boot();
    }));
    $("#f-pw")?.addEventListener("submit", async (e) => {
      e.preventDefault();
      const f = e.target, m = $(".msg", f);
      if (f.password.value !== f.confirm.value) return msg(m, "Passwords do not match.", false);
      const { error } = await sb.rpc("set_my_password", { new_password: f.password.value });
      if (error) return msg(m, error.message, false);
      f.reset();
      msg(m, "Password changed.", true);
    });
    $("#signout")?.addEventListener("click", async () => {
      await sb.auth.signOut(); S.me = null;
      try { localStorage.removeItem("site.name"); sessionStorage.removeItem("site.me"); } catch (e) {}
      document.querySelectorAll("nav.main a.join").forEach((j) => { j.textContent = "Sign in"; });
      boot();
    });
  }

  // ---------- admin console ----------
  async function loadAdmin() {
    const [{ data: people, error }, { data: prog }, { data: teachers }, { data: attempts }, { data: schools }, { data: schoolTeachers }, { data: ents }, { data: stale }] = await Promise.all([
      sb.from("profiles").select("*").order("name"),
      sb.rpc("admin_progress"),
      sb.from("teachers").select("*").order("name"),
      sb.rpc("admin_attempts"),
      sb.from("schools").select("*").order("name"),
      sb.from("school_teachers").select("*").order("name"),
      sb.from("entitlements").select("*"),
      sb.rpc("admin_stale_passwords"),  // no data until schema v18 is applied: the label just does not show
    ]);
    if (error) throw error;
    const byEmail = new Map();
    (prog || []).forEach((r) => { if (!byEmail.has(r.email)) byEmail.set(r.email, new Map()); byEmail.get(r.email).set(r.slug, r.done_at); });
    return { people: people || [], teachers: teachers || [], byEmail, attempts: attempts || [],
             schools: schools || [], schoolTeachers: schoolTeachers || [], ents: ents || [], stale: new Set(stale || []) };
  }

  // A student's subjects: their own plus their school's while its licence runs.
  const subjectsOf = (state, p) => {
    const sc = p.school_id && state.schools.find((x) => x.id === p.school_id);
    const own = sc && isLive(sc) ? union(p.subjects, schoolSubs(sc, p)) : p.subjects;
    // Plans they pay for (or are gifted) count too, so a paid subject shows beside the school's.
    const bought = (state.ents || []).filter((e) => e.email === p.email && activeEnt(e)).flatMap((e) => (e.product === "school-all" ? COURSE_KEYS : COURSE_KEYS.includes(e.product) ? [e.product] : []));
    return union(own, bought);
  };

  const subjectBoxes = (chosen = []) => COURSE_KEYS.map((k) =>
    `<label class="chk"><input type="checkbox" name="subj" value="${k}" ${chosen.includes(k) ? "checked" : ""}> ${esc(catalog.courses[k].title)}</label>`).join("");

  const classBoxes = (chosen = []) => CLASS_LIST.map((c) =>
    `<div class="clsrow"><b>${esc(c.title)}</b>${c.groups.map((g) =>
      `<label class="chk"><input type="checkbox" name="cls" value="${g.id}" ${chosen.includes(g.id) ? "checked" : ""}> ${esc(g.label)}</label>`).join("")}</div>`).join("");

  const progressOf = (state, p) => {
    const all = subjectSlugs(subjectsOf(state, p)), d = state.byEmail.get(p.email) || new Map();
    const n = [...all].filter((s) => d.has(s)).length;
    return { n, total: all.size, pct: pct(n, all.size) };
  };

  function classTable(state, list) {
    return `<div class="tablewrap"><table class="tbl"><thead><tr><th>Student</th><th>Subjects</th><th>Status</th><th>Progress</th><th></th></tr></thead>
      <tbody class="stu">${adminRows(state, list)}</tbody></table></div>`;
  }

  function classAccordion(state) {
    const avgOf = (list) => (list.length ? Math.round(list.reduce((t, p) => t + progressOf(state, p).pct, 0) / list.length) : 0);
    const bar = (id, title, list, inner) => `<details class="card block cls" name="cls" data-cls="${id}" ${openClass === id ? "open" : ""}>
        <summary><h3>${esc(title)}</h3>${list.length ? `<span class="hint">average progress ${avgOf(list)}%</span>` : ""}</summary>${inner}</details>`;
    const out = [];
    const loose = state.people.filter((p) => !(p.classes || []).length && !p.school_id);
    if (loose.length) out.push(bar("none", "Not in a class", loose, classTable(state, loose)));
    CLASS_LIST.forEach((c) => {
      const ids = c.groups.map((g) => g.id);
      const everyone = state.people.filter((p) => (p.classes || []).some((x) => ids.includes(x)));
      const inner = everyone.length ? classTable(state, everyone) : '<p class="hint">No students in this class yet.</p>';
      out.push(bar(c.id, c.title, everyone, inner));
    });
    return out.join("");
  }
  const plural = (n, w) => `${n} ${w}${n === 1 ? "" : "s"}`;

  const staleTag = (state, p) => state.stale.has(p.email)
    ? ' <span class="pill soft" title="The listed password no longer opens this login. Reset login puts it back.">Password out of date</span>' : "";

  function pwGroups(state) {
    const rows = (list) => `<div class="tablewrap"><table class="tbl"><thead><tr><th>Student</th><th>Email</th><th>Password</th></tr></thead><tbody>${list.map((p) => `<tr><td>${esc(p.name)}</td><td>${esc(p.email)}${p.email2 ? `<br>${esc(p.email2)}` : ""}</td><td><code>${esc(p.password)}</code>${staleTag(state, p)}</td></tr>`).join("")}</tbody></table></div>`;
    const group = (title, list) => `<details class="cls pwgrp"><summary><h3>${esc(title)}</h3><span class="hint">${plural(list.length, "student")}</span></summary>${list.length ? rows(list) : '<p class="hint">No students in this class yet.</p>'}</details>`;
    const out = CLASS_LIST.map((c) => {
      const ids = c.groups.map((g) => g.id);
      return group(c.title, state.people.filter((p) => (p.classes || []).some((x) => ids.includes(x))));
    });
    const loose = state.people.filter((p) => !(p.classes || []).length && !p.school_id);
    if (loose.length) out.unshift(group("Not in a class", loose));
    return out.join("");
  }

  function adminRows(state, list) {
    return list.map((p) => {
      const mine = subjectsOf(state, p), all = subjectSlugs(mine), d = state.byEmail.get(p.email) || new Map();
      const n = [...all].filter((s) => d.has(s)).length;
      const status = p.signed_up_at ? (p.last_seen ? "Active " + fmt(p.last_seen) : "Signed up") : "Not signed up";
      return `<tr data-email="${esc(p.email)}"><td><b>${esc(p.name)}</b>${p.reset_requested_at ? ' <span class="pill soft">Reset requested</span>' : ""}${staleTag(state, p)}<br><span class="hint">${esc(p.email)}${p.email2 ? `<br>${esc(p.email2)}` : ""}</span></td>
        <td><div class="pills">${pills(mine)}</div></td><td>${esc(status)}</td><td>${pct(n, all.size)}%<br><span class="hint">${n}/${all.size}</span></td>
        <td class="acts"><button class="mini ok" data-act="view">Progress</button><button class="mini" data-act="access">Access</button><button class="mini" data-act="edit">Edit</button><button class="mini" data-act="reset">Reset login</button><button class="mini danger" data-act="del">Delete</button></td></tr>`;
    }).join("");
  }

  // One student's lessons, assessment scores and feedback. Re-rendered in place after each change.
  function studentDetail(state, p, onChange) {
    const done = state.byEmail.get(p.email) || new Map();
    const mine = state.attempts.filter((a) => a.email === p.email);
    const live = (slug) => mine.find((a) => a.slug === slug && !a.reset_at);
    const olds = (slug) => mine.filter((a) => a.slug === slug && a.reset_at);
    const review = (a) => `<details class="attempt"><summary><b>${a.pct}%</b> <span class="hint">${a.score}/${a.max} · ${fmt(a.at)}${a.reset_at ? " · reset " + fmt(a.reset_at) : ""}</span></summary>
      ${a.result.items.map((it, i) => `<div class="lessonrow"><b>${i + 1}. ${esc(it.q)}</b> <span class="${it.got >= it.max ? "ok-txt" : "no-txt"}">${it.got}/${it.max}</span><br>
        <span class="hint">Answered:</span> ${it.typed ? esc(it.typed) : "<i>blank</i>"}<br>${it.got >= it.max ? "" : `<span class="hint">Model:</span> ${esc(it.model)}<br>`}<span class="hint">Feedback:</span> ${esc(it.feedback)}</div>`).join("")}</details>`;
    const lesson = (slug) => {
      const a = catalog.artifacts[slug], q = catalog.assessed[slug], t = live(slug), isDone = done.has(slug);
      return `<div class="lessonrow" data-slug="${esc(slug)}"><div class="row"><span><b>${esc(a.title)}</b> <span class="hint">${esc(a.chapterTitle)}</span></span>
        <span>${isDone ? `<span class="ok-txt">✓ Complete</span>` : '<span class="no-txt">Not complete</span>'}
        <button class="mini" data-dn="${isDone ? "0" : "1"}">${isDone ? "Mark not done" : "Mark done"}</button></span></div>
        ${q ? (t ? review(t) + `${t.requested_at && !t.reset_at ? '<span class="pill soft">Retake requested</span> ' : ""}<button class="mini" data-reset="${t.id}">Allow retake</button>` : '<p class="hint">Assessment not attempted.</p>') : '<p class="hint">No assessment on this lesson.</p>'}
        ${olds(slug).length ? `<p class="hint">Earlier attempts</p>${olds(slug).map(review).join("")}` : ""}</div>`;
    };
    const subj = subjectsOf(state, p).filter((k) => catalog.courses[k]).map((k) => {
      const c = catalog.courses[k], n = c.slugs.filter((x) => done.has(x)).length;
      return `<section class="subj"><h4>${esc(c.title)} · ${n}/${c.slugs.length} complete</h4>${chapterMap(c, done)}
        ${c.slugs.map(lesson).join("") || '<p class="hint">No lessons yet.</p>'}</section>`;
    }).join("") || '<p class="hint">No subjects assigned.</p>';
    return `<div class="row"><h3>${esc(p.name)}</h3><button class="btn ghost" value="close" formnovalidate>Close</button></div><p class="hint">${esc(p.email)}</p>${subj}`;
  }

  const schoolOptions = (state, v = "") => `<option value="">None</option>` +
    state.schools.map((sc) => `<option value="${esc(sc.id)}" ${sc.id === v ? "selected" : ""}>${esc(sc.name)}</option>`).join("");
  const dateValue = (d) => (d ? new Date(d).toISOString().slice(0, 10) : "");
  const endOfDay = (v) => (v ? new Date(v + "T23:59:59").toISOString() : null);

  // The teacher plans on sale; must match supabase/functions/paddle-webhook/licence.ts. Anything else is "custom".
  const TEACHER_PLANS = {
    pro: { name: "Teacher Pro", about: "all four courses, 60 students", products: ["ig-econ", "ig-cs", "a-econ", "a-cs"], seats: 60 },
    "single-econ": { name: "Teacher Pro Single: Economics", about: "IGCSE and A-Level, 30 students", products: ["ig-econ", "a-econ"], seats: 30 },
    "single-cs": { name: "Teacher Pro Single: Computer Science", about: "IGCSE and A-Level, 30 students", products: ["ig-cs", "a-cs"], seats: 30 },
  };
  const freePlaces = (sc) => sc.student_tier === "free" && !!sc.student_tests;
  const planOf = (sc) => (!sc.id ? "pro" : (freePlaces(sc) && !sc.per_subject && Object.keys(TEACHER_PLANS).find((k) => {
    const p = TEACHER_PLANS[k].products;
    return p.length === (sc.products || []).length && p.every((c) => sc.products.includes(c));
  })) || "custom");
  const planName = (sc) => TEACHER_PLANS[planOf(sc)]?.name || (freePlaces(sc) ? "Custom, students join free" : `${TIER_NAMES[sc.tier]} for students`);

  const licenceFields = (sc = {}) => {
    const plan = planOf(sc);
    return `
    <label>Plan<select name="plan">${Object.entries(TEACHER_PLANS).map(([k, p]) => `<option value="${k}" ${k === plan ? "selected" : ""}>${p.name} (${p.about})</option>`).join("")}
      <option value="custom" ${plan === "custom" ? "selected" : ""}>School or custom licence</option></select></label>
    <p class="hint" data-for="teacher">As sold on the Plans page: the teacher gets everything in Full for these courses. Students join free for topic tests, assessments and homework; lessons need their own plan.</p>
    <label>Name<input name="sname" value="${esc(sc.name || "")}" required placeholder="School, or the tutor's name or business"></label>
    <fieldset data-for="custom" class="bare">
      <label>Type<select name="kind">${[["school", "School"], ["tutor", "Tutor"]].map(([k, l]) => `<option value="${k}" ${k === (sc.kind || "school") ? "selected" : ""}>${l}</option>`).join("")}</select></label>
      <p class="hint">Subjects on the licence</p><div class="chks">${subjectBoxes(sc.products || [])}</div>
      <label class="chk"><input type="checkbox" name="freeplaces" ${sc.id && freePlaces(sc) ? "checked" : ""}> Students join free (tests and homework only; lessons need their own plan)</label>
      ${tierSelect("tier", sc.tier || "full", "Access level (for the teachers, and for students unless they join free)")}
    </fieldset>
    <div class="fields3"><label>Student places<input type="number" name="seats" min="0" value="${sc.seats ?? TEACHER_PLANS.pro.seats}" required></label>
      <label>End date <span class="hint">(empty = no end)</span><input type="date" name="ends" value="${dateValue(sc.expires_at)}"></label></div>
    <fieldset data-for="custom" class="bare">
      <label class="chk"><input type="checkbox" name="persub" ${sc.per_subject ? "checked" : ""}> Places are per subject (each student takes the subjects their teacher picks; the number above is the limit for each subject)</label>
      <details><summary class="hint">Different limit for a subject (optional, per-subject licences)</summary><div class="fields3">${COURSE_KEYS.map((k) =>
        `<label>${esc(shortTitle(k))}<input type="number" min="0" name="lim-${k}" value="${sc.seat_limits?.[k] ?? ""}" placeholder="${sc.seats ?? 30}"></label>`).join("")}</div></details>
    </fieldset>
    <label>Note (optional)<input name="snote" value="${esc(sc.note || "")}"></label>`;
  };
  // Show only the fields the chosen plan uses, and start its places at the number sold.
  function wireLicence(f) {
    const pick = f.elements.plan;
    const show = () => f.querySelectorAll("[data-for]").forEach((el) => {
      el.hidden = el.disabled = el.dataset.for !== (pick.value === "custom" ? "custom" : "teacher");
    });
    pick.onchange = () => { if (TEACHER_PLANS[pick.value]) f.elements.seats.value = TEACHER_PLANS[pick.value].seats; show(); };
    show();
  }
  const licenceValues = (f, sc = {}) => {
    const plan = TEACHER_PLANS[f.elements.plan.value];
    const base = { name: f.elements.sname.value.trim(), seats: Number(f.elements.seats.value),
      expires_at: endOfDay(f.elements.ends.value), note: f.elements.snote.value.trim() || null };
    if (plan) return { ...base, kind: "tutor", products: plan.products, tier: "full", student_tier: "free", student_tests: true, per_subject: false, seat_limits: null };
    const free = f.elements.freeplaces.checked, had = freePlaces(sc);
    return { ...base, kind: f.elements.kind.value, products: [...f.querySelectorAll("[name=subj]:checked")].map((c) => c.value),
      tier: f.elements.tier.value, student_tier: free ? "free" : had ? null : sc.student_tier ?? null, student_tests: free || (!had && !!sc.student_tests),
      per_subject: f.elements.persub.checked,
      seat_limits: (() => { const o = {}; COURSE_KEYS.forEach((k) => { const v = f.elements["lim-" + k].value; if (v !== "") o[k] = Number(v); }); return Object.keys(o).length ? o : null; })(),
    };
  };

  function schoolsPanel(state) {
    const list = state.schools.map((sc) => {
      const studs = state.people.filter((p) => p.school_id === sc.id), tch = state.schoolTeachers.filter((t) => t.school_id === sc.id);
      const warn = !isLive(sc) || seatsFull(sc, studs);
      return `<details class="card block cls ${warn ? "attn" : ""}" name="cls" data-cls="sch-${esc(sc.id)}" ${openClass === "sch-" + sc.id ? "open" : ""}>
        <summary><h3>${esc(sc.name)}</h3>${sc.kind === "tutor" ? '<span class="pill soft">Tutor</span>' : ""}<span class="hint">${esc(licenceLine(sc, studs))}</span></summary>
        <div class="row"><div class="pills">${pills(sc.products)}</div>
          <span class="acts"><button class="mini" data-sedit="${esc(sc.id)}">Edit licence</button> <button class="mini danger" data-sdel="${esc(sc.id)}">Delete</button></span></div>
        ${sc.note ? `<p class="hint">${esc(sc.note)}</p>` : ""}
        <div class="subj"><h4>Teachers (${tch.length})</h4></div>
        ${tch.length ? `<div class="tablewrap"><table class="tbl"><thead><tr><th>Name</th><th>Email</th><th>Password</th><th></th></tr></thead><tbody>
          ${tch.map((t) => `<tr data-email="${esc(t.email)}"><td>${esc(t.name)}</td><td>${esc(t.email)}</td><td><code>${esc(t.password)}</code></td><td><button class="mini danger" data-strm="1">Remove</button></td></tr>`).join("")}</tbody></table></div>`
          : '<p class="hint">No teachers yet. Add one so they can manage their own students.</p>'}
        <form class="inline f-steach" data-school="${esc(sc.id)}"><label>Name<input name="tname" required></label><label>Email<input type="email" name="temail" required></label>
          <button class="btn" type="submit">Add teacher</button><p class="msg" hidden></p></form>
        <div class="subj"><h4>Students (${studs.length}${sc.per_subject ? "" : " of " + sc.seats})</h4></div>
        ${studs.length ? classTable(state, studs) : '<p class="hint">No students yet. Its teachers add them from their profile page.</p>'}
      </details>`;
    }).join("");
    return `<section class="card block"><h3>New school or tutor</h3>
        <p class="hint">Pick the plan, create the licence, then open it below and add the teacher. Teachers sign in on the Profile page and add their own students, up to the number of places. Access through the licence stops when the end date passes; progress is kept.</p>
        <form id="f-school">${licenceFields()}<button class="btn" type="submit">Create licence</button><p class="msg" hidden></p></form></section>
      ${list || '<p class="hint">No schools or tutors yet.</p>'}`;
  }

  // ---------- Access panel ----------
  // Paid rows come from Paddle (read only here; a subject swap also changes the Paddle subscription, through the
  // paddle-admin function). Gifts are manual rows: free, never billed, any subject or All-Access, optionally until a date.
  // What the student can open is the best active row per subject, plus their school or tutor licence.
  const PRODUCTS = [...COURSE_KEYS, "school-all"];
  const productName = (k) => (k === "school-all" ? "All-Access (every course)" : catalog.courses[k]?.title || k);
  const RANKS = { free: 0, basic: 1, full: 2, vip: 3 };
  const activeEnt = (e) => new Date(e.starts_at) <= new Date() && (!e.expires_at || new Date(e.expires_at) > new Date());
  function accessHtml(state, p) {
    const ents = state.ents.filter((e) => e.email === p.email);
    const paid = ents.filter((e) => e.source === "payment"), gifts = ents.filter((e) => e.source === "manual");
    const sc = p.school_id && state.schools.find((x) => x.id === p.school_id);
    const best = COURSE_KEYS.map((k) => {
      const tiers = ents.filter((e) => activeEnt(e) && (e.product === k || e.product === "school-all")).map((e) => ({ t: e.tier, why: e.source === "payment" ? "paid" : "gift" }));
      if (sc && isLive(sc) && schoolSubs(sc, p).includes(k)) tiers.push({ t: sc.student_tier || sc.tier, why: sc.name });
      const top = tiers.sort((a, b) => RANKS[b.t] - RANKS[a.t])[0];
      return top ? `<li><b>${esc(catalog.courses[k].title)}</b>: ${TIER_NAMES[top.t]} <span class="hint">(${esc(top.why)})</span></li>` : "";
    }).join("");
    // All-Access is every course at its own level; a single course is sold as Basic or Full.
    const tierOpts = (prod, v) => (prod === "school-all" ? ["vip"] : ["basic", "full"]).concat(v).filter((t, i, all) => t && all.indexOf(t) === i)
      .map((t) => `<option value="${t}" ${t === (v || (prod === "school-all" ? "vip" : "full")) ? "selected" : ""}>${TIER_NAMES[t]}</option>`).join("");
    const left = PRODUCTS.filter((k) => !gifts.some((g) => g.product === k));
    return `<div class="row"><h3>Access: ${esc(p.name)}</h3><button class="btn ghost" value="close" formnovalidate>Close</button></div><p class="hint">${esc(p.email)}</p>
      <section class="card block"><h4 style="margin-top:0">What they can open now</h4>${best ? `<ul class="plain">${best}</ul>` : '<p class="hint">Only the free samples.</p>'}</section>
      <section class="card block"><h4 style="margin-top:0">Paid through Paddle</h4>
        ${paid.length ? `<div class="tablewrap"><table class="tbl"><tbody>${paid.map((e) => `<tr data-p="${e.product}"><td><b>${esc(productName(e.product))}</b><br><span class="hint">${TIER_NAMES[e.tier]} · ${esc(e.plan)} · ${activeEnt(e) ? "paid until" : "ended"} ${e.expires_at ? fmt(e.expires_at) : "no end"}</span></td>
            <td class="acts">${COURSE_KEYS.includes(e.product) && activeEnt(e) ? `<select class="swapto">${COURSE_KEYS.filter((k) => k !== e.product).map((k) => `<option value="${k}">${esc(catalog.courses[k].title)}</option>`).join("")}</select> <button type="button" class="mini" data-swap="${e.product}">Switch subject</button>` : ""}</td></tr>`).join("")}</tbody></table></div>
          <p class="hint">Switching changes their Paddle subscription to the new subject at the same tier and billing period. No charge and no refund, because every subject costs the same at a given tier. Paid upgrades, cancellations and refunds stay in Paddle.</p>`
          : '<p class="hint">Not paying for anything.</p>'}</section>
      <section class="card block"><h4 style="margin-top:0">Gifts</h4><p class="hint">Free access you give: family, a favour, a goodwill upgrade. Nobody is charged and Paddle is not touched. If they also pay for the subject, they get whichever is higher.</p>
        ${gifts.length ? `<div class="tablewrap"><table class="tbl"><tbody>${gifts.map((e) => `<tr data-g="${e.product}"><td><b>${esc(productName(e.product))}</b>${activeEnt(e) ? "" : ' <span class="pill soft">Ended</span>'}</td>
            <td><select class="g-tier" aria-label="Plan">${tierOpts(e.product, e.tier)}</select></td><td><input type="date" class="g-until" value="${e.expires_at ? dateValue(e.expires_at) : ""}" aria-label="Until (empty = no end)"></td>
            <td><input class="g-note" value="${esc(e.note || "")}" placeholder="Note" aria-label="Note"></td>
            <td class="acts"><button type="button" class="mini ok" data-gsave="1">Save</button><button type="button" class="mini danger" data-gdel="1">Remove</button></td></tr>`).join("")}</tbody></table></div>` : '<p class="hint">No gifts.</p>'}
        ${left.length ? `<div class="fields3" style="margin-top:12px"><label>Give<select id="ng-prod">${left.map((k) => `<option value="${k}">${esc(productName(k))}</option>`).join("")}</select></label>
          <label>Plan<select id="ng-tier">${tierOpts(left[0])}</select></label><label>Until <span class="hint">(optional)</span><input type="date" id="ng-until"></label></div>
        <label>Note <span class="hint">(optional, for you)</span><input id="ng-note" placeholder="e.g. family, or goodwill after a bug"></label>
        <p><button type="button" class="btn" id="ng-add">Give access</button></p>` : ""}</section>
      ${sc ? `<section class="card block"><h4 style="margin-top:0">Through ${esc(sc.name)}</h4><p class="hint">${esc(schoolSubs(sc, p).map((k) => catalog.courses[k]?.title || k).join(", "))} at ${TIER_NAMES[sc.student_tier || sc.tier]} level${sc.student_tests ? ", plus topic tests and assessments" : ""}, ${isLive(sc) ? (sc.expires_at ? "until " + fmt(sc.expires_at) : "no end date") : "ended"}. Change it in Schools &amp; tutors.</p></section>` : ""}
      <p class="msg" id="acc-msg" hidden></p>`;
  }
  function openAccess(state, p, host) {
    const dlg2 = $("#dlg2"), f = $("#f-view");
    const draw = () => {
      f.innerHTML = accessHtml(state, p);
      const prod = $("#ng-prod", f);
      if (!prod) return;
      const fit = () => { $("#ng-tier", f).innerHTML = (prod.value === "school-all" ? ["vip"] : ["full", "basic"])
        .map((t) => `<option value="${t}">${TIER_NAMES[t]}</option>`).join(""); };
      prod.onchange = fit;
      fit();
    };
    const say = (t, ok) => msg($("#acc-msg", f), t, ok);
    const reload = async (note) => { Object.assign(state, await loadAdmin()); draw(); if (note) say(note, true); };
    draw();
    if (!dlg2.open) dlg2.showModal();
    f.onclick = async (ev) => {
      const b = ev.target.closest("button[type=button]");
      if (!b) return;
      if (b.id === "ng-add") {
        const prod = $("#ng-prod", f).value, until = $("#ng-until", f).value;
        b.disabled = true;
        const { error } = await sb.rpc("admin_set_gift", { _email: p.email, _product: prod, _tier: $("#ng-tier", f).value, _expires: until ? endOfDay(until) : null, _note: $("#ng-note", f).value });
        if (error) { b.disabled = false; return say(error.message, false); }
        return reload(`Gave ${productName(prod)}.`);
      }
      const g = b.closest("[data-g]");
      if (g && b.dataset.gsave) {
        const until = $(".g-until", g).value;
        const { error } = await sb.rpc("admin_set_gift", { _email: p.email, _product: g.dataset.g, _tier: $(".g-tier", g).value, _expires: until ? endOfDay(until) : null, _note: $(".g-note", g).value });
        return error ? say(error.message, false) : reload("Saved.");
      }
      if (g && b.dataset.gdel) {
        if (!confirm(`Remove the ${productName(g.dataset.g)} gift from ${p.name}? Anything they pay for is not affected.`)) return;
        const { error } = await sb.rpc("admin_remove_gift", { _email: p.email, _product: g.dataset.g });
        return error ? say(error.message, false) : reload("Gift removed.");
      }
      if (b.dataset.swap) {
        const from = b.dataset.swap, to = $(".swapto", b.closest("tr")).value;
        if (!confirm(`Switch ${p.name}'s paid ${productName(from)} to ${productName(to)}?\n\nTheir Paddle subscription changes to ${productName(to)} at the same tier and billing period, with no charge. Access moves straight away.`)) return;
        b.disabled = true; say("Changing their Paddle subscription…", true);
        const { data, error } = await sb.functions.invoke("paddle-admin", { body: { action: "swap", email: p.email, from, to } });
        if (error) {
          const j = await error.context?.json?.().catch(() => null);
          b.disabled = false;
          return say(j?.error || (error.context?.status === 404 ? "The paddle-admin function is not deployed yet." : error.message), false);
        }
        return reload(`Switched to ${productName(to)}: ${data.moved}.`);
      }
    };
    dlg2.addEventListener("close", () => renderAdmin(host), { once: true });
  }

  async function renderAdmin(host) {
    host.innerHTML = `<p class="hint">Loading students…</p>`;
    let state;
    try { state = await loadAdmin(); }
    catch (e) { host.innerHTML = `<p class="msg err">Could not load students: ${esc(e.message)}. Has schema.sql been run?</p>`; return; }

    const pending = state.people.flatMap((p) => (p.requested || []).filter((k) => catalog.courses[k]).map((k) => ({ p, k })));
    const retakes = state.attempts.filter((a) => a.requested_at && !a.reset_at).map((a) => ({ a, p: state.people.find((x) => x.email === a.email) })).filter((r) => r.p);
    const resets = state.people.filter((p) => p.reset_requested_at).sort((a, b) => b.reset_requested_at.localeCompare(a.reset_requested_at));
    const alerts = pending.length + retakes.length + resets.length;
    const schoolName = (p) => (p.school_id && (state.schools.find((s) => s.id === p.school_id) || {}).name) || "";
    const tab = adminTab || (alerts ? "approvals" : "students");
    const toggleClass = (d) => d.addEventListener("toggle", () => { if (d.open) openClass = d.dataset.cls; else if (openClass === d.dataset.cls) openClass = null; });
    host.innerHTML = `
      <div class="tabs admintabs" role="tablist">
        <button data-at="approvals">Approvals${alerts ? ` (${alerts})` : ""}</button><button data-at="students">Classes</button>
        <button data-at="schools">Schools &amp; tutors</button><button data-at="customers">Customers</button><button data-at="add">Add students</button><button data-at="pw">Passwords</button><button data-at="me">My profile</button></div>
      <div class="tabpanel" data-panel="approvals"><section class="card block ${resets.length ? "attn" : ""}"><h3>Password resets (${resets.length})</h3>
        ${resets.length ? `<p class="hint">Students who used "Forgot your password?". Reset login puts their password back to the one on the list; tell them that password.</p><ul class="plain">${resets.map((p) => `<li class="row" data-email="${esc(p.email)}"><span><b>${esc(p.name)}</b> <span class="hint">${esc(p.email)}${schoolName(p) ? " · " + esc(schoolName(p)) : ""} · asked ${fmt(p.reset_requested_at)}</span></span>
          <span><button class="mini ok" data-rp="${esc(p.email)}">Reset login</button></span></li>`).join("")}</ul>` : '<p class="hint">Nothing waiting.</p>'}</section>
        <section class="card block ${retakes.length ? "attn" : ""}"><h3>Retake requests (${retakes.length})</h3>
        ${retakes.length ? `<ul class="plain">${retakes.map(({ a, p }) => `<li class="row" data-id="${a.id}"><span><b>${esc(p.name)}</b> <span class="hint">${esc(catalog.artifacts[a.slug]?.title || a.slug)} · scored ${a.pct}% · asked ${fmt(a.requested_at)}</span></span>
          <span><button class="mini ok" data-rt="yes">Allow retake</button> <button class="mini danger" data-rt="no">Decline</button></span></li>`).join("")}</ul>` : '<p class="hint">Nothing waiting.</p>'}</section>
        <section class="card block ${pending.length ? "attn" : ""}"><div class="row"><h3>Pending approvals (${pending.length})</h3>${pending.length > 1 ? '<button class="mini" id="approveall">Approve all</button>' : ""}</div>
        ${pending.length ? `<ul class="plain">${pending.map(({ p, k }) => `<li class="row" data-email="${esc(p.email)}" data-subj="${k}">
          <span><b>${esc(p.name)}</b> <span class="hint">${esc(p.email)}</span> wants <span class="pill" data-accent="${catalog.courses[k].accent}">${esc(catalog.courses[k].title)}</span></span>
          <span><button class="mini ok" data-ap="yes">Approve</button> <button class="mini danger" data-ap="no">Decline</button></span></li>`).join("")}</ul>` : '<p class="hint">Nothing waiting.</p>'}</section></div>
      <div class="tabpanel" data-panel="add"><section class="card block"><h3>Add students</h3>
        <form id="f-add"><label>One student per line: <b>Name, email</b> or <b>Name, email, second email</b> (a password is generated for each)
          <textarea name="lines" rows="5" required placeholder="An Nguyen, an@school.edu.vn, parent@gmail.com"></textarea></label>
          <div class="chks">${classBoxes()}</div>
          ${state.schools.length ? `<label>School or tutor (optional: puts them on that licence)<select name="school">${schoolOptions(state)}</select></label>` : ""}
          <button class="btn" type="submit">Add students</button><p class="msg" hidden></p></form></section></div>
      <div class="tabpanel" data-panel="pw"><section class="card block"><h3>Student passwords (${state.people.length})</h3>
        <p class="hint">Assigned passwords, visible to admins only. Students sign in with these. “Password out of date” means the listed one no longer works, usually because the student changed it; Reset login puts it back.</p>
        <div class="row"><span></span><button class="mini" id="copypw">Copy as table</button></div>
        ${pwGroups(state)}</section>
      <section class="card block"><h3>Co-teachers</h3>
        <p class="hint">Can open every subject and class content. No admin panel and no student data.</p>
        ${state.teachers.length ? `<div class="tablewrap"><table class="tbl"><thead><tr><th>Name</th><th>Email</th><th>Password</th><th></th></tr></thead><tbody id="tch">
          ${state.teachers.map((t) => `<tr data-email="${esc(t.email)}"><td>${esc(t.name)}</td><td>${esc(t.email)}</td><td><code>${esc(t.password)}</code></td><td><button class="mini danger" data-rm="1">Remove</button></td></tr>`).join("")}</tbody></table></div>` : '<p class="hint">None yet.</p>'}
        <form id="f-teacher" class="inline"><label>Name<input name="tname" required></label><label>Email<input type="email" name="temail" required></label>
          <button class="btn" type="submit">Add co-teacher</button><p class="msg" hidden></p></form></section></div>
      <div class="tabpanel" data-panel="students"><div class="row"><h3>Classes</h3><button class="mini" id="csv">Export CSV</button></div>
        <p class="hint">Open a class to manage its students.</p>${classAccordion(state)}</div>
      <div class="tabpanel" data-panel="schools">${schoolsPanel(state)}</div>
      <div class="tabpanel" data-panel="customers"><div id="crm-host"><p class="hint">Loading…</p></div></div>
      <div class="tabpanel" data-panel="me">${adminMe}</div>
      <dialog id="dlg"><form method="dialog" id="f-edit"></form></dialog>
      <dialog id="dlg2" class="wide"><form method="dialog" id="f-view"></form></dialog>`;
    const showTab = (t) => {
      adminTab = t;
      host.querySelectorAll("[data-at]").forEach((b) => b.classList.toggle("on", b.dataset.at === t));
      host.querySelectorAll(".tabpanel").forEach((d) => (d.hidden = d.dataset.panel !== t));
      if (t === "customers") loadCrm(host);
    };
    const loadCrm = (h) => {
      const go = () => window.AdminCRM.render(h.querySelector("#crm-host"), sb);
      if (window.AdminCRM) { if (!h.querySelector("#crm-host .tablewrap, #crm-host #crm-list")) go(); return; }
      const sc = document.createElement("script");
      sc.src = document.querySelector('script[src*="profile.js"]').src.replace("profile.js", "crm.js");
      sc.onload = go; document.head.appendChild(sc);
    };
    host.querySelectorAll("[data-at]").forEach((b) => b.addEventListener("click", () => showTab(b.dataset.at)));
    showTab(tab);
    wireAccount();

    $("#f-add").addEventListener("submit", async (e) => {
      e.preventDefault();
      const f = e.target, m = $(".msg", f);
      const classes = [...f.querySelectorAll("[name=cls]:checked")].map((c) => c.value);
      const school_id = f.elements.school?.value || null;
      if (!classes.length && !school_id) return msg(m, "Tick at least one class or pick a school.", false);
      const subjects = classSubjects(classes);
      const taken = new Set(state.people.map((x) => x.password));
      const have = new Map(state.people.map((x) => [x.email, x]));
      const used = new Set(state.people.flatMap((x) => [x.email, x.email2].filter(Boolean)));
      const fresh = [], existing = [], { rows, bad } = parseStudentLines(f.lines.value);
      rows.forEach(({ line, name, email, email2 }) => {
        if (have.has(email)) return existing.push({ email, name, subjects, classes, school_id });
        if ([email, email2].some((x) => x && used.has(x))) return bad.push(line + " (email already in use)");
        [email, email2].filter(Boolean).forEach((x) => used.add(x));
        const password = genPassword(taken); taken.add(password);
        fresh.push({ email, email2, name, subjects, classes, password, school_id });
      });
      if (bad.length) return msg(m, `Check these lines (need a name and one or two valid emails): ${bad.join(" | ")}`, false);
      if (fresh.length) {
        const { error } = await sb.from("profiles").insert(fresh);
        if (error) return msg(m, error.message, false);
        for (const r of fresh) {
          for (const addr of [r.email, r.email2].filter(Boolean)) {
            const { error: e2 } = await sb.rpc("admin_create_login", { target: addr });
            if (e2) return msg(m, `Added ${r.name} but could not create the login for ${addr}: ${e2.message}`, false);
          }
        }
      }
      for (const r of existing) {
        const old = have.get(r.email);
        const { error } = await sb.from("profiles").update({ name: r.name, subjects: union(old.subjects, r.subjects), classes: union(old.classes || [], r.classes), school_id: r.school_id || old.school_id }).eq("email", r.email);
        if (error) return msg(m, error.message, false);
      }
      renderAdmin(host);
    });

    $("#copypw").addEventListener("click", async () => {
      const text = ["Name\tEmail\tEmail 2\tPassword", ...state.people.map((p) => [p.name, p.email, p.email2 || "", p.password].join("\t"))].join("\n");
      await navigator.clipboard.writeText(text);
      $("#copypw").textContent = "Copied";
    });

    const decide = async (p, k, yes) => {
      const subjects = yes && !p.subjects.includes(k) ? [...p.subjects, k] : p.subjects;
      const { error } = await sb.from("profiles").update({ subjects, requested: (p.requested || []).filter((x) => x !== k) }).eq("email", p.email);
      if (error) alert(error.message);
      p.subjects = subjects; p.requested = (p.requested || []).filter((x) => x !== k);
    };
    host.querySelectorAll("[data-ap]").forEach((b) => b.addEventListener("click", async () => {
      const li = b.closest("li");
      await decide(state.people.find((x) => x.email === li.dataset.email), li.dataset.subj, b.dataset.ap === "yes");
      renderAdmin(host);
    }));
    host.querySelectorAll("[data-rt]").forEach((b) => b.addEventListener("click", async () => {
      const id = Number(b.closest("li").dataset.id);
      const { error } = await sb.rpc(b.dataset.rt === "yes" ? "admin_reset_attempt" : "admin_decline_retake", { _id: id });
      if (error) alert(error.message); else { S.refreshBell?.(); renderAdmin(host); }
    }));
    host.querySelectorAll("[data-rp]").forEach((b) => b.addEventListener("click", async () => {
      const p = state.people.find((x) => x.email === b.dataset.rp);
      const { error } = await sb.rpc("admin_reset_login", { target: b.dataset.rp });
      alert(error ? "Could not reset: " + error.message : `Done. ${p.name} can sign in with: ${p.password}`);
      if (!error) { S.refreshBell?.(); renderAdmin(host); }
    }));
    $("#approveall")?.addEventListener("click", async () => { for (const { p, k } of pending) await decide(p, k, true); renderAdmin(host); });

    $("#csv").addEventListener("click", () => {
      const head = ["Name", "Email", "Email 2", "Classes", "Subjects", "Done", "Total", "Percent"];
      const lines = state.people.map((p) => {
        const all = subjectSlugs(subjectsOf(state, p)), d = state.byEmail.get(p.email) || new Map(), n = [...all].filter((s) => d.has(s)).length;
        return [p.name, p.email, p.email2 || "", (p.classes || []).join(" "), p.subjects.join(" "), n, all.size, pct(n, all.size)].map((v) => `"${String(v).replace(/"/g, '""')}"`).join(",");
      });
      const a = document.createElement("a");
      a.href = URL.createObjectURL(new Blob([[head.join(","), ...lines].join("\n")], { type: "text/csv" }));
      a.download = "progress.csv"; a.click();
    });

    $("#f-teacher").addEventListener("submit", async (e) => {
      e.preventDefault();
      const f = e.target, m = $(".msg", f), email = f.temail.value.trim().toLowerCase();
      if (!EMAIL_RE.test(email)) return msg(m, "Enter a valid email.", false);
      const taken = new Set([...state.people, ...state.teachers].map((x) => x.password));
      const { error } = await sb.rpc("admin_add_teacher", { t_name: f.tname.value.trim(), t_email: email, t_password: genPassword(taken) });
      if (error) return msg(m, error.message, false);
      renderAdmin(host);
    });
    $("#tch")?.addEventListener("click", async (e) => {
      const btn = e.target.closest("[data-rm]");
      if (!btn) return;
      const email = btn.closest("tr").dataset.email;
      if (!confirm(`Remove co-teacher ${email}? Their login is deleted.`)) return;
      const { error } = await sb.rpc("admin_remove_teacher", { t_email: email });
      if (error) alert(error.message); else renderAdmin(host);
    });

    wireLicence($("#f-school"));
    $("#f-school").addEventListener("submit", async (e) => {
      e.preventDefault();
      const f = e.target, m = $(".msg", f), v = licenceValues(f);
      if (!v.products.length) return msg(m, "Tick at least one subject.", false);
      const base = v.name.toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "") || "school";
      let id = base;
      for (let i = 2; state.schools.some((x) => x.id === id); i++) id = `${base}-${i}`;
      const { error } = await sb.from("schools").insert({ id, ...v });
      if (error) return msg(m, error.message, false);
      openClass = "sch-" + id;
      renderAdmin(host);
    });
    host.querySelectorAll("[data-sedit]").forEach((b) => b.addEventListener("click", () => {
      const sc = state.schools.find((x) => x.id === b.dataset.sedit), dlg = $("#dlg"), f = $("#f-edit");
      f.innerHTML = `<h3>Edit licence</h3>${licenceFields(sc)}
        <p class="hint">Lowering seats below the number of students doesn't remove anyone, but no one can be added until there's room.</p>
        <div class="row"><button class="btn" value="save">Save</button><button class="btn ghost" value="cancel" formnovalidate>Cancel</button></div>`;
      wireLicence(f);
      dlg.showModal();
      f.onsubmit = async (ev) => {
        if (ev.submitter?.value !== "save") return;
        const v = licenceValues(f, sc);
        if (!v.products.length) { ev.preventDefault(); return alert("Tick at least one subject."); }
        const { error } = await sb.from("schools").update(v).eq("id", sc.id);
        if (error) return alert(error.message);
        renderAdmin(host);
      };
    }));
    host.querySelectorAll("[data-sdel]").forEach((b) => b.addEventListener("click", async () => {
      const sc = state.schools.find((x) => x.id === b.dataset.sdel);
      if (!confirm(`Delete ${sc.name}? Its teacher logins are deleted. Its students stay on the site with no licence (and lose its subjects).`)) return;
      const { error } = await sb.rpc("admin_delete_school", { _school: sc.id });
      if (error) alert(error.message); else renderAdmin(host);
    }));
    host.querySelectorAll(".f-steach").forEach((f) => f.addEventListener("submit", async (e) => {
      e.preventDefault();
      const m = $(".msg", f), email = f.temail.value.trim().toLowerCase();
      if (!EMAIL_RE.test(email)) return msg(m, "Enter a valid email.", false);
      const taken = new Set([...state.people, ...state.teachers, ...state.schoolTeachers].map((x) => x.password));
      const { error } = await sb.rpc("admin_add_school_teacher", { _school: f.dataset.school, t_name: f.tname.value.trim(), t_email: email, t_password: genPassword(taken) });
      if (error) return msg(m, error.message, false);
      renderAdmin(host);
    }));
    host.querySelectorAll("[data-strm]").forEach((b) => b.addEventListener("click", async () => {
      const email = b.closest("tr").dataset.email;
      if (!confirm(`Remove teacher ${email}? Their login is deleted. Their students are not affected.`)) return;
      const { error } = await sb.rpc("admin_remove_school_teacher", { t_email: email });
      if (error) alert(error.message); else renderAdmin(host);
    }));

    host.querySelectorAll("details.cls").forEach(toggleClass);
    host.querySelectorAll(".stu").forEach((tb) => tb.addEventListener("click", async (e) => {
      const btn = e.target.closest("[data-act]");
      if (!btn) return;
      const email = btn.closest("tr").dataset.email, p = state.people.find((x) => x.email === email);
      if (btn.dataset.act === "access") return openAccess(state, p, host);
      if (btn.dataset.act === "view") {
        const dlg2 = $("#dlg2"), fv = $("#f-view");
        const draw = () => {
          const y = dlg2.scrollTop;
          fv.innerHTML = studentDetail(state, p);
          dlg2.scrollTop = y;
        };
        draw();
        if (!dlg2.open) dlg2.showModal();
        const refresh = async () => { Object.assign(state, await loadAdmin()); draw(); };
        fv.onclick = async (ev) => {
          const dn = ev.target.closest("[data-dn]"), rs = ev.target.closest("[data-reset]");
          if (dn) {
            const slug = dn.closest("[data-slug]").dataset.slug;
            const { error } = await sb.rpc("admin_set_done", { _email: p.email, _slug: slug, _done: dn.dataset.dn === "1" });
            if (error) return alert(error.message);
            await refresh();
          } else if (rs) {
            if (!confirm(`Allow ${p.name} to retake this assessment? The current attempt is kept in their history.`)) return;
            const { error } = await sb.rpc("admin_reset_attempt", { _id: Number(rs.dataset.reset) });
            if (error) return alert(error.message);
            await refresh();
          }
        };
        dlg2.addEventListener("close", () => renderAdmin(host), { once: true });
      } else if (btn.dataset.act === "reset") {
        if (!confirm(`Recreate the login(s) for ${p.name} with the password on the list? They keep their progress.`)) return;
        const { error } = await sb.rpc("admin_reset_login", { target: email });
        alert(error ? "Could not reset: " + error.message : "Done. " + p.name + " can sign in with: " + p.password);
        if (!error) renderAdmin(host);
      } else if (btn.dataset.act === "del") {
        if (!confirm(`Delete ${p.name} (${email}) and all their progress? This cannot be undone.`)) return;
        const { error } = await sb.rpc("admin_delete_student", { target: email });
        if (error) alert(error.message); else renderAdmin(host);
      } else {
        const dlg = $("#dlg"), f = $("#f-edit");
        f.innerHTML = `<h3>Edit student</h3><p class="hint">${esc(email)}</p>
          <label>Name<input name="name" value="${esc(p.name)}" required></label>
          <label>Second email (optional)<input type="email" name="email2" value="${esc(p.email2 || "")}"></label>
          <label>Assigned password<input name="password" value="${esc(p.password)}" required minlength="8"></label>
          <p class="hint">Changing the password only affects new logins. Use Reset login to apply it to a student who already has one.</p>
          <p class="hint">Classes</p><div class="chks">${classBoxes(p.classes || [])}</div>
          <p class="hint">Subjects and tiers are on the <b>Access</b> button. A class adds its own subject automatically.</p>
          ${state.schools.length ? `<label>School or tutor<select name="school">${schoolOptions(state, p.school_id || "")}</select></label>
          <p class="hint">A school or tutor licence gives its own subjects at its tier, on top of the ones ticked above.</p>` : ""}
          <p class="hint">To change the main email address, delete the student and add them again. A second email gets its own login with the same password.</p>
          <div class="row"><button class="btn" value="save">Save</button><button class="btn ghost" value="cancel" formnovalidate>Cancel</button></div>`;
        dlg.showModal();
        f.onsubmit = async (ev) => {
          if (ev.submitter?.value !== "save") return;
          const classes = [...f.querySelectorAll("[name=cls]:checked")].map((c) => c.value);
          const subjects = union(p.subjects, classSubjects(classes));
          const e2 = f.elements.email2.value.trim().toLowerCase();
          if (e2 && !EMAIL_RE.test(e2)) return alert("Second email is not valid.");
          const school_id = f.elements.school ? f.elements.school.value || null : p.school_id;
          const { error } = await sb.from("profiles").update({ name: f.elements.name.value.trim(), subjects, classes, school_id, password: f.elements.password.value.trim() }).eq("email", email);
          if (error) return alert(error.message);
          if (e2 !== (p.email2 || "")) {
            const { error: e3 } = await sb.rpc("admin_set_email2", { target: email, new_email2: e2 });
            if (e3) alert("Saved, but the second email failed: " + e3.message);
          }
          renderAdmin(host);
        };
      }
    }));
  }

  // ---------- school or tutor teacher ----------
  // Account only. Students, classes and trackers are on the Dashboard (teacher.js); the licence is in the plan section below.
  function viewTeacherProfile(me) {
    const sc = me.school, subjects = sc.products.filter((k) => catalog.courses[k]);
    root.innerHTML = `
      <section class="idcard"><h1>${esc(me.name)}</h1><p class="email">${esc(me.email)} · ${esc(sc.name)}</p>
        <div class="pills">${pills(subjects)}</div>
        <p class="idcard-cta"><a class="btn" href="${S.base}dashboard/">Open your dashboard →</a></p></section>
      <div id="plan-root" class="plan-root"></div>
      ${accountCard()}`;
    wireAccount();
    S.renderPlan?.($("#plan-root"), me);
  }

  // ---------- boot ----------
  async function boot() {
    if (recovering) return viewRecovery();
    const me = await S.whoami(true);
    // Signing in here does not reload the page, so bring the menu button and bell up to date.
    if (me) { S.adaptNav?.(); S.refreshBell?.(); }
    if (me && confirming && !me.is_admin && !me.is_teacher) { location.replace(S.base + "dashboard/"); return; }
    if (!me && !(await S.session())) return location.hash === "#signup" ? viewSignUp() : viewSignedOut();  // sign-in needs nothing else, so show it straight away
    try { catalog = catalog || (await S.catalog()); } catch (e) {
      root.innerHTML = `<div class="placeholder"><h2>Could not load</h2><p>Check your connection and refresh the page.</p></div>`;
      return;
    }
    if (me) {
      const next = sessionStorage.getItem("site.next");
      if (next) { sessionStorage.removeItem("site.next"); if (next.startsWith(S.base)) { location.href = next; return; } }
    }
    if (!me) {
      if (await S.session()) {
        root.innerHTML = `<div class="placeholder"><h2>Not on the class list</h2><p>You are signed in, but this email has not been added by your teacher.</p>
          <p><button class="btn ghost" id="signout">Sign out</button></p></div>`;
        return wireAccount();
      }
      return viewSignedOut();
    }
    if (me.is_school_teacher) return viewTeacherProfile(me);
    const done = await S.loadProgress();
    let attempts = [];
    if (!me.is_admin && !me.is_teacher) attempts = (await S.sb.rpc("my_attempts")).data || [];
    const [head, body] = viewDashboard(me, done, attempts).split("<!--split-->");
    if (me.is_admin) {
      adminMe = body;
      root.innerHTML = head + `<div id="admin"></div>`;
      renderAdmin($("#admin"));
    } else {
      root.innerHTML = head + body;
      wireAccount();
      S.renderPlan?.($("#plan-root"), me);
    }
  }

  boot();
})();
