// Teacher dashboard, drawn into the Dashboard page for staff. Three kinds of teacher:
//   school or tutor teacher: their own classes, students, trackers, adding students (data from the v12 RPCs)
//   admin:                   the same trackers over their IG1/IG2/AL class groups; managing students stays in the admin console
//   co-teacher:              topic tests and mark schemes only (no student data by design)
(function () {
  const K = window.TrackerKit, R = window.Roster;
  const { esc, fmt } = K;
  const pct = (done, total) => (total ? Math.round((100 * done) / total) : 0);
  const plural = (n, w) => `${n} ${w}${n === 1 ? "" : "s"}`;
  const avg = (xs) => (xs.length ? Math.round(xs.reduce((t, v) => t + v, 0) / xs.length) : null);
  const show = (v, suffix = "%") => (v === null || v === undefined ? "–" : v + suffix);
  const msg = (el, text, ok) => { el.textContent = text; el.className = "msg " + (ok ? "ok" : "err"); el.hidden = !text; };
  const DAY = 864e5;

  async function run(root, me, S, catalog) {
    const sb = S.sb, sc = me.school, school = !!me.is_school_teacher, admin = !!me.is_admin;
    const tutor = school && sc.kind === "tutor";
    const classWord = tutor ? "group" : "class", classesWord = tutor ? "Groups" : "Classes";
    // Teacher Pro: students join free, and their class decides which tests they can take (can_assess, schema v16).
    const freeSeats = school && sc.student_tier === "free";
    const classRule = (subject) => subject
      ? `Students in this ${classWord} can take topic tests and assessments for <b>${esc(catalog.courses[subject]?.title || subject)}</b> only.`
      : `Students in this ${classWord} can take topic tests and assessments for <b>every course on your plan</b>. Choose a subject to limit them.`;
    const $ = (sel, el = root) => el.querySelector(sel);
    // Syllabus number of a topic test from its id ("a-econ/as/s2-3" -> "2.3", "ig-cs/ch-04" -> "4"), and an order that follows it.
    const testNo = (id) => { const m = id.match(/\/s(\d+)-(\d+)$/), c = id.match(/\/ch-(\d+)$/); return m ? `${+m[1]}.${+m[2]}` : c ? String(+c[1]) : ""; };
    const byTestNo = (a, b) => testNo(a).localeCompare(testNo(b), undefined, { numeric: true });
    const testName = (id) => { const n = testNo(id), t = catalog.tests[id].title.replace(/: topic test$/, ""); return n ? `${n} ${t}` : t; };
    const hasData = school || admin;           // co-teachers get tests and mark schemes only
    const courseKeys = me.subjects.filter((k) => catalog.courses[k]);
    let st = { students: [], classes: [], progress: new Map(), assess: [], tests: [], taught: new Map(), sent: [], hw: [], schemaMissing: false, hwMissing: false, stale: new Set() };
    let q = "";                                // student filter text
    let cf = "";                               // class or subject filter: "c:<class id>" or "s:<subject>"

    // ---------- data ----------
    async function load() {
      if (school) {
        const [d, c, t, stale] = await Promise.all([sb.rpc("school_dashboard"), sb.rpc("teacher_classes"), sb.rpc("school_test_attempts"),
          sb.rpc("school_stale_passwords")]);  // no data until schema v19 is applied: the label just does not show
        if (d.error) throw d.error;
        st.schemaMissing = !!(c.error || t.error);
        st.students = d.data.students.map((p) => ({ ...p, subs: R.schoolSubs(sc, p).filter((k) => catalog.courses[k]) }));
        st.assess = d.data.attempts;
        st.progress = new Map();
        d.data.progress.forEach((r) => { if (!st.progress.has(r.email)) st.progress.set(r.email, new Map()); st.progress.get(r.email).set(r.slug, r.done_at); });
        st.classes = c.data || [];
        st.tests = t.data || [];
        st.stale = new Set(stale.data || []);
      } else if (admin) {
        const [p, prog, att, tests, schools, ords] = await Promise.all([sb.from("profiles").select("*").order("name"), sb.rpc("admin_progress"), sb.rpc("admin_attempts"),
          sb.rpc("admin_test_attempts"), sb.from("schools").select("*"), sb.from("admin_teach_order").select("*")]);
        if (p.error) throw p.error;
        const lic = new Map((schools.data || []).map((x) => [x.id, x]));
        st.students = p.data.map((x) => {
          const l = x.school_id && lic.get(x.school_id);
          const subs = [...new Set([...(x.subjects || []), ...(l && R.isLive(l) ? R.schoolSubs(l, x) : [])])].filter((k) => catalog.courses[k]);
          return { ...x, subs };
        });
        st.progress = new Map();
        (prog.data || []).forEach((r) => { if (!st.progress.has(r.email)) st.progress.set(r.email, new Map()); st.progress.get(r.email).set(r.slug, r.done_at); });
        st.assess = (att.data || []).filter((a) => !a.reset_at);
        st.tests = [...(tests.data || [])].reverse().map((r) => ({ ...r, course: r.test.split("/")[0] }));
        const adminOrd = new Map((ords.data || []).map((r) => [r.group_id, r.teach_order]));
        st.classes = S.adminGroups.map((g) => ({ ...g, order: adminOrd.get(g.id) || null, members: st.students.filter((x) => (x.classes || []).includes(g.id)).map((x) => x.email) })).filter((g) => g.members.length);
      }
    }

    async function loadHomework() {
      if (!hasData) return;
      const r = await sb.rpc("teacher_homework");
      st.hwMissing = !!r.error;
      st.hw = (r.data || []).map((h) => ({ ...h, class: h.class == null ? null : String(h.class), items: h.items || [], students: h.students || [] }));
    }

    async function loadTaught() {
      st.taught = new Map();
      if (hasData) { const r = await sb.rpc("my_sent_reminders"); st.sent = r.error ? [] : r.data || []; }
      if (!st.classes.length) return;
      const { data } = await sb.rpc("my_taught");
      (data || []).forEach((r) => { if (!st.taught.has(r.class)) st.taught.set(r.class, new Map()); st.taught.get(r.class).set(r.slug, r.at); });
    }
    const taughtOf = (c) => st.taught.get(String(c.id)) || new Map();

    // ---------- small calculators ----------
    const byEmail = (email) => st.students.find((s) => s.email === email);
    const doneOf = (email) => st.progress.get(email) || new Map();
    const slugsOf = (p, subject) => {
      const out = new Set();
      (subject ? [subject] : p.subs).forEach((k) => catalog.courses[k]?.slugs.forEach((s) => out.add(s)));
      return out;
    };
    const lessonPct = (p, subject) => { const all = slugsOf(p, subject), d = doneOf(p.email); return pct([...all].filter((s) => d.has(s)).length, all.size); };
    const testsOf = (emails) => { const set = new Set(emails); return st.tests.filter((t) => set.has(t.email)); };
    const lastTest = (email) => { const r = st.tests.filter((t) => t.email === email); return r.length ? r[r.length - 1] : null; };
    const activeLabel = (p) => (p.signed_up_at || p.last_seen ? (p.last_seen ? "Active " + fmt(p.last_seen) : "Signed up") : "Not signed up");

    // ---------- shared pieces ----------
    const greet = () => { const h = new Date().getHours(); return h < 12 ? "Good morning" : h < 18 ? "Good afternoon" : "Good evening"; };
    const first = (me.name || "").trim().split(/\s+/)[0] || me.name;
    const tile = (accent, big, label, hint) => `<div class="stat" data-accent="${accent}"><span class="statbig">${big}</span><b>${label}</b><span class="hint">${hint}</span></div>`;

    function alerts() {
      const a = [];
      if (school) {
        const resets = st.students.filter((p) => p.reset_requested_at);
        if (!R.isLive(sc)) a.push(`<b>Your licence has ended.</b> Students cannot open lessons until it is renewed. Their progress is kept. <a class="lnk" href="${S.base}profile/#plan">See your plan</a>`);
        else if (sc.student_tier !== "free" && sc.expires_at && new Date(sc.expires_at) - Date.now() < 30 * DAY) a.push(`<b>Your licence ends ${fmt(sc.expires_at)}.</b> <a class="lnk" href="${S.base}profile/#plan">Renewal options</a>`);
        if (resets.length) a.push(`<b>${plural(resets.length, "student")}</b> asked for a password reset: ${resets.map((p) => `<a class="lnk" href="#students">${esc(p.name)}</a>`).join(", ")}.`);
        const unsigned = st.students.filter((p) => !p.signed_up_at).length;
        if (unsigned) a.push(`${plural(unsigned, "student")} ${unsigned === 1 ? "has" : "have"} not signed in yet. Their logins are on the Students tab.`);
      }
      if (st.hwMissing && !st.schemaMissing) a.push(`<b>Homework and join codes need a database update.</b> Run the latest <code>supabase/schema.sql</code> in the Supabase SQL Editor.`);
      if (st.schemaMissing) a.push(`<b>Classes and test results need a database update.</b> Run the latest <code>supabase/schema.sql</code> in the Supabase SQL Editor.`);
      return a.length ? `<section class="card block attn"><ul class="plain">${a.map((x) => `<li>${x}</li>`).join("")}</ul></section>` : "";
    }

    function header(active) {
      const tabs = [];
      if (hasData) tabs.push(["home", "Today"], ["classes", classesWord], ["students", tutor ? `Students (${st.students.length})` : "Students"], ["homework", "Homework"]);
      if (school) tabs.push(["add", "Add students"]);
      tabs.push(["tests", "Tests & mark schemes"]);
      const week = Date.now() - 7 * DAY, monthAvg = avg(st.tests.filter((t) => new Date(t.at) > Date.now() - 30 * DAY).map((t) => t.pct));
      const tiles = hasData ? `<div class="stat-tiles">
        ${tile("teal", st.students.length, "Students", school ? esc(R.seatText(catalog, sc, st.students)) : "on the roster")}
        ${tile("indigo", st.classes.length, classesWord, st.classes.length ? "tap one to see its tracker" : "none yet")}
        ${tile("green", st.students.filter((p) => p.last_seen && new Date(p.last_seen).getTime() >= week).length, "Active this week", "signed in within 7 days")}
        ${tile("amber", show(monthAvg), "Topic test average", "last 30 days")}</div>` : "";
      return `<section class="dash-head"><p class="kicker">${admin ? "Teacher dashboard" : tutor ? "Tutor dashboard" : school ? "Teacher dashboard" : "Teaching resources"}</p><h1>${greet()}, ${esc(first)}</h1>
        <p class="hint">${school ? esc(sc.name) + " · " + esc(R.licenceLine(catalog, sc, st.students)) : courseKeys.map((k) => esc(catalog.courses[k].title)).join(" · ")}</p>
        ${admin ? `<p class="hint"><a class="lnk" href="${S.profileUrl}">Admin console: add students, passwords, schools, approvals →</a></p>` : ""}
        ${school ? `<p class="hint"><a class="lnk" href="${S.base}profile/#plan">Your plan and licence →</a></p>` : ""}</section>
        ${alerts()}${tiles}
        ${tabs.length > 1 ? `<div class="tabs dtabs" role="tablist">${tabs.map(([k, l]) => `<button role="tab" data-tab="${k}" class="${k === active ? "on" : ""}">${l}</button>`).join("")}</div>` : ""}`;
    }

    // ---------- classes ----------
    // What a class has been taught: ticks from the lesson pages, against the lessons in the class's subject.
    // Units of a course: a syllabus topic or unit number (A Level, IGCSE Economics) or a whole chapter (IGCSE Computer Science).
    function courseUnits(key) {
      const course = catalog.courses[key], units = new Map();
      course.groups.forEach((g) => g.chapters.forEach((ch) => {
        const n = parseInt(ch.label, 10), id = Number.isNaN(n) ? String(ch.label) : String(n);
        if (!units.has(id)) units.set(id, { id, chapters: [], group: g.title });
        units.get(id).chapters.push(ch);
      }));
      // Roman-numbered sections (exam technique, skills clinic) are not syllabus units: they follow the numbered ones.
      const isNum = (u) => /^\d+$/.test(u.id);
      const list = [...units.values()];
      return [...list.filter(isNum), ...list.filter((u) => !isNum(u))].map((u) => ({
        ...u,
        title: !isNum(u) ? `Exam section ${u.id}` : key === "ig-cs" ? `Chapter ${u.id}` : key === "ig-econ" ? u.group.replace(/:.*$/, "") : `Unit ${u.id}`,
        sub: key === "ig-econ" && isNum(u) ? u.group.replace(/^[^:]*:\s*/, "") : u.chapters.map((ch) => ch.title).join(" · "),
      }));
    }
    // The class's units in the order its teacher chose; any not mentioned follow in syllabus order.
    function orderedUnits(c, ord = c.order) {
      const units = courseUnits(c.subject), pos = new Map((ord || []).map((id, i) => [String(id), i]));
      const key = (u) => (pos.has(u.id) ? pos.get(u.id) : 1e6 + units.indexOf(u));
      return [...units].sort((a, b) => key(a) - key(b));
    }
    // Every lesson of the subject in teaching order: unit by unit, syllabus order inside a unit, lessons outside any unit last.
    function teachSeq(c) {
      const course = catalog.courses[c.subject], seen = new Set(), seq = [];
      orderedUnits(c).forEach((u) => {
        const own = new Set(u.chapters.flatMap((ch) => ch.slugs || []));
        course.slugs.forEach((s) => { if (own.has(s) && !seen.has(s)) { seen.add(s); seq.push(s); } });
      });
      course.slugs.forEach((s) => { if (!seen.has(s)) seq.push(s); });
      return seq;
    }

    function coverage(c) {
      if (!c.subject || !catalog.courses[c.subject]) return null;
      const course = catalog.courses[c.subject], t = taughtOf(c), n = course.slugs.filter((s) => t.has(s)).length;
      const next = teachSeq(c).find((s) => !t.has(s));
      const recent = [...t.entries()].filter(([s]) => catalog.artifacts[s]).sort((a, b) => (b[1] || "").localeCompare(a[1] || "")).slice(0, 5);
      return { course, t, n, total: course.slugs.length, pct: pct(n, course.slugs.length), next, recent };
    }

    function classCard(c) {
      const members = c.members.map(byEmail).filter(Boolean);
      const lp = avg(members.map((p) => lessonPct(p, c.subject))), tavg = avg(testsOf(c.members).map((t) => t.pct));
      const cov = coverage(c);
      const acc = c.subject ? catalog.courses[c.subject]?.accent : "teal";
      return `<article class="card" data-accent="${acc}"><span class="tag">${c.subject ? esc(R.shortTitle(catalog, c.subject)) : "Mixed"}</span>
        <a class="t" href="#class=${c.id}">${esc(c.name)}</a>
        <span class="sub">${plural(members.length, "student")} · taught ${cov ? cov.pct + "%" : "–"} · student lessons ${show(lp)} · test average ${show(tavg)}</span>
        <span class="foot"><a class="go" href="#class=${c.id}">Open tracker →</a></span></article>`;
    }

    function accessNote() {
      if (!freeSeats) return "";
      const placed = new Set(st.classes.flatMap((c) => c.members));
      const loose = st.students.filter((p) => !placed.has(p.email)).length;
      return `<section class="card block note"><b>What your students can open</b>
        <p>Each student can take topic tests and assessments for the courses of the ${classesWord.toLowerCase()} they are in. A ${classWord} set to “Mixed or not set” opens every course on your plan.
        A student in no ${classWord} can take none. Homework you set always opens. Lessons need the student's own plan.</p>
        ${loose ? `<p><b>${plural(loose, "student")} ${loose === 1 ? "is" : "are"} in no ${classWord}</b> and cannot take tests yet.</p>` : ""}</section>`;
    }

    function viewClasses() {
      root.innerHTML = header("classes") + accessNote() + (st.classes.length
        ? `<div class="grid arts">${st.classes.map(classCard).join("")}</div>`
        : `<section class="card block"><h3>No ${classesWord.toLowerCase()} yet</h3><p class="hint">${admin
            ? "Classes come from the groups you tick on each student in the admin console (IG1, IG2, AL)."
            : tutor ? "A group is a few students you track together, for example a Tuesday session. You can also open any student on their own from the Students tab."
              : "Make a class for each teaching group, add its students, and you get a tracker for the whole class: who has finished lessons, topic test scores and trends."}</p></section>`)
        + (school ? `<p><button class="btn" id="newclass">New ${classWord}</button></p>` : "")
        + `<dialog id="dlg" class="wide"><form method="dialog" id="f-dlg"></form></dialog>`;
      $("#newclass")?.addEventListener("click", () => classEditor(null));
    }

    function classEditor(c) {
      const f = $("#f-dlg"), picked = new Set(c ? c.members : []);
      f.innerHTML = `<div class="row"><h3>${c ? "Edit" : "New"} ${classWord}</h3><button class="btn ghost" value="close" formnovalidate>Close</button></div>
        <label>Name<input name="name" required maxlength="60" value="${esc(c ? c.name : "")}" placeholder="${tutor ? "Tuesday after-school" : "Year 12 Economics"}"></label>
        <label>Subject <span class="hint">${freeSeats ? "(sets which tests your students can take)" : "(optional: used for lesson progress)"}</span><select name="subject"><option value="">Mixed or not set</option>
          ${sc.products.filter((k) => catalog.courses[k]).map((k) => `<option value="${k}" ${c && c.subject === k ? "selected" : ""}>${esc(catalog.courses[k].title)}</option>`).join("")}</select></label>
        ${freeSeats ? '<p class="note" id="classrule" role="status"></p>' : ""}
        <p class="hint" style="margin-top:12px">Students</p>
        ${st.students.length ? `<div class="chks pickstu">${st.students.map((p) => `<label class="chk"><input type="checkbox" value="${esc(p.email)}" ${picked.has(p.email) ? "checked" : ""}> ${esc(p.name)}</label>`).join("")}</div>`
          : `<p class="hint">Add students first, then put them in a ${classWord}.</p>`}
        <p class="msg err" hidden></p><p><button class="btn" value="save">Save</button></p>`;
      if (freeSeats) {
        const note = () => { $("#classrule", f).innerHTML = classRule(f.elements.subject.value); };
        f.elements.subject.addEventListener("change", note);
        note();
      }
      $("#dlg").showModal();
      f.onsubmit = async (ev) => {
        if (ev.submitter?.value !== "save") return;
        ev.preventDefault();
        const m = $(".msg", f), members = [...f.querySelectorAll(".pickstu input:checked")].map((x) => x.value);
        const { data, error } = await sb.rpc("teacher_save_class", { _id: c ? c.id : null, _name: f.elements.name.value, _subject: f.elements.subject.value || null, _members: members });
        if (error) return msg(m, error.message, false);
        $("#dlg").close();
        await refresh();
        location.hash = "class=" + data;
      };
    }

    // ---------- reminders ----------
    // Pick an assessment or topic test; students in `emails` who have not taken it are listed with a Remind button.
    // A reminder shows on the student's own dashboard until they take it. The server allows one per student and item a day.
    const dayAgo = () => Date.now() - DAY;
    function remindCard(emails, subjects) {
      const groups = subjects.filter((k) => catalog.courses[k]).map((k) => {
        const course = catalog.courses[k];
        const as = Object.keys(catalog.assessed || {}).filter((x) => course.slugs.includes(x) && catalog.artifacts[x]);
        const ts = Object.keys(catalog.tests || {}).filter((id) => id.split("/")[0] === k).sort(byTestNo);
        return `${as.length ? `<optgroup label="${esc(course.title)}: assessments">${as.map((x) => `<option value="a:${esc(x)}">${esc(catalog.artifacts[x].title)}</option>`).join("")}</optgroup>` : ""}
          ${ts.length ? `<optgroup label="${esc(course.title)}: topic tests">${ts.map((id) => `<option value="t:${esc(id)}">${esc(testName(id))}</option>`).join("")}</optgroup>` : ""}`;
      }).join("");
      return `<section class="card block remind" data-emails="${esc(emails.join(","))}"><h3>Send a reminder</h3>
        <p class="hint">Choose an assessment or topic test. Anyone who has not taken it is listed. A reminder appears on their dashboard until they take it.</p>
        <label class="hint">Assessment or test<select class="rem-item"><option value="">Choose one…</option>${groups}</select></label><div class="rem-list"></div></section>`;
    }

    function wireRemind() {
      const card = $(".remind");
      if (!card) return;
      const emails = card.dataset.emails.split(",").filter(Boolean), sel = $(".rem-item", card), list = $(".rem-list", card);
      const draw = () => {
        if (!sel.value) { list.innerHTML = ""; return; }
        const kind = sel.value[0] === "a" ? "assessment" : "test", item = sel.value.slice(2);
        const taken = (e) => (kind === "assessment" ? st.assess.some((a) => a.email === e && a.slug === item) : st.tests.some((t) => t.email === e && t.test === item));
        const pending = emails.filter((e) => byEmail(e) && !taken(e));
        const last = (e) => st.sent.find((r) => r.email === e && r.kind === kind && r.item === item);
        const fresh = (e) => { const r = last(e); return r && new Date(r.at).getTime() > dayAgo(); };
        const todo = pending.filter((e) => !fresh(e));
        list.innerHTML = !pending.length ? `<p class="hint">Everyone has taken this. Nothing to send.</p>`
          : `<div class="row" style="margin-top:12px"><span class="hint">${pending.length} of ${emails.length} not taken yet</span>${todo.length > 1 ? `<button class="mini ok" data-all="1">Remind all (${todo.length})</button>` : ""}</div>
            <div class="tablewrap"><table class="tbl"><tbody>${pending.map((e) => {
              const r = last(e), p = byEmail(e);
              return `<tr data-e="${esc(e)}"><td><b>${esc(p.name)}</b></td><td class="hint">${r ? "Reminded " + fmt(r.at) : "Not reminded yet"}</td>
                <td class="acts">${fresh(e) ? '<span class="hint">Reminded today</span>' : '<button class="mini ok" data-one="1">Remind</button>'}</td></tr>`;
            }).join("")}</tbody></table></div><p class="msg" hidden></p>`;
        const send = async (who) => {
          const m = $(".msg", list), { data, error } = await sb.rpc("send_reminders", { _emails: who, _kind: kind, _item: item });
          if (error) { if (m) msg(m, error.message, false); return; }
          const now = new Date().toISOString();
          who.forEach((e) => { st.sent = st.sent.filter((r) => !(r.email === e && r.kind === kind && r.item === item)); st.sent.push({ email: e, kind, item, at: now }); });
          draw();
          const m2 = $(".msg", list);
          if (m2) msg(m2, data ? `Reminder sent to ${plural(data, "student")}.` : "No new reminders were needed.", true);
        };
        list.querySelector("[data-all]")?.addEventListener("click", (ev) => { ev.target.disabled = true; send(todo); });
        list.querySelectorAll("[data-one]").forEach((b) => b.addEventListener("click", () => { b.disabled = true; send([b.closest("tr").dataset.e]); }));
      };
      sel.addEventListener("change", draw);
    }

    function coverageCard(c) {
      const cv = coverage(c);
      if (!cv) return `<section class="card block"><h3>What you have taught</h3><p class="hint">${school ? `Set a subject on this ${classWord} (Edit ${classWord}) to track what you have taught it.` : "No subject for this class."}</p></section>`;
      const nx = cv.next && catalog.artifacts[cv.next];
      return `<section class="card block" data-accent="${cv.course.accent}"><div class="row"><h3>What you have taught</h3><span class="big">${cv.pct}%</span></div>
        <div class="bar2"><i style="width:${cv.pct}%"></i></div><p class="hint">${cv.n} of ${cv.total} lessons in ${esc(cv.course.title)}. Tick "Mark taught" on a lesson page and choose this ${classWord}.</p>
        ${K.chapterMap(cv.course, cv.t, S.base, c.order)}
        ${nx ? `<p style="margin-top:14px"><b>Next lesson:</b> <a class="lnk" href="${S.base}${nx.url}">${esc(nx.title)}</a> <span class="hint">${esc(nx.chapterTitle)}</span></p>` : '<p class="hint" style="margin-top:14px">Every lesson in this subject is marked taught.</p>'}
        ${cv.recent.length ? `<p class="hint" style="margin-top:10px">Recently taught: ${cv.recent.map(([s, d]) => `<a class="lnk" href="${S.base}${catalog.artifacts[s].url}">${esc(catalog.artifacts[s].title)}</a> <span class="hint">${fmt(d)}</span>`).join(" · ")}</p>` : ""}</section>`;
    }

    // Teachers choose which unit a group starts with, and what follows; "Next lesson" and "Next to teach" follow it.
    let ordOpen = false, ordDraft = null, ordDraftFor = null;   // a draft stays unsaved until the teacher confirms it
    const draftOf = (c) => (ordDraftFor === c.id && ordDraft ? ordDraft : null);
    function orderCard(c) {
      if (!(school || admin) || !c.subject || !catalog.courses[c.subject]) return "";
      const draft = draftOf(c), ord = draft || c.order || [], units = orderedUnits(c, ord);
      const changed = !!draft && JSON.stringify(draft) !== JSON.stringify(c.order || []);
      return `<details class="card block tsub" id="teach-order" ${ordOpen ? "open" : ""}><summary><b>Teaching order</b> <span class="hint">${changed ? "changes not confirmed" : ord.length ? "your order" : "syllabus order"}</span></summary>
        <p class="hint">Move a unit up to teach it earlier, then confirm. "Next lesson" and the lesson map above follow the confirmed order, one unit at a time, with the lessons inside a unit in syllabus order.</p>
        <ol class="ordl">${units.map((u, i) => `<li data-u="${esc(u.id)}"><span><b>${esc(u.title)}</b> <span class="hint">${esc(u.sub)}</span></span>
          <span class="ordbtn"><button class="mini" data-mv="first" ${i ? "" : "disabled"}>Teach first</button><button class="mini" data-mv="up" aria-label="Move up" ${i ? "" : "disabled"}>↑</button><button class="mini" data-mv="down" aria-label="Move down" ${i < units.length - 1 ? "" : "disabled"}>↓</button></span></li>`).join("")}</ol>
        <p class="ordact"><button class="btn" id="ord-ok" ${changed ? "" : "disabled"}>Confirm order</button> <button class="mini" id="ord-cancel" ${changed ? "" : "disabled"}>Cancel changes</button>
          <button class="mini" id="ord-reset" ${ord.length ? "" : "disabled"}>Back to syllabus order</button> <span class="msg" id="ord-msg" hidden></span></p></details>`;
    }
    function wireOrder(c) {
      const box = $("#teach-order");
      if (!box) return;
      box.addEventListener("toggle", () => { ordOpen = box.open; });
      const stage = (ids) => { ordDraft = ids; ordDraftFor = c.id; ordOpen = true; viewClass(c.id); };
      box.querySelectorAll("[data-mv]").forEach((b) => b.addEventListener("click", () => {
        const ids = orderedUnits(c, draftOf(c) || c.order).map((u) => u.id), id = b.closest("li").dataset.u, i = ids.indexOf(id);
        ids.splice(i, 1);
        ids.splice(b.dataset.mv === "first" ? 0 : b.dataset.mv === "up" ? Math.max(0, i - 1) : i + 1, 0, id);
        stage(ids);
      }));
      $("#ord-reset", box)?.addEventListener("click", () => stage([]));
      $("#ord-cancel", box)?.addEventListener("click", () => { ordDraft = null; ordOpen = true; viewClass(c.id); });
      $("#ord-ok", box)?.addEventListener("click", async () => {
        const m = $("#ord-msg"), ids = draftOf(c) || [];
        const { error } = admin
          ? await sb.from("admin_teach_order").upsert({ group_id: c.id, teach_order: ids.length ? ids : null })
          : await sb.rpc("teacher_set_order", { _id: c.id, _order: ids });
        if (error) return msg(m, /teacher_set_order|admin_teach_order|schema cache/.test(error.message) ? "The database needs its latest update before the order can be saved." : error.message, false);
        c.order = ids; ordDraft = null; ordOpen = true; viewClass(c.id);
      });
    }

    function viewClass(id) {
      const c = st.classes.find((x) => String(x.id) === String(id));
      if (!c) { location.hash = "classes"; return; }
      const members = c.members.map(byEmail).filter(Boolean), tl = testsOf(c.members);
      const taken = new Set(tl.map((t) => t.email)).size;
      const topics = new Map();
      tl.forEach((t) => { if (!topics.has(t.test)) topics.set(t.test, { title: t.title, by: new Map() }); topics.get(t.test).by.set(t.email, t); });
      const topicRows = [...topics.entries()].map(([test, o]) => {
        const rs = tl.filter((t) => t.test === test), bests = [...o.by.keys()].map((e) => Math.max(...rs.filter((r) => r.email === e).map((r) => r.pct)));
        return `<tr><td><a class="lnk" href="${S.base}${test}/">${esc(o.title)}</a></td><td>${o.by.size} of ${members.length}</td><td>${avg(bests)}%</td><td>${Math.min(...bests)}%</td><td>${rs.length}</td></tr>`;
      }).join("");
      const rows = members.map((p) => {
        const mine = tl.filter((t) => t.email === p.email), lt = mine[mine.length - 1];
        return `<tr><td><a class="lnk" href="#student=${encodeURIComponent(p.email)}"><b>${esc(p.name)}</b></a></td><td>${lessonPct(p, c.subject)}%</td>
          <td>${new Set(mine.map((t) => t.test)).size}</td><td>${lt ? `<b>${lt.pct}%</b>` : "–"}</td><td>${show(avg(mine.map((t) => t.pct)))}</td>
          <td class="hint">${p.last_seen ? fmt(p.last_seen) : "–"}</td></tr>`;
      }).join("");
      root.innerHTML = `<p class="hint"><a class="lnk" href="#classes">← ${classesWord}</a></p>
        <section class="dash-head"><p class="kicker">${tutor ? "Group" : "Class"} tracker</p><h1>${esc(c.name)}</h1>
          <p class="hint">${c.subject ? esc(catalog.courses[c.subject].title) + " · " : ""}${plural(members.length, "student")}</p>
          ${school ? `<p><button class="mini" id="editclass">Edit ${classWord}</button> <button class="mini danger" id="delclass">Delete ${classWord}</button></p>` : ""}</section>
        <div class="stat-tiles">
          ${tile("teal", show(avg(members.map((p) => lessonPct(p, c.subject)))), "Lesson progress", "average across the " + classWord)}
          ${tile("indigo", `${taken}/${members.length}`, "Taken a topic test", "students with at least one")}
          ${tile("green", show(avg(tl.map((t) => t.pct))), "Test average", plural(tl.length, "attempt") + " in all")}
          ${tile("amber", show(tl.length ? Math.max(...tl.map((t) => t.pct)) : null), "Best score", "highest attempt")}</div>
        ${codeCard(c)}
        ${coverageCard(c)}
        ${orderCard(c)}
        ${st.hwMissing ? "" : `<section class="card block"><div class="row"><h3>Homework</h3><button class="mini ok" id="classhw">Set homework</button></div>
          ${hwListFor(st.hw.filter((h) => h.class === String(c.id)).sort((a, b) => b.due.localeCompare(a.due)).slice(0, 6), `No homework set for this ${classWord} yet.`)}</section>`}
        ${remindCard(c.members, c.subject ? [c.subject] : courseKeys)}
        <section class="card block"><h3>Test scores over time</h3><p class="hint">One point per week per subject: the average of every attempt that week. Hover a dot for the detail.</p>
          ${tl.length ? K.chart(K.weekly(tl), catalog, "Class topic test average by week") : '<p class="hint">No topic test attempts from this ' + classWord + " yet.</p>"}</section>
        <section class="card block"><h3>Students</h3>${members.length ? `<div class="tablewrap"><table class="tbl"><thead><tr><th>Student</th><th>Lessons</th><th>Topics tested</th><th>Latest test</th><th>Test average</th><th>Last active</th></tr></thead><tbody>${rows}</tbody></table></div>
          <p class="hint">Select a name for that student's full tracker.</p>` : `<p class="hint">No students in this ${classWord} yet.</p>`}</section>
        ${topicRows ? `<section class="card block"><h3>Topic by topic</h3><p class="hint">Where the ${classWord} is strong and where it is not. Each student counts once, at their best score on the topic.</p>
          <div class="tablewrap"><table class="tbl"><thead><tr><th>Topic</th><th>Taken by</th><th>Average best</th><th>Lowest best</th><th>Attempts</th></tr></thead><tbody>${topicRows}</tbody></table></div></section>` : ""}
        <dialog id="dlg" class="wide"><form method="dialog" id="f-dlg"></form></dialog>`;
      wireRemind();
      wireCode(c);
      wireOrder(c);
      $("#classhw")?.addEventListener("click", () => hwEditor(null, c.id));
      $("#editclass")?.addEventListener("click", () => classEditor(c));
      $("#delclass")?.addEventListener("click", async () => {
        if (!confirm(`Delete the ${classWord} "${c.name}"? The students and their progress are not affected.`)) return;
        const { error } = await sb.rpc("teacher_delete_class", { _id: c.id });
        if (error) return alert(error.message);
        await refresh(); location.hash = "classes";
      });
    }

    // ---------- one student ----------
    function viewStudent(email) {
      const p = byEmail(email);
      if (!p) { location.hash = "students"; return; }
      const mine = st.tests.filter((t) => t.email === email), d = doneOf(email);
      const inClasses = st.classes.filter((c) => c.members.includes(email));
      const asses = st.assess.filter((a) => a.email === email && catalog.artifacts[a.slug]);
      const subjectBlocks = p.subs.map((k) => {
        const c = catalog.courses[k], n = c.slugs.filter((s) => d.has(s)).length;
        return `<section class="card block" data-accent="${c.accent}"><div class="row"><h3><a href="${S.base}${c.url}">${esc(c.title)}</a></h3><span class="big">${pct(n, c.slugs.length)}%</span></div>
          <div class="bar2"><i style="width:${pct(n, c.slugs.length)}%"></i></div><p class="hint">${n} of ${c.slugs.length} activities done.</p>${K.chapterMap(c, d, S.base)}</section>`;
      }).join("");
      const lt = mine[mine.length - 1];
      root.innerHTML = `<p class="hint"><a class="lnk" href="#students">← Students</a></p>
        <section class="dash-head"><p class="kicker">${tutor ? "Student tracker" : "Student"}</p><h1>${esc(p.name)}</h1>
          <p class="hint">${esc(p.email)}${p.email2 ? " · " + esc(p.email2) : ""} · ${esc(activeLabel(p))}</p>
          ${inClasses.length ? `<p class="hint">${inClasses.map((c) => `<a class="pill soft" href="#class=${c.id}">${esc(c.name)}</a>`).join(" ")}</p>` : ""}</section>
        <div class="stat-tiles">
          ${tile("teal", show(p.subs.length ? lessonPct(p) : null), "Lesson progress", p.subs.map((k) => esc(R.shortTitle(catalog, k))).join(", ") || "no subjects")}
          ${tile("indigo", new Set(mine.map((t) => t.test)).size, "Topics tested", plural(mine.length, "attempt"))}
          ${tile("green", show(avg(mine.map((t) => t.pct))), "Test average", lt ? "latest " + lt.pct + "%" : "no attempts yet")}
          ${tile("amber", show(mine.length ? Math.max(...mine.map((t) => t.pct)) : null), "Best score", "highest attempt")}</div>
        <section class="card block"><h3>Topic test scores over time</h3><p class="hint">Every attempt is kept. Hover a dot for the detail.</p>
          ${mine.length ? K.chart(mine, catalog, "Topic test scores over time") : '<p class="hint">No topic tests taken yet.</p>'}</section>
        ${mine.length ? `<section class="card block"><h3>By topic</h3><p class="hint">First attempt against best and latest, to show improvement.</p>
          <div class="tablewrap"><table class="tbl"><thead><tr><th>Topic</th><th>Attempts</th><th>First</th><th>Best</th><th>Latest</th><th>Change</th></tr></thead><tbody>${K.byTopic(mine, (t) => S.base + t + "/")}</tbody></table></div></section>
          <section class="card block"><h3>All attempts</h3><div class="tablewrap"><table class="tbl"><thead><tr><th>Topic</th><th>Score</th><th>Multiple choice</th><th>Written</th><th>When</th></tr></thead><tbody>
          ${[...mine].reverse().map((r) => `<tr><td>${esc(r.title)}</td><td><b>${r.pct}%</b> <span class="hint">${r.score}/${r.max}</span></td><td>${r.mcq ?? "–"}${r.mcq_max ? "/" + r.mcq_max : ""}</td><td>${r.written ?? "–"}${r.written_max ? "/" + r.written_max : ""}</td><td class="hint">${fmt(r.at)}</td></tr>`).join("")}</tbody></table></div></section>` : ""}
        ${asses.length ? `<section class="card block"><h3>Lesson assessments</h3><div class="tablewrap"><table class="tbl"><thead><tr><th>Lesson</th><th>Score</th><th>When</th></tr></thead><tbody>
          ${asses.map((a) => `<tr><td>${esc(catalog.artifacts[a.slug].title)}</td><td><b class="${a.pct >= (catalog.assessed[a.slug]?.pass ?? 80) ? "ok-txt" : "no-txt"}">${a.pct}%</b></td><td class="hint">${fmt(a.at)}</td></tr>`).join("")}</tbody></table></div></section>` : ""}
        ${(() => { const mineHw = st.hw.map((h) => ({ h, s: h.students.find((x) => x.email === email) })).filter((x) => x.s);
          return mineHw.length ? `<section class="card block"><h3>Homework</h3><div class="tablewrap"><table class="tbl"><thead><tr><th>Homework</th><th>Deadline</th><th>Done</th><th>Status</th></tr></thead><tbody>
            ${mineHw.map(({ h, s }) => { const x = hwState(h, s); return `<tr><td><a class="lnk" href="#hw=${h.id}">${esc(h.title)}</a></td><td class="hint">${fmt(s.due || h.due)}${s.due ? " (own)" : ""}</td><td>${x.n}/${h.items.length}</td><td>${statePill(x.state)}</td></tr>`; }).join("")}</tbody></table></div></section>` : ""; })()}
        ${remindCard([p.email], p.subs)}
        <h2 class="dash-h2" style="margin-top:28px">Lesson progress</h2>${subjectBlocks || '<p class="hint">No subjects on this student yet.</p>'}`;
      wireRemind();
    }

    // ---------- students ----------
    function viewStudents() {
      const needle = q.trim().toLowerCase();
      // Filter options fill themselves from the data: every class that has students, and each subject more than one student takes.
      const subjCount = {};
      st.students.forEach((p) => p.subs.forEach((k) => { subjCount[k] = (subjCount[k] || 0) + 1; }));
      const subjOpts = Object.keys(subjCount).filter((k) => catalog.courses[k]);
      if (cf && !(cf.startsWith("c:") ? st.classes.some((c) => "c:" + c.id === cf) : subjOpts.includes(cf.slice(2)))) cf = "";
      const inFilter = (p) => !cf || (cf.startsWith("c:") ? st.classes.find((c) => "c:" + c.id === cf).members.includes(p.email) : p.subs.includes(cf.slice(2)));
      const list = st.students.filter((p) => inFilter(p) && (!needle || p.name.toLowerCase().includes(needle) || p.email.includes(needle)));
      list.sort((a, b) => (b.reset_requested_at ? 1 : 0) - (a.reset_requested_at ? 1 : 0));
      const rows = list.map((p) => {
        const lt = lastTest(p.email), cls = st.classes.filter((c) => c.members.includes(p.email));
        return `<tr data-email="${esc(p.email)}"><td><a class="lnk" href="#student=${encodeURIComponent(p.email)}"><b>${esc(p.name)}</b></a>${p.reset_requested_at ? ' <span class="pill soft">Password reset requested</span>' : ""}<br>
          <span class="hint">${esc(p.email)}${p.email2 ? `<br>${esc(p.email2)}` : ""}</span>${cls.length ? `<br>${cls.map((c) => `<span class="pill soft">${esc(c.name)}</span>`).join(" ")}` : ""}</td>
          ${school ? `<td>${p.password ? `<code>${esc(p.password)}</code>${st.stale.has(p.email) ? ' <span class="pill soft">Password out of date</span>' : ""}` : '<span class="hint">Chose their own</span>'}</td>` : ""}${school && sc.per_subject ? `<td>${p.subs.map((k) => esc(R.shortTitle(catalog, k))).join(", ") || "None"}</td>` : ""}
          <td>${esc(activeLabel(p))}</td><td>${lessonPct(p)}%</td><td>${lt ? `<b>${lt.pct}%</b>` : "–"}</td>
          <td class="acts"><a class="mini ok" href="#student=${encodeURIComponent(p.email)}">Tracker</a>${school ? `${sc.per_subject ? '<button class="mini" data-act="subs">Subjects</button>' : ""}<button class="mini" data-act="reset">Reset login</button><button class="mini danger" data-act="rm">Remove</button>` : ""}</td></tr>`;
      }).join("");
      root.innerHTML = header("students") + accessNote() + `<section class="card block"><div class="row"><h3>Students (${list.length === st.students.length ? list.length : list.length + " of " + st.students.length})</h3>
          <span>${school && st.students.length ? '<button class="mini" id="copypw">Copy logins as table</button>' : ""}</span></div>
        ${st.students.length ? `<div class="filters"><label class="hint">Find a student<input type="search" id="find" value="${esc(q)}" placeholder="Name or email"></label>
          ${st.classes.length || subjOpts.length > 1 ? `<label class="hint">${classesWord} or subject<select id="cfilter"><option value="">All students</option>
            ${st.classes.length ? `<optgroup label="${classesWord}">${st.classes.map((c) => `<option value="c:${c.id}" ${cf === "c:" + c.id ? "selected" : ""}>${esc(c.name)} (${c.members.length})</option>`).join("")}</optgroup>` : ""}
            ${subjOpts.length > 1 ? `<optgroup label="Subject">${subjOpts.map((k) => `<option value="s:${k}" ${cf === "s:" + k ? "selected" : ""}>${esc(catalog.courses[k].title)} (${subjCount[k]})</option>`).join("")}</optgroup>` : ""}</select></label>` : ""}</div>
          <div class="tablewrap"><table class="tbl"><thead><tr><th>Student</th>${school ? "<th>Password</th>" : ""}${school && sc.per_subject ? "<th>Subjects</th>" : ""}<th>Status</th><th>Lessons</th><th>Latest test</th><th></th></tr></thead><tbody id="sstu">${rows}</tbody></table></div>
          ${school ? '<p class="hint">“Password out of date” means the listed one no longer works, usually because the student changed it. Reset login puts it back. Students who joined with a code chose their own; resetting gives them a new one to pass on.</p>' : ""}`
          : `<p class="hint">No students yet.${school ? " Use the Add students tab." : ""}</p>`}</section>
        <dialog id="dlg" class="wide"><form method="dialog" id="f-dlg"></form></dialog>`;
      const find = $("#find");
      find?.addEventListener("input", () => { q = find.value; const pos = find.selectionStart; viewStudents(); const f2 = $("#find"); f2.focus(); f2.setSelectionRange(pos, pos); });
      $("#cfilter")?.addEventListener("change", (e) => { cf = e.target.value; viewStudents(); });
      $("#copypw")?.addEventListener("click", async () => {
        await navigator.clipboard.writeText(["Name\tEmail\tEmail 2\tPassword", ...st.students.map((p) => [p.name, p.email, p.email2 || "", p.password].join("\t"))].join("\n"));
        $("#copypw").textContent = "Copied";
      });
      $("#sstu")?.addEventListener("click", async (e) => {
        const btn = e.target.closest("[data-act]");
        if (!btn) return;
        const p = byEmail(btn.closest("tr").dataset.email);
        if (btn.dataset.act === "subs") {
          const have = R.schoolSubs(sc, p), f = $("#f-dlg");
          f.innerHTML = `<div class="row"><h3>${esc(p.name)}: subjects</h3><button class="btn ghost" value="close" formnovalidate>Close</button></div>
            <p class="hint">Tick the subjects this student takes. Changing them uses or frees a seat in each subject.</p>
            <div class="chks" id="subsbox">${sc.products.filter((k) => catalog.courses[k]).map((k) => `<label class="chk"><input type="checkbox" value="${k}" ${have.includes(k) ? "checked" : ""}> ${esc(catalog.courses[k].title)}</label>`).join("")}</div>
            <p><button class="btn" type="button" id="savesubs">Save subjects</button> <span class="msg" id="subsmsg" hidden></span></p>`;
          $("#dlg").showModal();
          $("#savesubs").addEventListener("click", async () => {
            const chosen = [...$("#subsbox").querySelectorAll("input:checked")].map((c) => c.value), m = $("#subsmsg");
            if (!chosen.length) return msg(m, "Tick at least one subject.", false);
            const { error } = await sb.rpc("school_set_student_subjects", { _email: p.email, _subjects: chosen });
            if (error) return msg(m, error.message.replace(/^.*?All /, "All "), false);
            $("#dlg").close(); await refresh();
          });
        } else if (btn.dataset.act === "reset") {
          const fresh = p.password ? null : R.genPassword(new Set(st.students.map((x) => x.password)));
          if (!confirm(fresh ? `${p.name} chose their own password, so a new one will be made for them. Their progress is kept. Continue?`
            : `Recreate the login for ${p.name} with the listed password? Their progress is kept.`)) return;
          const { error } = await sb.rpc("school_reset_login", fresh ? { _email: p.email, _password: fresh } : { _email: p.email });
          alert(error ? "Could not reset: " + error.message : `Done. ${p.name} can sign in with: ${fresh || p.password}`);
          if (!error) await refresh();
        } else if (confirm(`Remove ${p.name} from ${sc.name}? This frees their seat. They lose access to these lessons; their progress is kept if they're added back.`)) {
          const { error } = await sb.rpc("school_remove_student", { _email: p.email });
          if (error) alert(error.message); else await refresh();
        }
      });
    }

    // ---------- add students ----------
    function viewAdd() {
      const left = sc.per_subject ? null : Math.max(0, sc.seats - st.students.length), subjects = sc.products.filter((k) => catalog.courses[k]);
      root.innerHTML = header("add") + `<section class="card block"><h3>Add students</h3>
        <p class="hint">${sc.per_subject ? esc(R.seatText(catalog, sc, st.students)) + "." : plural(left, "seat") + " free of " + sc.seats + "."} A password is generated for each student; give it to them with their email.</p>
        ${sc.per_subject ? `<p class="hint">Subjects for the students you add</p><div class="chks" id="addsubs">${subjects.map((k) => `<label class="chk"><input type="checkbox" value="${k}" checked> ${esc(catalog.courses[k].title)}</label>`).join("")}</div>` : ""}
        <form id="f-sadd"><label>One student per line: <b>Name, email</b> or <b>Name, email, second email</b>
          <textarea name="lines" rows="6" required placeholder="An Nguyen, an@gmail.com"></textarea></label>
          ${st.classes.length ? `<label>Add them to a ${classWord} <span class="hint">(optional)</span><select name="cls"><option value="">None</option>${st.classes.map((c) => `<option value="${c.id}">${esc(c.name)}</option>`).join("")}</select></label>` : ""}
          <button class="btn" type="submit" ${(sc.per_subject || left) && R.isLive(sc) ? "" : "disabled"}>Add students</button><p class="msg" hidden></p></form></section>`;
      $("#f-sadd").addEventListener("submit", async (e) => {
        e.preventDefault();
        const f = e.target, m = $(".msg", f), { rows: list, bad } = R.parseStudentLines(f.lines.value);
        if (bad.length) return msg(m, `Check these lines (need a name and one or two valid emails): ${bad.join(" | ")}`, false);
        const picked = sc.per_subject ? [...root.querySelectorAll("#addsubs input:checked")].map((c) => c.value) : null;
        if (sc.per_subject) {
          if (!picked.length) return msg(m, "Tick at least one subject.", false);
          const full = picked.find((k) => R.seatCap(sc, k) - R.seatsUsed(sc, st.students, k) < list.length);
          if (full) return msg(m, `That's ${list.length} students but ${catalog.courses[full].title} has only ${plural(Math.max(0, R.seatCap(sc, full) - R.seatsUsed(sc, st.students, full)), "seat")} left.`, false);
        } else if (list.length > left) return msg(m, `That's ${list.length} students but only ${plural(left, "seat")} left.`, false);
        const taken = new Set(st.students.map((x) => x.password)), added = [];
        for (const [i, r] of list.entries()) {
          const password = R.genPassword(taken); taken.add(password);
          const { error } = await sb.rpc("school_add_student", { _name: r.name, _email: r.email, _email2: r.email2, _password: password, _subjects: picked });
          if (error) { msg(m, `${i ? `Added ${plural(i, "student")}. ` : ""}Stopped at "${r.line}": ${error.message}`, false); await refresh(false); return; }
          added.push(r.email);
        }
        const c = st.classes.find((x) => String(x.id) === f.elements.cls?.value);
        if (c) await sb.rpc("teacher_save_class", { _id: c.id, _name: c.name, _subject: c.subject, _members: [...c.members, ...added] });
        await refresh(false);
        location.hash = "students";
      });
    }

    // ---------- tests and mark schemes ----------
    function viewTests() {
      const tests = catalog.tests || {};
      const groups = courseKeys.map((k) => {
        const ids = Object.keys(tests).filter((id) => id.split("/")[0] === k).sort(byTestNo);
        return { k, ids };
      }).filter((g) => g.ids.length);
      root.innerHTML = header("tests") + `<section class="card block"><h3>Topic tests and mark schemes</h3>
        <p class="hint">Each test has ten multiple choice questions and written questions. Open one to see the answer key, mark points and model answers, then print it as a mark scheme or a student copy.</p>
        ${groups.length ? groups.map((g) => `<details class="tsub"><summary><b>${esc(catalog.courses[g.k].title)}</b> <span class="hint">${plural(g.ids.length, "test")}</span></summary>
          <ul class="plain tlist">${g.ids.map((id) => `<li><a class="lnk" href="${S.base}tests/?t=${encodeURIComponent(id)}">${esc(testName(id))}</a> <span class="hint">${tests[id].marks} marks</span></li>`).join("")}</ul></details>`).join("")
          : '<p class="hint">No topic tests for your subjects yet.</p>'}</section>
        ${courseKeys.length ? `<h2 class="dash-h2" style="margin-top:28px">Course maps</h2><div class="grid two">${courseKeys.map((k) => { const c = catalog.courses[k];
          return `<section class="card block" data-accent="${c.accent}"><h3><a href="${S.base}${c.url}">${esc(c.title)}</a></h3>${K.chapterMap(c, new Map(), S.base)}</section>`; }).join("")}</div>` : ""}`;
    }

    // ---------- homework ----------
    // Completion is worked out here from the data already loaded: a lesson counts when it is complete, a test or
    // assessment when it has been taken (any score). A student's own deadline overrides the homework's.
    const DLG = `<dialog id="dlg" class="wide"><form method="dialog" id="f-dlg"></form></dialog>`;
    const itemInfo = (it) => {
      if (it.k === "test") {
        const t = catalog.tests?.[it.id];
        return t && { t: t.title.replace(/: topic test$/, ""), w: "Topic test", u: `${S.base}tests/?t=${encodeURIComponent(it.id)}` };
      }
      const a = catalog.artifacts[it.id];
      if (!a) return null;
      return it.k === "assessment" ? { t: a.title, w: "Assessment", u: `${S.base}assess/?a=${encodeURIComponent(it.id)}` } : { t: a.title, w: "Lesson", u: S.base + a.url };
    };
    const firstAt = (rows) => rows.reduce((m, r) => (r.at && (!m || r.at < m) ? r.at : m), null);
    const doneAt = (email, it) => {
      if (it.k === "lesson") { const d = doneOf(email); return d.has(it.id) ? d.get(it.id) || "1970-01-01" : null; }
      if (it.k === "test") return firstAt(st.tests.filter((t) => t.email === email && t.test === it.id));
      return firstAt(st.assess.filter((a) => a.email === email && a.slug === it.id));
    };
    function hwState(h, s) {
      const due = new Date(s.due || h.due).getTime(), ats = h.items.map((it) => doneAt(s.email, it));
      const n = ats.filter(Boolean).length, all = n === h.items.length;
      const last = all ? ats.reduce((m, a) => (a > m ? a : m), "") : null;
      const state = s.excused ? "excused" : all ? (new Date(last).getTime() > due ? "late" : "done") : Date.now() > due ? "overdue" : "open";
      return { due, ats, n, all, state };
    }
    function hwSummary(h) {
      const xs = h.students.filter((s) => byEmail(s.email)).map((s) => hwState(h, s)).filter((x) => x.state !== "excused");
      const c = (k) => xs.filter((x) => x.state === k).length;
      return { total: xs.length, done: c("done") + c("late"), late: c("late"), overdue: c("overdue"), open: c("open") };
    }
    const STATE = { done: ["Done", "ok"], late: ["Done late", "late"], overdue: ["Missing", "miss"], open: ["Not yet", "open"], excused: ["Excused", "open"] };
    const statePill = (k) => `<span class="hw-pill ${STATE[k][1]}">${STATE[k][0]}</span>`;
    const dayDiff = (t) => { const a = new Date(t), b = new Date(); a.setHours(0, 0, 0, 0); b.setHours(0, 0, 0, 0); return Math.round((a - b) / DAY); };
    const dueText = (t) => {
      const d = dayDiff(t);
      if (d === 0) return "due today";
      if (d === 1) return "due tomorrow";
      if (d > 1) return d < 7 ? "due " + new Date(t).toLocaleDateString("en-GB", { weekday: "long" }) : "due " + fmt(t);
      return d === -1 ? "was due yesterday" : "was due " + fmt(t);
    };
    const toDateInput = (t) => { const d = new Date(t); return new Date(d.getTime() - d.getTimezoneOffset() * 6e4).toISOString().slice(0, 10); };
    const endOfDay = (v) => new Date(v + "T23:59:00").toISOString();
    const classOf = (h) => st.classes.find((c) => String(c.id) === h.class);

    function hwCard(h, inClass) {
      const c = inClass ? null : classOf(h), sm = hwSummary(h);
      return `<a class="hwrow" href="#hw=${h.id}"><span class="hw-main"><b>${esc(h.title)}</b>
          <span class="hint">${c ? esc(c.name) + " · " : ""}${plural(h.items.length, "item")} · ${dueText(h.due)}</span></span>
        <span class="hw-prog"><span class="bar2"><i style="width:${pct(sm.done, sm.total)}%"></i></span>
          <span class="hint">${sm.done} of ${sm.total} done${sm.overdue ? ` · <b class="miss-txt">${sm.overdue} missing</b>` : ""}</span></span></a>`;
    }

    function viewHomework() {
      const cut = Date.now() - DAY;
      const up = st.hw.filter((h) => new Date(h.due) >= cut).sort((a, b) => a.due.localeCompare(b.due));
      const past = st.hw.filter((h) => new Date(h.due) < cut);
      root.innerHTML = header("homework") + `<section class="card block"><div class="row"><h3>Upcoming</h3>${st.classes.length || st.students.length ? '<button class="btn" id="newhw">Set homework</button>' : ""}</div>
          ${up.length ? `<div class="hwlist">${up.map((h) => hwCard(h)).join("")}</div>`
            : `<p class="hint">Nothing due. Set lessons, topic tests or assessments for a ${classWord} with a due date. Students see it on their dashboard and it ticks itself off as they do the work, so there is nothing to collect or mark.</p>`}</section>
        ${past.length ? `<section class="card block"><h3>Past</h3><div class="hwlist">${past.slice(0, 40).map((h) => hwCard(h)).join("")}</div></section>` : ""}` + DLG;
      $("#newhw")?.addEventListener("click", () => hwEditor(null));
    }

    function viewHw(id) {
      const h = st.hw.find((x) => String(x.id) === String(id));
      if (!h) { location.hash = "homework"; return; }
      const c = classOf(h), sm = hwSummary(h);
      const rows = h.students.map((s) => ({ s, p: byEmail(s.email), x: hwState(h, s) })).filter((r) => r.p).sort((a, b) => a.p.name.localeCompare(b.p.name));
      const missing = rows.filter((r) => r.x.state === "overdue" || r.x.state === "open");
      const tick = (at, due) => !at ? '<span class="hw-tick no" title="Not done yet">·</span>'
        : `<span class="hw-tick ${new Date(at).getTime() > due ? "late" : "ok"}" title="${new Date(at).getTime() > due ? "Done late" : "Done"}${at > "1971" ? ", " + fmt(at) : ""}">✓</span>`;
      root.innerHTML = `<p class="hint"><a class="lnk" href="#homework">← Homework</a></p>
        <section class="dash-head"><p class="kicker">Homework${c ? " · " + esc(c.name) : ""}</p><h1>${esc(h.title)}</h1>
          <p class="hint">Set ${fmt(h.at)} · ${dueText(h.due)}${dayDiff(h.due) >= -1 && dayDiff(h.due) < 7 ? " (" + fmt(h.due) + ")" : ""}</p>
          ${h.note ? `<p class="hw-note">${esc(h.note)}</p>` : ""}
          <p><button class="mini" id="edithw">Edit</button> <button class="mini danger" id="delhw">Delete</button></p></section>
        <div class="stat-tiles">
          ${tile("green", `${sm.done}/${sm.total}`, "Done", sm.late ? plural(sm.late, "student") + " late" : "all on time")}
          ${tile("amber", sm.overdue, "Missing", "past their deadline")}
          ${tile("indigo", sm.open, "Still to do", "deadline not reached")}
          ${tile("teal", h.items.length, h.items.length === 1 ? "Item" : "Items", "per student")}</div>
        <section class="card block"><h3>What was set</h3><ol class="hw-items">${h.items.map((it) => { const i = itemInfo(it);
          return `<li>${i ? `<span class="hint">${i.w}</span> <a class="lnk" href="${i.u}">${esc(i.t)}</a>` : '<span class="hint">No longer on the site</span>'}</li>`; }).join("")}</ol></section>
        <section class="card block"><div class="row"><h3>Students</h3>${missing.length ? `<button class="mini ok" id="nudgeall">Remind everyone not finished (${missing.length})</button>` : ""}</div>
          <p class="hint">Item numbers match the list above. A reminder puts this homework at the top of the student's dashboard.</p>
          <div class="tablewrap"><table class="tbl hwtbl"><thead><tr><th>Student</th>${h.items.map((it, i) => `<th class="c" title="${esc(itemInfo(it)?.t || "")}">${i + 1}</th>`).join("")}<th>Status</th><th>Deadline</th><th></th></tr></thead>
          <tbody id="hwstu">${rows.map(({ s, p, x }) => `<tr data-e="${esc(s.email)}"><td><a class="lnk" href="#student=${encodeURIComponent(p.email)}"><b>${esc(p.name)}</b></a></td>
            ${x.ats.map((at) => `<td class="c">${tick(at, x.due)}</td>`).join("")}<td>${statePill(x.state)}</td>
            <td class="hint">${s.due ? `<b>${fmt(s.due)}</b> (own)` : fmt(h.due)}${s.nudged ? `<br>Reminded ${fmt(s.nudged)}` : ""}</td>
            <td class="acts"><button class="mini" data-act="due">Deadline</button>${!x.all && !s.excused ? '<button class="mini ok" data-act="nudge">Remind</button>' : ""}</td></tr>`).join("")}</tbody></table></div>
          <p class="msg" hidden></p></section>` + DLG;
      $("#edithw").addEventListener("click", () => hwEditor(h));
      $("#delhw").addEventListener("click", async () => {
        if (!confirm(`Delete "${h.title}"? Students stop seeing it. Their lessons and scores are not affected.`)) return;
        const { error } = await sb.rpc("teacher_delete_homework", { _id: h.id });
        if (error) return alert(error.message);
        await refresh(false); location.hash = "homework";
      });
      const nudge = async (emails, btn) => {
        btn.disabled = true;
        const { data, error } = await sb.rpc("teacher_nudge_homework", { _id: h.id, _emails: emails });
        if (error) { btn.disabled = false; return msg($(".msg", root), error.message, false); }
        await refresh(false); viewHw(h.id);
        msg($(".msg", root), `Reminder sent to ${plural(data || 0, "student")}.`, true);
      };
      $("#nudgeall")?.addEventListener("click", (e) => nudge(missing.map((r) => r.s.email), e.target));
      $("#hwstu").addEventListener("click", (e) => {
        const b = e.target.closest("[data-act]");
        if (!b) return;
        const r = rows.find((x) => x.s.email === b.closest("tr").dataset.e);
        if (b.dataset.act === "nudge") return nudge([r.s.email], b);
        const f = $("#f-dlg");
        f.innerHTML = `<div class="row"><h3>${esc(r.p.name)}</h3><button class="btn ghost" value="close" formnovalidate>Close</button></div>
          <p class="hint">${esc(h.title)}. For someone who was absent or joined late: give them their own deadline, or excuse them.</p>
          <label>Own deadline <span class="hint">(empty = the ${classWord} deadline, ${fmt(h.due)})</span><input type="date" name="due" value="${r.s.due ? toDateInput(r.s.due) : ""}"></label>
          <label class="chk"><input type="checkbox" name="exc" ${r.s.excused ? "checked" : ""}> Excused: they do not need to do this homework</label>
          <p class="msg err" hidden></p><p><button class="btn" value="save">Save</button></p>`;
        $("#dlg").showModal();
        f.onsubmit = async (ev) => {
          if (ev.submitter?.value !== "save") return;
          ev.preventDefault();
          const { error } = await sb.rpc("teacher_homework_student", { _id: h.id, _email: r.s.email, _due: f.elements.due.value ? endOfDay(f.elements.due.value) : null, _excused: f.elements.exc.checked });
          if (error) return msg($(".msg", f), error.message, false);
          $("#dlg").close(); await refresh(false); viewHw(h.id);
        };
      });
    }

    // Set or edit homework. Pick a class (its students are ticked; untick anyone absent), a due date, and items from any chapter.
    // Re-read students and classes first: someone may have joined with the code since this page was opened.
    async function hwEditor(h, presetClass) {
      try { await load(); } catch (e) { /* keep what is already on screen */ }
      hwForm(h, presetClass);
    }
    function hwForm(h, presetClass) {
      if (!$("#dlg")) root.insertAdjacentHTML("beforeend", DLG);
      const f = $("#f-dlg"), items = h ? h.items.map((x) => ({ ...x })) : [];
      const biggest = [...st.classes].sort((a, b) => b.members.length - a.members.length)[0];
      let ck = h ? h.class || "" : presetClass != null ? String(presetClass) : biggest ? String(biggest.id) : "";
      let chosen = new Set(h ? h.students.map((s) => s.email) : []);
      const subjects = (admin ? Object.keys(catalog.courses) : courseKeys).filter((k) => catalog.courses[k]);
      const cls = () => st.classes.find((c) => String(c.id) === ck);
      f.innerHTML = `<div class="row"><h3>${h ? "Edit homework" : "Set homework"}</h3><button class="btn ghost" value="close" formnovalidate>Close</button></div>
        <label>Title<input name="title" required maxlength="100" value="${esc(h ? h.title : "")}" placeholder="Elasticity: lesson and topic test"></label>
        <div class="grid two hw-two"><label>${tutor ? "Group" : "Class"}<select name="cls">${st.classes.map((c) => `<option value="${c.id}" ${String(c.id) === ck ? "selected" : ""}>${esc(c.name)}</option>`).join("")}
            <option value="" ${ck ? "" : "selected"}>No ${classWord}: pick students</option></select></label>
          <label>Due<input type="date" name="due" required value="${toDateInput(h ? h.due : Date.now() + 7 * DAY)}"></label></div>
        <p class="hint" style="margin:6px 0">Who gets it <span class="hint">(untick anyone absent: you can set them their own deadline later)</span></p>
        <div class="chks pickstu" id="hw-stu"></div>
        <h4 style="margin:14px 0 6px">What to do</h4><div id="hw-items" class="hw-chips"></div>
        <div class="grid two hw-two"><label class="hint">Subject<select id="pk-sub">${subjects.map((k) => `<option value="${k}">${esc(catalog.courses[k].title)}</option>`).join("")}</select></label>
          <label class="hint">Chapter<select id="pk-ch"></select></label></div>
        <div id="pk-list" class="hw-pick"></div>
        <label>Note for students <span class="hint">(optional)</span><textarea name="note" rows="2" maxlength="500">${esc(h?.note || "")}</textarea></label>
        <p class="msg err" hidden></p><p><button class="btn" value="save">${h ? "Save changes" : "Set homework"}</button></p>`;
      const box = $("#hw-stu", f), sub = $("#pk-sub", f), chSel = $("#pk-ch", f), list = $("#pk-list", f);
      const drawStudents = () => {
        const c = cls(), pool = c ? c.members.map(byEmail).filter(Boolean) : st.students;
        const extra = [...chosen].filter((e) => !pool.some((p) => p.email === e)).map(byEmail).filter(Boolean);
        const all = [...pool, ...extra].sort((a, b) => a.name.localeCompare(b.name));
        box.innerHTML = all.length ? all.map((p) => `<label class="chk"><input type="checkbox" value="${esc(p.email)}" ${chosen.has(p.email) ? "checked" : ""}> ${esc(p.name)}</label>`).join("")
          : `<p class="hint">No students here yet.${school ? ` Share the ${classWord}'s join code from its tracker.` : ""}</p>`;
      };
      const pickClass = () => { const c = cls(); chosen = new Set(c ? c.members : []); drawStudents(); };
      if (!h) pickClass(); else drawStudents();
      box.addEventListener("change", (e) => { if (e.target.checked) chosen.add(e.target.value); else chosen.delete(e.target.value); });
      f.elements.cls.addEventListener("change", (e) => { ck = e.target.value; pickClass(); const c = cls(); if (c?.subject) { sub.value = c.subject; drawChapters(); } });

      const chapters = (k) => catalog.courses[k].groups.flatMap((g) => g.chapters.map((ch) => ({ ...ch, group: g.title })));
      const has = (k, id) => items.some((x) => x.k === k && x.id === id);
      const drawItems = () => {
        $("#hw-items", f).innerHTML = items.length ? items.map((it, i) => { const inf = itemInfo(it);
          return `<span class="hw-chip"><span class="hint">${inf ? inf.w : "Item"}</span> ${esc(inf ? inf.t : it.id)} <button type="button" data-rm="${i}" aria-label="Remove">×</button></span>`; }).join("")
          : '<p class="hint">Nothing yet. Choose a chapter below and tick lessons, its topic test or assessments.</p>';
      };
      const drawList = () => {
        const ch = chapters(sub.value).find((x) => x.url === chSel.value);
        if (!ch) { list.innerHTML = ""; return; }
        const test = catalog.tests?.[ch.url.replace(/\/$/, "")];
        const opts = [...ch.slugs.filter((x) => catalog.artifacts[x]).map((x) => ["lesson", x, "Lesson", catalog.artifacts[x].title]),
          ...(test ? [["test", ch.url.replace(/\/$/, ""), "Topic test", test.title.replace(/: topic test$/, "")]] : []),
          ...ch.slugs.filter((x) => catalog.assessed?.[x] && catalog.artifacts[x]).map((x) => ["assessment", x, "Assessment", catalog.artifacts[x].title])];
        list.innerHTML = opts.length ? opts.map(([k, id, w, t]) => `<label class="chk"><input type="checkbox" data-k="${k}" value="${esc(id)}" ${has(k, id) ? "checked" : ""}> <span class="hint">${w}</span> ${esc(t)}</label>`).join("")
          : '<p class="hint">Nothing to set in this chapter.</p>';
        list.dataset.title = ch.title;
      };
      const drawChapters = (want) => {
        const chs = chapters(sub.value);
        chSel.innerHTML = chs.map((ch) => `<option value="${esc(ch.url)}">${esc(ch.label)}. ${esc(ch.title)}</option>`).join("");
        if (want && chs.some((c) => c.url === want)) chSel.value = want;
        drawList();
      };
      // Start where the class is: the chapter of the next lesson to teach, or of the last item set.
      const c0 = cls(), cv = c0 && coverage(c0);
      const startSlug = items.length ? items[items.length - 1].id : cv?.next;
      const startCh = startSlug && subjects.map((k) => [k, chapters(k).find((ch) => ch.slugs.includes(startSlug) || ch.url.replace(/\/$/, "") === startSlug)]).find((x) => x[1]);
      if (startCh) sub.value = startCh[0]; else if (c0?.subject && subjects.includes(c0.subject)) sub.value = c0.subject;
      drawChapters(startCh && startCh[1].url);
      drawItems();
      sub.addEventListener("change", () => drawChapters());
      chSel.addEventListener("change", drawList);
      list.addEventListener("change", (e) => {
        const k = e.target.dataset.k, id = e.target.value;
        if (e.target.checked) { if (!has(k, id)) items.push({ k, id }); if (!f.elements.title.value.trim()) f.elements.title.value = list.dataset.title || ""; }
        else items.splice(items.findIndex((x) => x.k === k && x.id === id), 1);
        drawItems();
      });
      $("#hw-items", f).addEventListener("click", (e) => { const b = e.target.closest("[data-rm]"); if (!b) return; items.splice(Number(b.dataset.rm), 1); drawItems(); drawList(); });
      $("#dlg").showModal();
      f.onsubmit = async (ev) => {
        if (ev.submitter?.value !== "save") return;
        ev.preventDefault();
        const m = $(".msg", f);
        if (!items.length) return msg(m, "Add at least one lesson, test or assessment.", false);
        if (!chosen.size) return msg(m, "Tick at least one student.", false);
        ev.submitter.disabled = true;
        const { data, error } = await sb.rpc("teacher_save_homework", { _id: h ? h.id : null, _class: ck || null, _title: f.elements.title.value,
          _note: f.elements.note.value, _items: items, _due: endOfDay(f.elements.due.value), _students: [...chosen] });
        if (error) { ev.submitter.disabled = false; return msg(m, error.message, false); }
        $("#dlg").close();
        await refresh(false);
        if (location.hash === "#hw=" + data) viewHw(data); else location.hash = "hw=" + data;
      };
    }

    // ---------- join codes ----------
    function codeCard(c) {
      if (!school || st.hwMissing) return "";
      const link = c.code ? `${S.base}join/?code=${c.code}` : "";
      return `<section class="card block joincode" data-cid="${c.id}"><div class="row"><h3>Join code</h3>${c.code ? `<span class="code-big">${esc(c.code)}</span>` : ""}</div>
        ${c.code ? `<p class="hint">Students open <a class="lnk" href="${esc(link)}">${esc(link.replace(/^https?:\/\//, ""))}</a>, or go to the Join page and type the code. New students make a free account; students who already have one sign in first. They appear in this ${classWord} straight away${R.isLive(sc) ? "" : " (not while your plan has ended)"}.</p>
          <p><button class="mini ok" data-code="link">Copy invite link</button> <button class="mini" data-code="copy">Copy code</button> <button class="mini" data-code="new">New code</button> <button class="mini danger" data-code="off">Turn off</button></p>`
        : `<p class="hint">Give students a code and they add themselves to this ${classWord}: no typing emails or handing out passwords.</p><p><button class="btn" data-code="get">Create a join code</button></p>`}
        ${freeSeats ? `<p class="note">${classRule(c.subject)}</p>` : ""}</section>`;
    }
    function wireCode(c) {
      const card = $(".joincode");
      card?.addEventListener("click", async (e) => {
        const b = e.target.closest("[data-code]");
        if (!b) return;
        const a = b.dataset.code;
        if (a === "link" || a === "copy") { await navigator.clipboard.writeText(a === "copy" ? c.code : `${S.base}join/?code=${c.code}`); b.textContent = "Copied"; return; }
        if (a === "new" && !confirm("Make a new code? The old one stops working. Students already in the class stay.")) return;
        if (a === "off" && !confirm("Turn off the join code? Nobody new can join with it. Students already in the class stay.")) return;
        b.disabled = true;
        const { data, error } = await sb.rpc("teacher_class_code", { _id: c.id, _action: a });
        if (error) { b.disabled = false; return alert(error.message); }
        c.code = data; viewClass(c.id);
      });
    }

    function hwListFor(list, empty) {
      return list.length ? `<div class="hwlist">${list.map((h) => hwCard(h, true)).join("")}</div>` : `<p class="hint">${empty}</p>`;
    }

    // ---------- today ----------
    function viewHome() {
      const since = Date.now() - DAY, soon = Date.now() + 7 * DAY;
      const steps = school ? [[st.classes.length > 0, `Make a ${classWord}`, "#classes"],
        [st.students.length > 0, "Get students in: share the join code from the " + classWord + "'s tracker", st.classes[0] ? "#class=" + st.classes[0].id : "#classes"],
        [st.hw.length > 0, "Set the first homework", "#homework"]] : [];
      const setup = steps.length && steps.some((x) => !x[0]) ? `<section class="card block attn"><h3>Getting started</h3><ol class="hw-steps">
          ${steps.map(([ok, t, u]) => `<li class="${ok ? "ok" : ""}">${ok ? esc(t) + " ✓" : `<a class="lnk" href="${u}">${esc(t)}</a>`}</li>`).join("")}</ol></section>` : "";
      const late = new Map();
      st.hw.forEach((h) => h.students.forEach((s) => {
        const p = byEmail(s.email);
        if (!p || hwState(h, s).state !== "overdue") return;
        if (!late.has(p.email)) late.set(p.email, { p, list: [] });
        late.get(p.email).list.push(h);
      }));
      const missingCard = `<section class="card block"><div class="row"><h3>Missing homework</h3>${late.size ? `<span class="big">${late.size}</span>` : ""}</div>
        ${late.size ? `<p class="hint">Students past a deadline with work not done.</p><ul class="plain hw-late">${[...late.values()].sort((a, b) => b.list.length - a.list.length).slice(0, 10)
            .map((o) => `<li><a class="lnk" href="#student=${encodeURIComponent(o.p.email)}"><b>${esc(o.p.name)}</b></a> <span class="hint">${o.list.map((h) => `<a class="lnk" href="#hw=${h.id}">${esc(h.title)}</a>`).join(", ")}</span></li>`).join("")}</ul>`
          : `<p class="hint">${st.hw.length ? "Nobody is behind. Everything past its deadline is done or excused." : "Homework you set shows here when a student misses a deadline."}</p>`}</section>`;
      const recent = [...st.tests].sort((a, b) => (b.at || "").localeCompare(a.at || "")).slice(0, 6);
      const testsCard = `<section class="card block"><h3>Latest topic tests</h3>${recent.length ? `<div class="tablewrap"><table class="tbl"><tbody>${recent.map((t) => {
          const p = byEmail(t.email);
          return `<tr><td><a class="lnk" href="#student=${encodeURIComponent(t.email)}"><b>${esc(p ? p.name : t.email)}</b></a><br><span class="hint">${esc(t.title.replace(/: topic test$/, ""))}</span></td><td><b>${t.pct}%</b></td><td class="hint">${fmt(t.at)}</td></tr>`; }).join("")}</tbody></table></div>`
        : '<p class="hint">Scores appear here as your students take topic tests.</p>'}</section>`;
      const classCards = st.classes.map((c) => {
        const cv = coverage(c), nx = cv?.next && catalog.artifacts[cv.next], n = c.members.filter(byEmail).length;
        const due = st.hw.filter((h) => h.class === String(c.id) && new Date(h.due) >= since && new Date(h.due) <= soon).sort((a, b) => a.due.localeCompare(b.due));
        return `<section class="card block" data-accent="${c.subject ? catalog.courses[c.subject]?.accent || "teal" : "teal"}"><div class="row"><h3><a href="#class=${c.id}">${esc(c.name)}</a></h3><span class="hint">${plural(n, "student")}</span></div>
          ${nx ? `<p class="hint" style="margin:6px 0 2px">Next to teach${cv ? ` · ${cv.pct}% taught` : ""}</p><p style="margin:0 0 12px"><a class="lnk" href="${S.base}${nx.url}"><b>${esc(nx.title)}</b></a></p>` : ""}
          <p class="hint" style="margin:6px 0 4px">Homework due this week</p>${hwListFor(due, "None due.")}
          <p style="margin-top:12px"><button class="mini ok" data-sethw="${c.id}">Set homework</button> <a class="mini" href="#class=${c.id}">Open tracker</a>${c.code ? ` <span class="hint">Join code <b>${esc(c.code)}</b></span>` : ""}</p></section>`;
      }).join("");
      const courses = (admin ? Object.keys(catalog.courses) : courseKeys).filter((k) => catalog.courses[k]);
      root.innerHTML = header("home") + setup
        + (st.classes.length ? `<h2 class="dash-h2">Your ${classesWord.toLowerCase()}</h2><div class="grid two">${classCards}</div>` : "")
        + `<div class="grid two dash">${missingCard}${testsCard}</div>
        <h2 class="dash-h2" style="margin-top:28px">Teach</h2><div class="grid two">${courses.map((k) => { const c = catalog.courses[k];
          return `<a class="card teach-card" data-accent="${c.accent}" href="${S.base}${c.url}"><span class="tag">Course</span><span class="t">${esc(c.title)}</span><span class="sub">${plural(c.slugs.length, "lesson")}. Open any lesson full screen to teach from the board.</span></a>`; }).join("")}
          <a class="card teach-card" href="#tests"><span class="tag">Marking</span><span class="t">Tests and mark schemes</span><span class="sub">Answer keys, mark points and model answers. Print a mark scheme or a student copy.</span></a></div>` + DLG;
      root.querySelectorAll("[data-sethw]").forEach((b) => b.addEventListener("click", () => hwEditor(null, b.dataset.sethw)));
    }

    // ---------- routing ----------
    function view() {
      const h = decodeURIComponent(location.hash.slice(1));
      if (hasData && h.startsWith("class=")) return viewClass(h.slice(6));
      if (hasData && h.startsWith("student=")) return viewStudent(h.slice(8));
      if (hasData && h.startsWith("hw=")) return viewHw(h.slice(3));
      const tab = h || (hasData ? "home" : "tests");
      if (tab === "home" && hasData) viewHome();
      else if (tab === "homework" && hasData) viewHomework();
      else if (tab === "students" && hasData) viewStudents();
      else if (tab === "add" && school) viewAdd();
      else if (tab === "tests" || !hasData) viewTests();
      else viewClasses();
      window.scrollTo(0, 0);
    }
    async function refresh(redraw = true) { await load(); await Promise.all([loadTaught(), loadHomework()]); if (redraw) view(); }

    root.innerHTML = '<p class="hint">Loading your dashboard…</p>';
    try { if (hasData) { await load(); await Promise.all([loadTaught(), loadHomework()]); } }
    catch (e) { root.innerHTML = `<p class="msg err">Could not load your dashboard: ${esc(e.message || String(e))}</p>`; return; }
    // Delegated, so the tabs keep working after a view redraws itself (filters, search).
    root.addEventListener("click", (e) => {
      const b = e.target.closest(".dtabs [data-tab]");
      if (b) { if (location.hash.slice(1) === b.dataset.tab) view(); else location.hash = b.dataset.tab; }
    });
    window.addEventListener("hashchange", view);
    view();
  }

  window.TeacherDash = { run };
})();
