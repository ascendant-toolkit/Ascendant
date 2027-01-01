// Admin-only newsletter sending through Resend. Actions: preview (returns the HTML), test (emails the admin who asked),
// send (emails the next batch of subscribers who have not had this issue).
// Secrets: RESEND_API_KEY, NOTIFY_FROM, SITE_URL (optional). Deploy with verify_jwt on.
import { createClient } from "npm:@supabase/supabase-js@2";
import { render } from "./render.ts";
import { joinCard, personalCard, sample, type Student } from "./personal.ts";

const BATCH = 100; // Resend's batch limit, and the free plan's daily limit
const cors = {
  "Access-Control-Allow-Origin": "*",
  "Access-Control-Allow-Headers": "authorization, x-client-info, apikey, content-type",
  "Access-Control-Allow-Methods": "POST, OPTIONS",
};
const json = (body: unknown, status = 200) =>
  new Response(JSON.stringify(body), { status, headers: { ...cors, "Content-Type": "application/json" } });
const db = createClient(Deno.env.get("SUPABASE_URL")!, Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!, { auth: { persistSession: false } });
const site = () => Deno.env.get("SITE_URL") ?? "https://ascendant.academy";

// The lesson list the site is using, filtered the way app.js filters it.
async function catalogue() {
  const cat = await (await fetch(`${site()}/assets/catalog.json`)).json();
  const roles = await all("artifact_roles", "slug,role", "slug");
  roles.forEach((r) => { if (cat.artifacts[r.slug]) cat.artifacts[r.slug].role = r.role; });
  // deno-lint-ignore no-explicit-any
  Object.values(cat.courses).forEach((c: any) => {
    const seen = new Set<string>();
    // deno-lint-ignore no-explicit-any
    c.groups.forEach((g: any) => g.chapters.forEach((ch: any) => { ch.slugs = (ch.all || ch.slugs).filter((s: string) => cat.artifacts[s]?.role === "review"); ch.slugs.forEach((s: string) => seen.add(s)); }));
    c.slugs = [...seen];
  });
  Object.keys(cat.artifacts).forEach((s) => { if (cat.artifacts[s].role === "hidden") delete cat.artifacts[s]; });
  return cat;
}

// every matching row, past the API's 1000 row page
async function all(table: string, columns: string, order: string, filter?: [string, string[]]) {
  // deno-lint-ignore no-explicit-any
  const rows: any[] = [];
  for (let from = 0; ; from += 1000) {
    let q = db.from(table).select(columns).order(order).range(from, from + 999);
    if (filter) q = q.in(filter[0], filter[1]);
    const { data, error } = await q;
    if (error) throw error;
    rows.push(...data);
    if (data.length < 1000) return rows;
  }
}

// The personal card for each address: progress for students who want it, a sign-up nudge for people with no account.
async function cards(emails: string[], since: number) {
  const out = new Map<string, string>();
  const [subs, byMain, bySecond, admins, teachers, schoolTeachers] = await Promise.all([
    all("newsletter_subs", "email,personal", "email", ["email", emails]),
    all("profiles", "email,email2,name,subjects", "email", ["email", emails]),
    all("profiles", "email,email2,name,subjects", "email", ["email2", emails]),
    all("admins", "email", "email", ["email", emails]),
    all("teachers", "email", "email", ["email", emails]),
    all("school_teachers", "email", "email", ["email", emails]),
  ]);
  const staff = new Set([...admins, ...teachers, ...schoolTeachers].map((r) => r.email));
  const wants = new Set(subs.filter((s) => s.personal).map((s) => s.email));
  const profile = new Map([...bySecond.map((p) => [p.email2, p] as const), ...byMain.map((p) => [p.email, p] as const)]);
  emails.filter((e) => !profile.has(e) && !staff.has(e)).forEach((e) => out.set(e, joinCard()));
  const students = emails.filter((e) => profile.has(e) && !staff.has(e) && wants.has(e));
  if (!students.length) return out;

  const keys = [...new Set(students.map((e) => profile.get(e)!.email))];
  const [cat, progress, attempts, tests, titles, tips, refs] = await Promise.all([
    catalogue(),
    all("progress", "email,slug,done_at", "done_at", ["email", keys]),
    all("assessment_attempts", "email,slug,pct,submitted_at,reset_at", "id", ["email", keys]),
    all("test_attempts", "email,test_id,pct,finalized_at", "id", ["email", keys]),
    all("topic_tests", "id,title", "id"),
    all("tip_answers", "email,day", "day", ["email", keys]),
    all("referrals", "email,shared_at", "email", ["email", keys]),
  ]);
  const title = new Map(titles.map((t) => [t.id, t.title]));
  const ids = new Set<string>(title.keys());
  for (const email of students) {
    const p = profile.get(email)!, mine = (r: { email: string }) => r.email === p.email;
    const student: Student = {
      name: p.name, subjects: p.subjects, shared: !!refs.find(mine)?.shared_at,
      tipDays: tips.filter(mine).map((r) => r.day),
      lessons: progress.filter(mine).map((r) => ({ slug: r.slug, at: r.done_at })),
      attempts: attempts.filter((r) => mine(r) && !r.reset_at).map((r) => ({ slug: r.slug, pct: r.pct, at: r.submitted_at })),
      tests: tests.filter((r) => mine(r) && r.finalized_at && title.has(r.test_id)).map((r) => ({ test: r.test_id, title: title.get(r.test_id)!, pct: r.pct, at: r.finalized_at })),
    };
    out.set(email, personalCard(student, cat, ids, since));
  }
  return out;
}

async function sampleCard() {
  const cat = await catalogue(), s = sample(cat);
  return personalCard(s.student, cat, s.testIds, Date.now() - 30 * 864e5);
}

const mail = (to: string, subject: string, body: string, token: string, personal = "") => {
  const off = `${site()}/unsubscribe/?t=${token}`;
  return {
    from: Deno.env.get("NOTIFY_FROM"), to: [to], subject, html: render(body, off, Date.now(), personal),
    reply_to: "support@ascendant.academy", headers: { "List-Unsubscribe": `<${off}>` },
  };
};
const resend = (path: string, body: unknown) =>
  fetch(`https://api.resend.com${path}`, {
    method: "POST",
    headers: { Authorization: `Bearer ${Deno.env.get("RESEND_API_KEY")}`, "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });

Deno.serve(async (req) => {
  if (req.method === "OPTIONS") return new Response("ok", { headers: cors });
  if (req.method !== "POST") return json({ error: "Method not allowed" }, 405);
  try {
    const me = createClient(Deno.env.get("SUPABASE_URL")!, Deno.env.get("SUPABASE_ANON_KEY")!, {
      auth: { persistSession: false }, global: { headers: { Authorization: req.headers.get("Authorization") ?? "" } },
    });
    const [{ data: admin }, { data: who }] = await Promise.all([
      me.rpc("is_admin"), me.auth.getUser((req.headers.get("Authorization") ?? "").replace("Bearer ", "")),
    ]);
    if (!admin || !who?.user?.email) return json({ error: "Admin only" }, 403);
    const { action, subject, body, id } = await req.json();

    if (action === "preview") return json({ html: render(String(body ?? ""), `${site()}/unsubscribe/`, Date.now(), await sampleCard()) });
    if (action === "test") {
      const r = await resend("/emails", mail(who.user.email, `Test: ${subject}`, String(body ?? ""), "test", await sampleCard()));
      return r.ok ? json({ to: who.user.email }) : json({ error: `Resend refused it: ${await r.text()}` }, 502);
    }
    if (action !== "send") return json({ error: "Unknown action" }, 400);

    const { data: issue } = await db.from("newsletter_issues").select("*").eq("id", id).maybeSingle();
    if (!issue) return json({ error: "Save the issue first" }, 400);
    const { data: batch, error } = await db.rpc("news_claim", { _issue: id, _n: BATCH });
    if (error) throw error;
    if (!batch?.length) return json({ sent: 0 });
    // "since the last issue": the send before this one, else the past month
    const { data: prev } = await db.from("newsletter_issues").select("sent_at").neq("id", id).not("sent_at", "is", null).order("sent_at", { ascending: false }).limit(1);
    const since = prev?.[0] ? Date.parse(prev[0].sent_at) : Date.now() - 30 * 864e5;
    let r: Response;
    try {
      const mine = await cards(batch.map((s: any) => s.email), since);
      r = await resend("/emails/batch", batch.map((s: any) => mail(s.email, issue.subject, issue.body, s.token, mine.get(s.email))));
    } catch (e) {
      console.error(e);
      r = new Response("could not build the emails", { status: 500 });
    }
    if (!r.ok) {
      // nothing went out: release the claim so the next try includes them
      await db.from("newsletter_sends").delete().eq("issue_id", id).in("email", batch.map((s: any) => s.email));
      return json({ error: `Resend refused it: ${await r.text()}` }, 502);
    }
    if (!issue.sent_at) await db.from("newsletter_issues").update({ sent_at: new Date().toISOString() }).eq("id", id);
    return json({ sent: batch.length });
  } catch (e) {
    console.error(e);
    return json({ error: "Something went wrong" }, 500);
  }
});
