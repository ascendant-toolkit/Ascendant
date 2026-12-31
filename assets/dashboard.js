// Dashboard: the first page after signing in. Students get their own progress (whoami, loadProgress,
// my_attempts, catalog) laid out visually; teachers, tutors and admins get the teacher dashboard in teacher.js;
// signed-out visitors are sent to sign in.
(function () {
  const S = window.Site;
  const root = document.getElementById("dashboard-root");
  if (!root) return;
  const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const fmt = (d) => (d ? new Date(d).toLocaleDateString("en-GB", { day: "numeric", month: "short", year: "numeric" }) : "");
  const pct = (done, total) => (total ? Math.round((100 * done) / total) : 0);
  let catalog, $reminders;

  if (!S || !S.configured) {
    root.innerHTML = `<div class="placeholder"><h2>Accounts are not switched on yet</h2></div>`;
    return;
  }

  const ring = (p) => {
    const c = 2 * Math.PI * 34, off = c * (1 - p / 100);
    return `<svg class="ring" viewBox="0 0 80 80" width="76" height="76" aria-hidden="true">
      <circle cx="40" cy="40" r="34" class="ring-bg"/>
      <circle cx="40" cy="40" r="34" class="ring-fg" stroke-dasharray="${c.toFixed(1)}" stroke-dashoffset="${off.toFixed(1)}"/>
      <text x="40" y="45" class="ring-num">${p}%</text></svg>`;
  };

  const subjectSlugs = (subjects) => {
    const out = new Set();
    subjects.forEach((k) => catalog.courses[k]?.slugs.forEach((s) => out.add(s)));
    return out;
  };

  function chapterMap(course, done) {
    return course.groups.map((g) => `<div class="mapgroup"><h4>${esc(g.title)}</h4><div class="tiles">
      ${g.chapters.map((ch) => {
        const total = ch.slugs.length, n = ch.slugs.filter((s) => done.has(s)).length;
        const st = !total ? "empty" : n === total ? "full" : n ? "part" : "none";
        return `<a class="tile ${st}" href="${S.base}${ch.url}" title="${esc(ch.title)}${total ? ` (${n}/${total} done)` : " (nothing yet)"}">${esc(ch.label)}</a>`;
      }).join("")}</div></div>`).join("");
  }

  // Reminders from teachers: things they asked the student to take. The server drops each one once it is taken.
  function reminderCard(reminders) {
    if (!reminders.length) return "";
    const info = (r) => r.kind === "assessment"
      ? { t: catalog.artifacts[r.item]?.title, u: `${S.base}assess/?a=${encodeURIComponent(r.item)}`, w: "assessment" }
      : { t: catalog.tests?.[r.item]?.title.replace(/: topic test$/, ""), u: `${S.base}tests/?t=${encodeURIComponent(r.item)}`, w: "topic test" };
    const rows = reminders.map((r) => ({ r, i: info(r) })).filter((x) => x.i.t).map(({ r, i }) => `<li class="row" data-id="${r.id}">
      <span><b>${esc(r.teacher)}</b> asked you to take the ${i.w} <a class="lnk" href="${i.u}">${esc(i.t)}</a> <span class="hint">${fmt(r.at)}</span></span>
      <span><a class="btn" href="${i.u}">Take it</a> <button class="mini" data-dismiss="${r.id}">Dismiss</button></span></li>`).join("");
    return rows ? `<section class="card block attn" id="reminders"><h3>Reminders from your teacher</h3><ul class="plain">${rows}</ul></section>` : "";
  }

  // Homework from a teacher. Done is worked out from the student's own progress and attempts; finished homework drops off
  // a few days after its deadline.
  const DAY = 864e5, RANK = { free: 0, basic: 1, full: 2, vip: 3 };
  const dueText = (t) => {
    const a = new Date(t), b = new Date(); a.setHours(0, 0, 0, 0); b.setHours(0, 0, 0, 0);
    const d = Math.round((a - b) / DAY);
    if (d === 0) return "Due today";
    if (d === 1) return "Due tomorrow";
    if (d > 1) return d < 7 ? "Due " + new Date(t).toLocaleDateString("en-GB", { weekday: "long" }) : "Due " + fmt(t);
    return d === -1 ? "Was due yesterday" : "Was due " + fmt(t);
  };
  function homeworkCard(me, hw, done, attempts, tests) {
    const info = (it) => {
      if (it.k === "test") { const t = catalog.tests?.[it.id]; return t && { t: t.title.replace(/: topic test$/, ""), w: "Topic test", u: `${S.base}tests/?t=${encodeURIComponent(it.id)}` }; }
      const a = catalog.artifacts[it.id];
      return a && (it.k === "assessment" ? { t: a.title, w: "Assessment", u: `${S.base}assess/?a=${encodeURIComponent(it.id)}` } : { t: a.title, w: "Lesson", u: S.base + a.url });
    };
    const isDone = (it) => (it.k === "lesson" ? done.has(it.id) : it.k === "test" ? tests.some((t) => t.test === it.id) : attempts.some((a) => a.slug === it.id));
    // A lesson above the student's own plan shows as needing one (students linked to a teacher take tests free, but not every lesson).
    const ents = me.entitlements || [];
    const locked = (slug) => {
      const a = catalog.artifacts[slug];
      if (!a || !a.tier || a.tier === "free" || !ents.length) return false;
      const k = Object.keys(catalog.courses).find((c) => catalog.courses[c].slugs.includes(slug));
      return Math.max(-1, ...ents.filter((e) => e.product === k || e.product === "school-all").map((e) => RANK[e.tier] ?? -1)) < RANK[a.tier];
    };
    const rows = hw.map((h) => { const n = h.items.filter(isDone).length; return { h, n, all: n === h.items.length }; })
      .filter((r) => !r.all || new Date(r.h.due).getTime() > Date.now() - 3 * DAY)
      .sort((a, b) => a.all - b.all || a.h.due.localeCompare(b.h.due));
    if (!rows.length) return "";
    const todo = rows.filter((r) => !r.all).length;
    return `<section class="card block hw-student" id="homework"><div class="row"><h3>Homework</h3><span class="hint">${todo ? todo + " to do" : "All done"}</span></div>
      ${rows.map(({ h, n, all }) => `<article class="hw-s ${all ? "done" : new Date(h.due) < Date.now() ? "late" : ""}">
        <div class="row"><span><b>${esc(h.title)}</b> <span class="hint">from ${esc(h.teacher)}</span></span><span class="hw-due">${all ? "Done ✓" : `${dueText(h.due)} · ${n}/${h.items.length}`}</span></div>
        ${h.nudged && !all ? `<p class="hw-nudge">Reminder from your teacher, ${fmt(h.nudged)}</p>` : ""}${h.note ? `<p class="hint">${esc(h.note)}</p>` : ""}
        <ul class="plain hw-todo">${h.items.map((it) => { const i = info(it); if (!i) return ""; const d = isDone(it);
          return `<li class="${d ? "ok" : ""}"><span class="hw-box" aria-label="${d ? "Done" : "Not done"}">${d ? "✓" : ""}</span><span><span class="hint">${i.w}</span> <a class="lnk" href="${i.u}">${esc(i.t)}</a>${!d && it.k === "lesson" && locked(it.id) ? ' <span class="hint">(opens with a <a class="lnk" href="' + S.base + 'pricing/">student plan</a>)</span>' : ""}</span></li>`; }).join("")}</ul>
      </article>`).join("")}</section>`;
  }

  function joinCard(me) {
    return `<section class="card block" id="joinbox"><h3>Join a class</h3>
      ${me.school ? `<p class="hint">You are linked to <b>${esc(me.school)}</b>.${me.teacher_link ? ' <button class="mini" id="leave">Leave</button>' : ""}</p>` : ""}
      <form id="f-joincode" class="joinrow"><input name="code" placeholder="Class code" maxlength="12" autocomplete="off" required><button class="btn">Join</button></form>
      <p class="msg" hidden></p><p class="hint">Your teacher gives you the code. They see your topic tests, assessments, lesson progress and homework.</p></section>`;
  }

  function render(me, done, attempts, tests, reminders = [], hw = [], tipDays = [], ref = null) {
    const mine = me.subjects.filter((k) => catalog.courses[k]);
    const all = subjectSlugs(mine), total = all.size;
    const doneN = [...all].filter((s) => done.has(s)).length;
    const overall = pct(doneN, total);
    const weekAgo = Date.now() - 7 * 864e5;
    const week = [...done.values()].filter((d) => d && new Date(d).getTime() >= weekAgo).length;
    const scored = attempts.filter((t) => catalog.artifacts[t.slug]);
    const avg = scored.length ? Math.round(scored.reduce((s, t) => s + t.pct, 0) / scored.length) : null;
    const recent = [...done.entries()].filter(([s]) => catalog.artifacts[s]).sort((a, b) => (b[1] || "").localeCompare(a[1] || "")).slice(0, 4);
    const first = (me.name || "").trim().split(/\s+/)[0] || me.name;
    const h = new Date().getHours();
    const greet = h < 12 ? "Good morning" : h < 18 ? "Good afternoon" : "Good evening";

    const IC = {
      star: `<svg class="stat-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M12 3l2.6 5.3 5.9.9-4.3 4.1 1 5.8L12 16.9 6.8 19.1l1-5.8L3.5 9.2l5.9-.9z" stroke-linejoin="round"/></svg>`,
      check: `<svg class="stat-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M8 12l2.5 2.5L16 9" stroke-linecap="round" stroke-linejoin="round"/></svg>`,
      cal: `<svg class="stat-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><rect x="3.5" y="5" width="17" height="15" rx="2"/><path d="M3.5 9.5h17M8 3v4M16 3v4" stroke-linecap="round"/></svg>`,
    };

    const tiles = [
      `<div class="stat ring-tile">${ring(overall)}<div><b>Overall progress</b><span class="hint">${doneN} of ${total} activities</span></div></div>`,
      `<div class="stat" data-accent="green">${IC.star}<span class="statbig">${avg === null ? "–" : avg + "%"}</span><b>Average score</b><span class="hint">${scored.length ? "across " + scored.length + " assessment" + (scored.length === 1 ? "" : "s") : "no assessments yet"}</span></div>`,
      `<div class="stat" data-accent="indigo">${IC.check}<span class="statbig">${doneN}</span><b>Lessons complete</b><span class="hint">${Math.max(0, total - doneN)} still to finish</span></div>`,
      `<div class="stat" data-accent="amber">${IC.cal}<span class="statbig">${week}</span><b>Lessons this week</b><span class="hint">completed in the last 7 days</span></div>`,
    ].join("");

    const resumeCard = (k) => {
      const c = catalog.courses[k];
      const nx = c.slugs.find((s) => !done.has(s));
      const a = nx && catalog.artifacts[nx];
      return a
        ? `<section class="card block dash-resume" data-accent="${c.accent}"><div><p class="kicker">Pick up where you left off</p>
            <h3>${esc(a.title)}</h3><p class="hint">${esc(a.chapterTitle)}</p></div>
            <a class="btn" href="${S.base}${a.url}">Continue →</a></section>`
        : `<section class="card block dash-resume" data-accent="${c.accent}"><div><p class="kicker">Nice work</p>
            <h3>All caught up in ${esc(c.title)}</h3><p class="hint">You’ve finished every lesson available in this subject.</p></div>
            <a class="btn" href="${S.base}${c.url}">Review →</a></section>`;
    };
    const resume = mine.length
      ? `<div class="dash-resume-stack">${mine.map(resumeCard).join("")}</div>`
      : `<section class="card block dash-resume" data-accent="teal"><div><p class="kicker">Welcome</p>
          <h3>You're on the free plan</h3><p class="hint">Try the free lessons, join your class with a code below, or choose a plan for full courses.</p></div>
          <span><a class="btn ghost" href="${S.base}#samples">Free lessons</a> <a class="btn" href="${S.base}pricing/">See plans</a></span></section>`;

    const subjectCards = mine.map((k) => {
      const c = catalog.courses[k], t = c.slugs.length, n = c.slugs.filter((s) => done.has(s)).length;
      return `<section class="card block" data-accent="${c.accent}"><div class="row"><h3><a href="${S.base}${c.url}">${esc(c.title)}</a></h3><span class="big">${pct(n, t)}%</span></div>
        <div class="bar2"><i style="width:${pct(n, t)}%"></i></div><p class="hint">${n} of ${t} activities done.</p>${chapterMap(c, done)}</section>`;
    }).join("");

    const scoresCard = `<section class="card block"><div class="row"><h3>Assessment scores</h3>${avg === null ? "" : `<span class="big">${avg}%</span>`}</div>
      ${scored.length ? `<p class="hint">Average across your attempts. Score the pass mark or more to complete a lesson.</p>
        <div class="tablewrap"><table class="tbl"><thead><tr><th>Lesson</th><th>Score</th><th>When</th></tr></thead><tbody>
        ${scored.map((t) => `<tr><td><a class="lnk" href="${S.base}assess/?a=${encodeURIComponent(t.slug)}">${esc(catalog.artifacts[t.slug].title)}</a></td>
          <td><b class="${t.pct >= (catalog.assessed[t.slug]?.pass ?? 80) ? "ok-txt" : "no-txt"}">${t.pct}%</b></td><td class="hint">${fmt(t.at)}</td></tr>`).join("")}</tbody></table></div>`
        : `<p class="hint">Lessons with an assessment show your score and feedback here once you’ve taken one.</p>`}</section>`;

    const latestTests = [...tests].reverse().slice(0, 3);
    const testsCard = `<section class="card block"><div class="row"><h3>Topic tests</h3>${tests.length ? `<span class="big">${Math.round(tests.reduce((t, r) => t + r.pct, 0) / tests.length)}%</span>` : ""}</div>
      ${latestTests.length ? `<p class="hint">Your latest ${latestTests.length === 1 ? "score" : latestTests.length + " scores"}. Every attempt is kept.</p>
        <div class="tablewrap"><table class="tbl"><thead><tr><th>Topic</th><th>Score</th><th>When</th></tr></thead><tbody>
        ${latestTests.map((t) => `<tr><td><a class="lnk" href="${S.base}${t.test}/">${esc(t.title)}</a></td><td><b>${t.pct}%</b></td><td class="hint">${fmt(t.at)}</td></tr>`).join("")}</tbody></table></div>
        <p class="hint" style="margin-top:12px"><a class="lnk" href="${S.base}progress/">See your full test tracker and charts →</a></p>`
        : `<p class="hint">Take a topic test from the end of any chapter and your scores and progress chart appear here.</p>`}</section>`;

    const recentCard = `<section class="card block"><h3>Recently completed</h3>
      ${recent.length ? `<ul class="plain">${recent.map(([s, d]) => `<li><a class="lnk" href="${S.base}${catalog.artifacts[s].url}">${esc(catalog.artifacts[s].title)}</a> <span class="hint">${fmt(d)}</span></li>`).join("")}</ul>`
        : `<p class="hint">Finish a lesson and it shows up here.</p>`}
      <p class="hint" style="margin-top:14px"><a class="lnk" href="${S.profileUrl}">Manage your account, plan and password on your Profile →</a></p></section>`;

    root.innerHTML = `
      <section class="dash-head"><p class="kicker">Dashboard</p><h1>${greet}, ${esc(first)}</h1>
        <p class="hint">${me.school ? esc(me.school) + " · " : ""}${mine.length ? mine.map((k) => esc(catalog.courses[k].title)).join(" · ") : "No subjects yet"}</p></section>
      ${homeworkCard(me, hw, done, attempts, tests)}
      ${reminderCard(reminders)}
      ${resume}
      <div class="stat-tiles">${tiles}</div>
      ${window.Rewards ? window.Rewards.card(me, done, attempts, tests, catalog, tipDays, ref) : ""}
      ${mine.length ? `<h2 class="dash-h2">Your subjects</h2><div class="grid two">${subjectCards}</div>` : ""}
      <div class="grid two dash">${testsCard}${scoresCard}</div>
      <div class="grid two dash">${recentCard}${joinCard(me)}</div>`;
    const jf = root.querySelector("#f-joincode"), jm = root.querySelector("#joinbox .msg");
    const say = (t, ok) => { jm.textContent = t; jm.className = "msg " + (ok ? "ok" : "err"); jm.hidden = !t; };
    jf.addEventListener("submit", async (e) => {
      e.preventDefault();
      const b = jf.querySelector("button"); b.disabled = true;
      const { data, error } = await S.sb.rpc("join_class", { _code: jf.code.value });
      b.disabled = false;
      if (error) return say(error.message, false);
      say(`You joined ${data.class}.`, true);
      setTimeout(() => location.reload(), 900);
    });
    root.querySelector("#leave")?.addEventListener("click", async () => {
      if (!confirm(`Leave ${me.school}? Your teacher will no longer see your work, and you stop getting their homework.`)) return;
      const { error } = await S.sb.rpc("leave_teacher");
      if (error) return say(error.message, false);
      location.reload();
    });
    $reminders = root.querySelector("#reminders");
    $reminders?.addEventListener("click", async (e) => {
      const b = e.target.closest("[data-dismiss]");
      if (!b) return;
      b.disabled = true;
      await S.sb.rpc("dismiss_reminder", { _id: Number(b.dataset.dismiss) });
      b.closest("li").remove();
      if (!$reminders.querySelector("li")) $reminders.remove();
    });
  }

  async function boot() {
    const me = await S.whoami(true);
    if (!me) {
      if (await S.session()) {
        root.innerHTML = `<div class="placeholder"><h2>Not on the class list</h2><p>You are signed in, but this email has not been added by a teacher yet.</p></div>`;
        return;
      }
      try { sessionStorage.setItem("site.next", location.href); } catch (e) {}
      location.replace(S.profileUrl);
      root.innerHTML = `<section class="card block"><h3>Sign in to see your dashboard</h3>
        <p>Use the email and password your teacher gave you.</p><p><a class="btn" href="${S.profileUrl}">Sign in</a></p></section>`;
      return;
    }
    try { catalog = await S.catalog(); }
    catch (e) { root.innerHTML = `<div class="placeholder"><h2>Could not load</h2><p>Check your connection and refresh.</p></div>`; return; }
    // Teachers, tutors, co-teachers and admins get the teacher dashboard (assets/teacher.js).
    if (me.is_admin || me.is_teacher || me.is_school_teacher) { window.TeacherDash.run(root, me, S, catalog); return; }
    const [done, a, t, r, h, tip, ref] = await Promise.all([S.loadProgress(), S.sb.rpc("my_attempts"), S.sb.rpc("my_test_attempts"), S.sb.rpc("my_reminders"), S.sb.rpc("my_homework"),
      S.sb.from("tip_answers").select("day").eq("email", me.email), window.Referral.load()]);
    let local = [];
    try { local = JSON.parse(localStorage.getItem(`site.tip.days:${me.email}`) || "[]"); } catch (e) {}
    render(me, done, a.data || [], t.data || [], r.data || [], h.data || [], [...(tip.data || []).map((x) => x.day), ...local], ref);
  }
  boot();
})();
