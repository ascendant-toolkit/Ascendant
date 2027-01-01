// Run with: TZ=Asia/Ho_Chi_Minh node --test supabase/functions/newsletter/*.test.mjs
import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { stats, personalCard, sample } from "./personal.ts";

const catalog = JSON.parse(readFileSync(new URL("../../../docs/assets/catalog.json", import.meta.url)));
Object.values(catalog.courses).forEach((c) => { c.slugs = [...new Set(c.groups.flatMap((g) => g.chapters.flatMap((ch) => ch.slugs)))]; });
const window = { Site: {} };
new Function("window", "document", readFileSync(new URL("../../../assets/rewards.js", import.meta.url), "utf8"))(window, { addEventListener() {} });

test("same points, streak, badges and quests as the dashboard", () => {
  const { student: s } = sample(catalog);
  s.attempts = [{ slug: "as-comparative-advantage", pct: 90, at: new Date(Date.now() - 20 * 864e5).toISOString() }];
  const ours = stats(s, catalog);
  const site = window.Rewards.stats({ subjects: s.subjects }, new Map(s.lessons.map((l) => [l.slug, l.at])), s.attempts, s.tests, catalog, s.tipDays, null);
  assert.equal(ours.points, site.points);
  assert.deepEqual([ours.run, ours.record], [site.run.now, site.run.best]);
  assert.equal(ours.badges, site.badges.filter((b) => b[3]).length);
  assert.deepEqual(ours.quests.map((q) => q.n), site.week.map((q) => q.n));
});

test("card shows scores and next steps, and escapes the name", () => {
  const { student, testIds } = sample(catalog);
  const h = personalCard({ ...student, name: "<b>Al" }, catalog, testIds, 0);
  assert.match(h, /Your progress, &lt;b&gt;Al/);
  assert.match(h, /Latest scores[\s\S]*55%[\s\S]*Your next steps[\s\S]*best so far 55%[\s\S]*Next lesson: /);
  const empty = personalCard({ ...student, lessons: [], tests: [], tipDays: [] }, catalog, testIds, 0);
  assert.match(empty, /A quiet spell/);
  assert.ok(!empty.includes("Latest scores"));
});
