// The "For you" card: a subscriber's own progress and up to three next steps, by fixed rules.
// The scoring mirrors assets/rewards.js (personal.test.mjs checks they agree). Days are Vietnam time.
const SITE = "https://ascendant.academy";
const DAY = 864e5, TZ = 7 * 36e5;
const LEVELS: [number, string][] = [[0, "Starter"], [50, "Explorer"], [150, "Learner"], [300, "Analyst"], [500, "Strategist"], [800, "Specialist"], [1200, "Expert"], [1800, "Master"]];
const INK = "#0f172a", MUTED = "#5b6478", BORDER = "#e6e9f0", BG = "#f4f6fa", BLUE = "#3b5bdb";

export type Student = {
  name: string; subjects: string[]; shared: boolean; tipDays: string[];
  lessons: { slug: string; at: string }[];
  attempts: { slug: string; pct: number; at: string }[];
  tests: { test: string; title: string; pct: number; at: string }[];
};
// deno-lint-ignore no-explicit-any
export type Catalog = any;

const dayNo = (t: string | number) => Math.floor((new Date(t).getTime() + TZ) / DAY);
const weekday = (n: number) => (n + 4) % 7; // 0 = Sunday
const week = (n: number) => n - ((weekday(n) + 6) % 7);

export function stats(s: Student, catalog: Catalog, now = Date.now()) {
  const lessons = s.lessons.filter((l) => catalog.artifacts[l.slug]);
  const passed = s.attempts.filter((a) => catalog.artifacts[a.slug] && a.pct >= (catalog.assessed?.[a.slug]?.pass ?? 80));
  const best: Record<string, number> = {};
  s.tests.forEach((t) => { best[t.test] = Math.max(best[t.test] ?? 0, t.pct); });
  const marks = Object.values(best);
  const tips = [...new Set(s.tipDays)].map((d) => `${d}T05:00:00Z`);
  const today = dayNo(now), thisWeek = week(today);
  let bonus = 0;
  const quests = ([
    ["Finish 3 lessons", 3, 30, lessons.map((l) => l.at)],
    ["Score 70% or more on a topic test", 1, 40, s.tests.filter((t) => t.pct >= 70).map((t) => t.at)],
    ["Answer 5 daily tips", 5, 20, tips],
  ] as [string, number, number, string[]][]).map(([label, target, worth, dates]) => {
    const per: Record<number, number> = {};
    dates.forEach((d) => { const w = week(dayNo(d)); per[w] = (per[w] || 0) + 1; });
    bonus += worth * Object.values(per).filter((n) => n >= target).length;
    return { label, target, n: Math.min(target, per[thisWeek] || 0) };
  });
  const points = bonus + tips.length * 5 + lessons.length * 10 + passed.length * 20 + marks.reduce((n, p) => n + (p >= 70 ? 30 : 20), 0);

  // days in a row with some work; a quiet weekend or an unfinished today does not break a run
  const worked = new Set([...lessons, ...s.attempts, ...s.tests].map((x) => dayNo(x.at)).concat(tips.map(dayNo)));
  let run = 0, record = 0;
  for (let d = worked.size ? Math.min(...worked) : today + 1; d <= today; d++) {
    if (worked.has(d)) record = Math.max(record, ++run);
    else if (weekday(d) % 6 && d !== today) run = 0;
  }
  const done = new Set(lessons.map((l) => l.slug));
  const topic = s.subjects.some((k) => catalog.courses[k]?.groups.some((g: Catalog) => {
    const slugs = g.chapters.flatMap((c: Catalog) => c.slugs);
    return slugs.length && slugs.every((x: string) => done.has(x));
  }));
  const badges = [lessons.length >= 1, lessons.length >= 10, lessons.length >= 50, record >= 3, record >= 10, marks.length >= 1,
    marks.some((p) => p >= 80), passed.length >= 1, topic, s.shared].filter(Boolean).length;
  let level = LEVELS.length - 1;
  while (points < LEVELS[level][0]) level--;
  return { points, run, record, badges, quests, level: level + 1, levelName: LEVELS[level][1], done };
}

export type Step = { text: string; url: string };

export function nextSteps(s: Student, catalog: Catalog, testIds: Set<string>, now = Date.now()): Step[] {
  const { done, quests } = stats(s, catalog, now);
  const steps: Step[] = [];
  const best: Record<string, { pct: number; title: string }> = {};
  s.tests.forEach((t) => { if (!best[t.test] || t.pct > best[t.test].pct) best[t.test] = t; });
  const weak = Object.entries(best).filter(([, t]) => t.pct < 70).sort((a, b) => a[1].pct - b[1].pct)[0];
  if (weak) steps.push({ text: `Have another go at the ${weak[1].title} test (best so far ${weak[1].pct}%).`, url: `${SITE}/${weak[0]}/` });

  const chapters: Catalog[] = s.subjects.flatMap((k) => (catalog.courses[k]?.groups ?? []).flatMap((g: Catalog) => g.chapters));
  const ready = chapters.find((c) => c.slugs.length && c.slugs.every((x: string) => done.has(x)) && testIds.has(c.url.replace(/\/$/, "")) && !best[c.url.replace(/\/$/, "")]);
  if (ready) steps.push({ text: `You have finished the lessons for ${ready.label} ${ready.title}. Try its topic test.`, url: `${SITE}/${ready.url}` });

  // carry on in the subject they last worked in
  const last = [...s.lessons].sort((a, b) => b.at.localeCompare(a.at)).map((l) => l.slug);
  const current = s.subjects.find((k) => catalog.courses[k]?.slugs.includes(last.find((x) => catalog.courses[k].slugs.includes(x)))) ?? s.subjects[0];
  const next = (catalog.courses[current]?.groups ?? []).flatMap((g: Catalog) => g.chapters).find((c: Catalog) => c.slugs.some((x: string) => !done.has(x)));
  const lesson = next && catalog.artifacts[next.slugs.find((x: string) => !done.has(x))];
  if (lesson) steps.push({ text: `Next lesson: ${lesson.title}.`, url: `${SITE}/${next.url}` });

  const close = quests.filter((q) => q.n > 0 && q.n < q.target).sort((a, b) => (a.target - a.n) - (b.target - b.n))[0];
  if (close) steps.push({ text: `${close.target - close.n} more to complete this week's quest "${close.label}".`, url: `${SITE}/dashboard/` });
  return steps.slice(0, 3);
}

const esc = (v: string) => v.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
const link = (url: string) => `${esc(url)}?utm_source=newsletter&amp;utm_medium=email`;
const tile = (value: string | number, label: string) =>
  `<td width="33%" valign="top" style="padding:4px"><div style="background:${BG};border-radius:10px;padding:12px 6px;text-align:center">` +
  `<div style="font-size:24px;font-weight:800;color:${INK};line-height:1.1">${value}</div><div style="font-size:11px;color:${MUTED};margin-top:4px">${label}</div></div></td>`;

const card = (label: string, title: string, inner: string) =>
  `<tr><td style="padding:0 16px 16px"><table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:#ffffff;border:2px solid ${BLUE};border-radius:12px">` +
  `<tr><td style="padding:20px 20px 14px;font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif">` +
  `<div style="font-size:11px;letter-spacing:.12em;text-transform:uppercase;font-weight:700;color:${BLUE};margin-bottom:6px">${label}</div>` +
  `<h2 style="margin:0 0 12px;font-size:20px;font-weight:800;color:${INK}">${esc(title)}</h2>${inner}</td></tr></table></td></tr>`;

export function personalCard(s: Student, catalog: Catalog, testIds: Set<string>, since: number, now = Date.now()): string {
  const st = stats(s, catalog, now);
  const fresh = <T extends { at: string }>(list: T[]) => list.filter((x) => new Date(x.at).getTime() > since);
  const lessons = s.lessons.filter((l) => catalog.artifacts[l.slug]);
  const recent = fresh(lessons).length;
  const scores = [...s.tests.map((t) => ({ name: `${t.title} test`, pct: t.pct, at: t.at })),
    ...s.attempts.filter((a) => catalog.artifacts[a.slug]).map((a) => ({ name: `${catalog.artifacts[a.slug].title} assessment`, pct: a.pct, at: a.at }))]
    .sort((a, b) => b.at.localeCompare(a.at)).slice(0, 3);
  const steps = nextSteps(s, catalog, testIds, now);
  const row = (cells: string) => `<table role="presentation" width="100%" cellpadding="0" cellspacing="0">${cells}</table>`;
  const head = (words: string) => `<p style="margin:14px 0 6px;font-size:14px;font-weight:800;color:${INK}">${words}</p>`;

  let html = row(`<tr>${tile(lessons.length, "Lessons finished")}${tile(st.points, `Points · level ${st.level}`)}${tile(st.run, "Day streak")}</tr>`);
  const note = recent ? `${recent} lesson${recent === 1 ? "" : "s"} since the last issue.`
    : fresh(s.attempts).length || fresh(s.tests).length ? "" : "A quiet spell. One short lesson is an easy way back in.";
  html += `<p style="margin:8px 0 0;font-size:13px;color:${MUTED}">${note} ${st.levelName}, ${st.badges} of 10 badges.</p>`;
  if (scores.length) html += head("Latest scores") + row(scores.map((x) =>
    `<tr><td style="padding:6px 0;border-top:1px solid ${BORDER};font-size:14px;color:${INK}">${esc(x.name)}</td>` +
    `<td align="right" style="padding:6px 0;border-top:1px solid ${BORDER};font-size:14px;font-weight:800;color:${INK}">${x.pct}%</td></tr>`).join(""));
  if (steps.length) html += head("Your next steps") + `<ul style="margin:0 0 8px;padding-left:20px;font-size:14px;line-height:1.6;color:${INK}">` +
    steps.map((x) => `<li style="margin:0 0 6px"><a href="${link(x.url)}" style="color:${BLUE}">${esc(x.text)}</a></li>`).join("") + "</ul>";
  return card("For you", `Your progress, ${s.name.trim().split(/\s+/)[0]}`, html);
}

export const joinCard = () => card("For you", "See your own progress here",
  `<p style="margin:0 0 8px;font-size:14px;line-height:1.6;color:${INK}">With a free account, this space can show your lessons, scores and next steps. ` +
  `<a href="${link(SITE + "/profile/")}" style="color:${BLUE}">Create a free account</a>.</p>`);

// a made-up student, for the editor's preview and test sends
export function sample(catalog: Catalog, now = Date.now()) {
  const ago = (n: number) => new Date(now - n * DAY).toISOString();
  const groups = catalog.courses["a-econ"].groups, slugs: string[] = groups[0].chapters.slice(0, 5).flatMap((c: Catalog) => c.slugs);
  const ids = groups[0].chapters.slice(0, 5).map((c: Catalog) => c.url.replace(/\/$/, ""));
  const student: Student = {
    name: "Sam (sample student)", subjects: ["a-econ"], shared: false,
    tipDays: [1, 2, 3].map((n) => ago(n).slice(0, 10)),
    lessons: slugs.map((slug, i) => ({ slug, at: ago(slugs.length - i) })),
    attempts: [],
    tests: [{ test: ids[0], title: groups[0].chapters[0].title, pct: 85, at: ago(6) }, { test: ids[1], title: groups[0].chapters[1].title, pct: 55, at: ago(2) }],
  };
  return { student, testIds: new Set<string>(ids) };
}
