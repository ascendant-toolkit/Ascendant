// Admin-only Paddle changes from the Access panel. One action for now:
//   swap: move a paying student's subscription from one subject to another at the same tier and billing period.
//         Paddle's subscription item is replaced without a charge (every subject costs the same at a given tier), then
//         the paid entitlement moves to the new subject with the same dates. Renewals then bill and grant the new subject.
// Secrets: PADDLE_API_KEY (needs Subscriptions read AND write), PADDLE_ENV. Deploy with verify_jwt on.
import { createClient } from "npm:@supabase/supabase-js@2";

const cors = {
  "Access-Control-Allow-Origin": "*",
  "Access-Control-Allow-Headers": "authorization, x-client-info, apikey, content-type",
  "Access-Control-Allow-Methods": "POST, OPTIONS",
};
const json = (body: unknown, status = 200) =>
  new Response(JSON.stringify(body), { status, headers: { ...cors, "Content-Type": "application/json" } });

const db = createClient(Deno.env.get("SUPABASE_URL")!, Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!, { auth: { persistSession: false } });
const anon = createClient(Deno.env.get("SUPABASE_URL")!, Deno.env.get("SUPABASE_ANON_KEY")!, { auth: { persistSession: false } });
const api = () => (Deno.env.get("PADDLE_ENV") === "live" ? "https://api.paddle.com" : "https://sandbox-api.paddle.com");
const paddle = (path: string, init: RequestInit = {}) =>
  fetch(`${api()}${path}`, { ...init, headers: { Authorization: `Bearer ${Deno.env.get("PADDLE_API_KEY")}`, "Content-Type": "application/json" } });
const SUBJECTS = ["ig-econ", "ig-cs", "a-econ", "a-cs"];

async function swap(email: string, from: string, to: string) {
  if (!SUBJECTS.includes(from) || !SUBJECTS.includes(to) || from === to) return json({ error: "Choose two different subjects" }, 400);
  const [{ data: ent }, { data: clash }] = await Promise.all([
    db.from("entitlements").select("*").eq("email", email).eq("product", from).eq("source", "payment").maybeSingle(),
    db.from("entitlements").select("email").eq("email", email).eq("product", to).eq("source", "payment").maybeSingle(),
  ]);
  if (!ent) return json({ error: "They are not paying for that subject" }, 400);
  if (clash) return json({ error: "They already pay for the new subject" }, 400);

  const { data: pays } = await db.from("payments").select("*").eq("email", email).eq("product", from).eq("status", "granted")
    .not("customer_id", "is", null).order("created_at", { ascending: false }).limit(1);
  const pay = pays?.[0];
  if (!pay) return json({ error: "No Paddle payment found for that subject" }, 400);
  const { data: oldPrice } = await db.from("paddle_prices").select("*").eq("price_id", pay.price_id).maybeSingle();
  if (!oldPrice) return json({ error: "Unknown Paddle price on their last payment" }, 400);
  const { data: newPrice } = await db.from("paddle_prices").select("*").eq("product", to).eq("tier", oldPrice.tier)
    .eq("period", oldPrice.period).eq("kind", "student").maybeSingle();
  if (!newPrice) return json({ error: "No matching price for the new subject" }, 400);

  const sr = await paddle(`/subscriptions?customer_id=${pay.customer_id}&status=active,trialing,past_due,paused&price_id=${pay.price_id}`);
  if (!sr.ok) return json({ error: `Paddle would not list subscriptions (${sr.status}). Check the API key has Subscriptions read.` }, 502);
  const sub = ((await sr.json()).data ?? []).find((s: any) => s.items.some((i: any) => i.price.id === pay.price_id));
  let moved = "no live subscription (access moved only)";
  if (sub) {
    const items = sub.items.map((i: any) => ({ price_id: i.price.id === pay.price_id ? newPrice.price_id : i.price.id, quantity: i.quantity }));
    const ur = await paddle(`/subscriptions/${sub.id}`, { method: "PATCH", body: JSON.stringify({ items, proration_billing_mode: "do_not_bill" }) });
    if (!ur.ok) {
      const t = (await ur.text()).slice(0, 300);
      return json({ error: ur.status === 403 ? "Paddle refused: the API key needs Subscriptions write permission" : `Paddle refused the change (${ur.status}): ${t}` }, 502);
    }
    moved = `subscription ${sub.id} now bills ${to}`;
  }

  // Paddle has changed, so move access to match: same tier, plan and dates on the new subject.
  const note = `Swapped from ${from} by admin ${new Date().toISOString().slice(0, 10)}`;
  const { error: ie } = await db.from("entitlements").insert({ ...ent, product: to, note });
  if (ie) return json({ error: `Paddle changed but access did not move: ${ie.message}. Fix it in the Access panel.` }, 500);
  await db.from("entitlements").delete().eq("email", email).eq("product", from).eq("source", "payment");
  // Earlier payments now belong to the new subject, so a refund of one of them ends the right access.
  await db.from("payments").update({ product: to, note }).eq("email", email).eq("product", from).eq("status", "granted");
  return json({ ok: true, moved });
}

Deno.serve(async (req) => {
  if (req.method === "OPTIONS") return new Response("ok", { headers: cors });
  if (req.method !== "POST") return json({ error: "method" }, 405);
  const token = (req.headers.get("Authorization") ?? "").replace(/^Bearer\s+/i, "");
  const { data: { user } } = await anon.auth.getUser(token);
  const me = user?.email?.trim().toLowerCase();
  if (!me) return json({ error: "Sign in first" }, 401);
  const { data: admin } = await db.from("admins").select("email").eq("email", me).maybeSingle();
  if (!admin) return json({ error: "Admins only" }, 403);
  try {
    const b = await req.json();
    if (b.action === "swap") return await swap(String(b.email || "").toLowerCase(), b.from, b.to);
    return json({ error: "Unknown action" }, 400);
  } catch (e) {
    console.error(e);
    return json({ error: String(e?.message || e) }, 500);
  }
});
