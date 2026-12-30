// Points, levels, streaks and badges on the student dashboard. Everything is worked out from what the site already saves
// (lessons ticked, assessment and topic test attempts), so it includes past work and needs no database change.
(function () {
  const LEVELS = [[0, "Starter"], [50, "Explorer"], [150, "Learner"], [300, "Analyst"], [500, "Strategist"], [800, "Specialist"], [1200, "Expert"], [1800, "Master"]];
  const SHARED = "site.shared";
  const dayKey = (d) => `${d.getFullYear()}-${d.getMonth()}-${d.getDate()}`;

  // Days in a row with some work. A quiet Saturday or Sunday does not break a run, and today is not over yet.
  function streaks(dates) {
    const days = new Set(dates.map((d) => dayKey(new Date(d))));
    if (!days.size) return { now: 0, best: 0 };
    const today = new Date(); today.setHours(12, 0, 0, 0);
    const d = new Date(Math.min(...dates.map((x) => new Date(x).getTime()))); d.setHours(12, 0, 0, 0);
    let run = 0, best = 0;
    for (; d <= today; d.setDate(d.getDate() + 1)) {
      if (days.has(dayKey(d))) best = Math.max(best, ++run);
      else if (d.getDay() % 6 && dayKey(d) !== dayKey(today)) run = 0;
    }
    return { now: run, best };
  }

  function stats(me, done, attempts, tests, catalog) {
    const lessons = [...done.entries()].filter(([s]) => catalog.artifacts[s]);
    const passed = attempts.filter((a) => catalog.artifacts[a.slug] && a.pct >= (catalog.assessed?.[a.slug]?.pass ?? 80));
    const bestTest = {}; // retaking a test cannot farm points
    tests.forEach((t) => { bestTest[t.test] = Math.max(bestTest[t.test] ?? 0, t.pct); });
    const marks = Object.values(bestTest);
    const points = lessons.length * 10 + passed.length * 20 + marks.reduce((n, p) => n + (p >= 70 ? 30 : 20), 0);
    const run = streaks([...lessons.map(([, d]) => d), ...attempts.map((a) => a.at), ...tests.map((t) => t.at)].filter(Boolean));
    const topic = me.subjects.some((k) => catalog.courses[k]?.groups.some((g) => {
      const slugs = g.chapters.flatMap((c) => c.slugs);
      return slugs.length && slugs.every((s) => done.has(s));
    }));
    let shared = false;
    try { shared = !!localStorage.getItem(SHARED); } catch (e) {}
    const badges = [
      ["🚀", "First lesson", "Finish a lesson", lessons.length >= 1],
      ["📚", "10 lessons", "Finish 10 lessons", lessons.length >= 10],
      ["🏔️", "50 lessons", "Finish 50 lessons", lessons.length >= 50],
      ["🔥", "3 day streak", "Work 3 days in a row", run.best >= 3],
      ["⚡", "10 day streak", "Work 10 days in a row", run.best >= 10],
      ["📝", "First test", "Take a topic test", marks.length >= 1],
      ["🎯", "Sharp shooter", "Score 80% or more on a topic test", marks.some((p) => p >= 80)],
      ["✅", "Assessment passed", "Pass an assessment", passed.length >= 1],
      ["🏆", "Topic master", "Finish every lesson in one topic", topic],
      ["📣", "Spread the word", "Share Ascendant with a friend", shared],
    ];
    return { points, run, badges };
  }

  function card(...args) {
    const { points, run, badges } = stats(...args);
    let i = LEVELS.length - 1;
    while (points < LEVELS[i][0]) i--;
    const [from, name] = LEVELS[i], next = LEVELS[i + 1];
    const width = next ? Math.round((100 * (points - from)) / (next[0] - from)) : 100;
    const got = badges.filter((b) => b[3]).length;
    return `<section class="card block rewards" id="rewards">
      <div class="row"><h3>Level ${i + 1} · ${name}</h3><span class="rw-streak">${run.now ? `🔥 ${run.now} day streak` : "Start a streak today"}</span></div>
      <div class="bar2" role="progressbar" aria-label="Points towards the next level" aria-valuenow="${width}" aria-valuemin="0" aria-valuemax="100"><i style="width:${width}%"></i></div>
      <p class="hint">${next ? `${points} of ${next[0]} points to level ${i + 2}` : `${points} points, the top level`}. Lesson 10, topic test 20 (30 for 70% or more), assessment pass 20.</p>
      <p class="rw-title"><b>Badges</b> <span class="hint">${got} of ${badges.length}</span></p>
      <ul class="rw-badges">${badges.map(([icon, label, how, on]) => `<li class="${on ? "on" : ""}" title="${how}"><span aria-hidden="true">${icon}</span><b>${label}</b><small>${on ? "Earned" : how}</small></li>`).join("")}</ul>
      <p class="rw-share"><button type="button" class="btn ghost" data-share>Share Ascendant</button> <span class="hint" aria-live="polite"></span></p></section>`;
  }

  // The site cannot tell whether a share was sent, so tapping Share (on this device) is enough for the badge.
  document.addEventListener("click", async (e) => {
    const b = e.target.closest("#rewards [data-share]");
    if (!b) return;
    const url = window.Site.base, note = b.parentElement.querySelector(".hint");
    try {
      if (navigator.share) await navigator.share({ title: "Ascendant", text: "Interactive Cambridge IGCSE and A-Level lessons", url });
      else { await navigator.clipboard.writeText(url); note.textContent = "Link copied. Paste it to a friend."; }
    } catch (err) { return; }
    try { localStorage.setItem(SHARED, "1"); } catch (err) {}
    const li = document.querySelector("#rewards .rw-badges li:last-child");
    li.classList.add("on"); li.querySelector("small").textContent = "Earned";
  });

  window.Rewards = { card };
})();
