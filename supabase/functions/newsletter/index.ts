// Admin-only newsletter sending through Resend. Actions: preview (returns the HTML), test (emails the admin who asked),
// send (emails the next batch of subscribers who have not had this issue).
// Secrets: RESEND_API_KEY, NOTIFY_FROM, SITE_URL (optional). Deploy with verify_jwt on.
import { createClient } from "npm:@supabase/supabase-js@2";
import { render } from "./render.ts";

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

const mail = (to: string, subject: string, body: string, token: string) => {
  const off = `${site()}/unsubscribe/?t=${token}`;
  return {
    from: Deno.env.get("NOTIFY_FROM"), to: [to], subject, html: render(body, off),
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

    if (action === "preview") return json({ html: render(String(body ?? ""), `${site()}/unsubscribe/`) });
    if (action === "test") {
      const r = await resend("/emails", mail(who.user.email, `Test: ${subject}`, String(body ?? ""), "test"));
      return r.ok ? json({ to: who.user.email }) : json({ error: `Resend refused it: ${await r.text()}` }, 502);
    }
    if (action !== "send") return json({ error: "Unknown action" }, 400);

    const { data: issue } = await db.from("newsletter_issues").select("*").eq("id", id).maybeSingle();
    if (!issue) return json({ error: "Save the issue first" }, 400);
    const { data: batch, error } = await db.rpc("news_claim", { _issue: id, _n: BATCH });
    if (error) throw error;
    if (!batch?.length) return json({ sent: 0 });
    const r = await resend("/emails/batch", batch.map((s: any) => mail(s.email, issue.subject, issue.body, s.token)));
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
