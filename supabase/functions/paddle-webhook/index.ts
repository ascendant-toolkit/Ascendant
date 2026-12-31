// Paddle Billing webhook: turns a paid transaction into an entitlement, and a full refund into a revoke.
// Secrets (supabase secrets set ...): PADDLE_WEBHOOK_SECRET, PADDLE_API_KEY, PADDLE_ENV (sandbox|live), SITE_URL.
// RESEND_API_KEY, NOTIFY_TO and NOTIFY_FROM (shared with contact-notify) email the admin about needs_setup payments.
// SUPABASE_URL, SUPABASE_ANON_KEY and SUPABASE_SERVICE_ROLE_KEY are provided by the platform.
// Deploy with verify_jwt off: Paddle cannot send a Supabase JWT, the signature check below is the authentication.
import { createClient } from "npm:@supabase/supabase-js@2";
import { licenceFor, mergeLicence } from "./licence.ts";
import { reward, withdraw, type Deps } from "./referral.ts";

const GRACE_MS = 3 * 24 * 3600 * 1000; // covers renewal webhooks arriving a little after the period ends

const db = createClient(Deno.env.get("SUPABASE_URL")!, Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!, {
  auth: { persistSession: false },
});
const anon = createClient(Deno.env.get("SUPABASE_URL")!, Deno.env.get("SUPABASE_ANON_KEY")!, {
  auth: { persistSession: false },
});

async function verify(raw: string, header: string | null): Promise<boolean> {
  const secret = Deno.env.get("PADDLE_WEBHOOK_SECRET");
  if (!secret || !header) return false;
  const parts = Object.fromEntries(header.split(";").map((p) => p.split("=") as [string, string]));
  const ts = parts.ts, h1 = parts.h1;
  if (!ts || !h1 || Math.abs(Date.now() / 1000 - Number(ts)) > 300) return false;
  const key = await crypto.subtle.importKey("raw", new TextEncoder().encode(secret), { name: "HMAC", hash: "SHA-256" }, false, ["sign"]);
  const sig = new Uint8Array(await crypto.subtle.sign("HMAC", key, new TextEncoder().encode(`${ts}:${raw}`)));
  const want = Array.from(sig, (b) => b.toString(16).padStart(2, "0")).join("");
  if (want.length !== h1.length) return false;
  let diff = 0; // constant-time compare
  for (let i = 0; i < want.length; i++) diff |= want.charCodeAt(i) ^ h1.charCodeAt(i);
  return diff === 0;
}

async function paddleCustomer(id: string): Promise<{ email: string; name: string | null }> {
  const base = Deno.env.get("PADDLE_ENV") === "live" ? "https://api.paddle.com" : "https://sandbox-api.paddle.com";
  const r = await fetch(`${base}/customers/${id}`, { headers: { Authorization: `Bearer ${Deno.env.get("PADDLE_API_KEY")}` } });
  if (!r.ok) throw new Error(`Paddle customer lookup failed: ${r.status}`);
  const { data } = await r.json();
  return { email: String(data.email).trim().toLowerCase(), name: data.name ?? null };
}

const esc = (s: string) => s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");

// Records a payment that was taken but not fulfilled, and tells the admin: otherwise the buyer pays and gets nothing unnoticed.
async function needsSetup(row: any) {
  const { data, error } = await db.from("payments")
    .upsert({ ...row, status: "needs_setup" }, { onConflict: "txn_id", ignoreDuplicates: true }).select("txn_id");
  if (error) throw error;
  if (data?.length) await alertAdmin(row); // empty on a redelivery, so each payment alerts once
}

// Never throws: the payment is already recorded, and a mail problem must not make Paddle redeliver it.
async function alertAdmin(row: any) {
  try {
    const to = (Deno.env.get("NOTIFY_TO") ?? "").split(",").map((s) => s.trim()).filter(Boolean);
    const money = new Intl.NumberFormat("en", { style: "currency", currency: row.currency || "USD" });
    const amount = money.format(Number(row.amount) / 10 ** money.resolvedOptions().maximumFractionDigits!); // Paddle sends the smallest unit
    const res = await fetch("https://api.resend.com/emails", {
      method: "POST",
      signal: AbortSignal.timeout(3000),
      headers: { Authorization: `Bearer ${Deno.env.get("RESEND_API_KEY")}`, "Content-Type": "application/json" },
      body: JSON.stringify({
        from: Deno.env.get("NOTIFY_FROM") ?? "Ascendant <onboarding@resend.dev>",
        to,
        reply_to: row.email,
        subject: `Action needed: payment not set up (${amount})`,
        html: `<p><b>A payment was taken but access was not set up automatically.</b></p>` +
          `<p>Buyer: ${esc(row.email)}<br>Amount: ${esc(amount)}<br>Paddle transaction: ${esc(row.txn_id)}<br>Reason: ${esc(row.note ?? "-")}</p>` +
          `<p>Set up their access by hand, or refund the payment in Paddle. Replying to this email writes to the buyer.</p>`,
      }),
    });
    if (!res.ok) console.error("needs_setup alert failed", res.status, await res.text());
  } catch (e) {
    console.error("needs_setup alert failed", e);
  }
}

// Returns the roster email to attach the entitlement to; creates the login + profile for a brand-new buyer.
async function ensureAccount(email: string, name: string | null): Promise<string> {
  const { data: p } = await db.from("profiles").select("email").or(`email.eq.${email},email2.eq.${email}`).limit(1).maybeSingle();
  if (p) return p.email;
  // The database's gate_signup trigger only lets a login be created when its password matches a roster profile, so the
  // profile goes in first with a throwaway password, the login is created with it, then the password is cleared.
  const tmp = crypto.randomUUID() + crypto.randomUUID();
  const { error: pe } = await db.from("profiles").insert({ email, name: name || email.split("@")[0], subjects: [], password: tmp });
  if (pe) throw pe;
  const { error: ce } = await db.auth.admin.createUser({ email, password: tmp, email_confirm: true, user_metadata: { welcome: true } });
  if (ce && !/already|registered|exists/i.test(ce.message)) {
    await db.from("profiles").delete().eq("email", email); // roll back so a retry starts clean
    throw ce;
  }
  await db.from("profiles").update({ password: "" }).eq("email", email);
  // New buyers set their own password through the normal reset flow.
  const site = Deno.env.get("SITE_URL") ?? "https://ascendant.academy";
  await anon.auth.resetPasswordForEmail(email, { redirectTo: `${site}/profile/` });
  return email;
}

// Teacher plan: a one-teacher "tutor" licence plus the teacher login. Students join free with a class code: they take topic
// tests, assessments and homework, and open lessons through their own plan (student_tier free). Renewals extend it, refunds end it.
async function fulfilTeacher(txn: any, cust: { email: string; name: string | null }, base: any, price: { price_id: string; product: string | null }) {
  const priceId = price.price_id, bought = licenceFor(price.product);
  const email = cust.email;
  const ends = txn.billing_period?.ends_at ? new Date(txn.billing_period.ends_at).getTime() : Date.now() + 31 * 24 * 3600 * 1000;
  const expires = new Date(ends + GRACE_MS).toISOString();
  const hold = (note: string) => needsSetup({ ...base, email, price_id: priceId, note });

  const { data: existing } = await db.from("school_teachers").select("school_id").eq("email", email).maybeSingle();
  if (existing) {
    // Renewal (or a late retry): extend the licence this teacher already holds.
    const { data: sc } = await db.from("schools").select("kind, products, seats, expires_at").eq("id", existing.school_id).maybeSingle();
    const change: Record<string, unknown> = {};
    if (!sc || !sc.expires_at || new Date(sc.expires_at) < new Date(expires)) change.expires_at = expires;
    // Only teacher licences follow the plan bought; school licences are managed by hand.
    if (sc?.kind === "tutor") Object.assign(change, mergeLicence(sc, bought, !sc.expires_at || new Date(sc.expires_at) > new Date()));
    if (Object.keys(change).length) {
      const { error } = await db.from("schools").update(change).eq("id", existing.school_id);
      if (error) throw error;
    }
    await db.from("payments").upsert({ ...base, email, price_id: priceId, status: "granted", note: `school:${existing.school_id}` }, { onConflict: "txn_id" });
    return;
  }

  // An email that is already an admin, co-teacher or student cannot also be a licence teacher: leave it for hand fulfilment.
  // The one exception is a plain free account the buyer made themselves on the sign-up form (no teacher, class, second email
  // or paid plan): they simply become the teacher, keeping their login and any progress.
  const [a, tc, pr] = await Promise.all([
    db.from("admins").select("email").eq("email", email).maybeSingle(),
    db.from("teachers").select("email").eq("email", email).maybeSingle(),
    db.from("profiles").select("email, email2, self_signup, school_id, classes").or(`email.eq.${email},email2.eq.${email}`).limit(1).maybeSingle(),
  ]);
  const heldNote = "Teacher plan: this email already has another account. Set up the licence by hand in the admin Schools tab";
  if (a.data || tc.data) return hold(heldNote);
  let adopt = false;
  if (pr.data) {
    const p = pr.data;
    const { data: pay } = await db.from("entitlements").select("expires_at").eq("email", p.email).eq("source", "payment");
    const paid = (pay ?? []).some((r) => !r.expires_at || new Date(r.expires_at) > new Date());
    if (p.email !== email || !p.self_signup || p.school_id || p.email2 || (p.classes?.length ?? 0) > 0 || paid) return hold(heldNote);
    adopt = true;
  }

  const sid = `tutor-${email.split("@")[0].toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "").slice(0, 24) || "t"}-${txn.id.slice(-6).toLowerCase()}`;
  const name = cust.name || email.split("@")[0];
  const { error: se } = await db.from("schools").insert({ id: sid, name, kind: "tutor", ...bought, tier: "full", student_tier: "free", student_tests: true, expires_at: expires, note: `Paddle ${txn.id}` });
  if (se) throw se;
  if (adopt) {
    // Their login already exists, so no new account or set-password email is needed.
    const { error: ae } = await db.from("school_teachers").insert({ email, school_id: sid, name, password: "" });
    if (ae) { await db.from("schools").delete().eq("id", sid); throw ae; }
    await db.from("payments").upsert({ ...base, email, price_id: priceId, status: "granted", note: `school:${sid}` }, { onConflict: "txn_id" });
    return;
  }
  // Same pattern as new student buyers: gate_signup needs a roster row whose password matches the login being created.
  const tmp = crypto.randomUUID() + crypto.randomUUID();
  const { error: te } = await db.from("school_teachers").insert({ email, school_id: sid, name, password: tmp });
  if (te) { await db.from("schools").delete().eq("id", sid); throw te; }
  const { error: ce } = await db.auth.admin.createUser({ email, password: tmp, email_confirm: true, user_metadata: { welcome: true } });
  if (ce && !/already|registered|exists/i.test(ce.message)) {
    await db.from("school_teachers").delete().eq("email", email);
    await db.from("schools").delete().eq("id", sid); // roll back so a retry starts clean
    throw ce;
  }
  await db.from("school_teachers").update({ password: "" }).eq("email", email);
  await db.from("payments").upsert({ ...base, email, price_id: priceId, status: "granted", note: `school:${sid}` }, { onConflict: "txn_id" });
  const site = Deno.env.get("SITE_URL") ?? "https://ascendant.academy";
  await anon.auth.resetPasswordForEmail(email, { redirectTo: `${site}/profile/` });
}

async function paddleApi(method: string, path: string, body?: unknown): Promise<any> {
  const base = Deno.env.get("PADDLE_ENV") === "live" ? "https://api.paddle.com" : "https://sandbox-api.paddle.com";
  const r = await fetch(base + path, {
    method,
    headers: { Authorization: `Bearer ${Deno.env.get("PADDLE_API_KEY")}`, "Content-Type": "application/json" },
    body: body ? JSON.stringify(body) : undefined,
  });
  if (!r.ok) throw new Error(`Paddle ${method} ${path.split("?")[0]} failed: ${r.status} ${await r.text()}`);
  return (await r.json()).data;
}

async function mail(to: string[], subject: string, html: string) {
  const res = await fetch("https://api.resend.com/emails", {
    method: "POST",
    signal: AbortSignal.timeout(3000),
    headers: { Authorization: `Bearer ${Deno.env.get("RESEND_API_KEY")}`, "Content-Type": "application/json" },
    body: JSON.stringify({ from: Deno.env.get("NOTIFY_FROM") ?? "Ascendant <onboarding@resend.dev>", to, subject, html }),
  });
  if (!res.ok) console.error("mail failed", res.status, await res.text());
}

const referralDeps: Deps = {
  db, paddle: paddleApi, graceMs: GRACE_MS,
  notify: (to, subject, html) => mail([to], subject, html).catch((e) => console.error("mail failed", e)),
  alert: (note) => mail((Deno.env.get("NOTIFY_TO") ?? "").split(",").map((s) => s.trim()).filter(Boolean),
    "Action needed: referral reward", `<p>${esc(note)}</p>`).catch((e) => console.error("mail failed", e)),
};

// Referral work runs after the reply to Paddle and can never fail a payment.
function later(work: () => Promise<void>) {
  const job = work().catch((e) => console.error("referral", e));
  (globalThis as any).EdgeRuntime?.waitUntil(job);
}

async function referralFor(txn: any) {
  const { data: pay } = await db.from("payments").select("email, status").eq("txn_id", txn.id).maybeSingle();
  if (pay?.status === "granted") await reward(referralDeps, txn, pay.email);
}

async function fulfil(txn: any) {
  const items: any[] = txn.items ?? [];
  const ids = items.map((i) => i.price?.id ?? i.price_id).filter(Boolean);
  // Independent lookups run together: Paddle gives up on a delivery after about 5 seconds.
  const [{ data: prices }, cust, { data: prior }] = await Promise.all([
    db.from("paddle_prices").select("*").in("price_id", ids),
    paddleCustomer(txn.customer_id),
    db.from("payments").select("status").eq("txn_id", txn.id).maybeSingle(),
  ]);
  console.log("customer ok");
  const amount = txn.details?.totals?.total, currency = txn.currency_code;
  const base = { txn_id: txn.id, customer_id: txn.customer_id, amount, currency };

  const known = (prices ?? []).filter((p) => p.kind === "student" && p.product);
  const teacherPrice = (prices ?? []).find((p) => p.kind === "teacher");

  if (prior?.status === "refunded") return; // a late retry must not undo a refund
  if (teacherPrice) return await fulfilTeacher(txn, cust, base, teacherPrice);

  if (!known.length || known.length < ids.length) {
    // A price we do not recognise: record it for hand fulfilment rather than guess.
    await needsSetup({ ...base, email: cust.email, price_id: ids.join(","), note: "Unrecognised price id" });
    if (!known.length) return;
  }

  // A teacher or admin login has no student profile to attach a plan to: hold it (and alert) instead of failing on the insert.
  const [ad, co, st] = await Promise.all([
    db.from("admins").select("email").eq("email", cust.email).maybeSingle(),
    db.from("teachers").select("email").eq("email", cust.email).maybeSingle(),
    db.from("school_teachers").select("email").eq("email", cust.email).maybeSingle(),
  ]);
  if (ad.data || co.data || st.data) {
    await needsSetup({ ...base, email: cust.email, price_id: ids.join(","), note: "Student plan bought with a teacher or admin login. Grant access by hand or refund" });
    return;
  }

  // A student who signed up free already has a profile: ensureAccount reuses it, so the plan attaches to the same login.
  const email = await ensureAccount(cust.email, cust.name);
  console.log("account ok");
  const ends = txn.billing_period?.ends_at ? new Date(txn.billing_period.ends_at).getTime() : Date.now() + 31 * 24 * 3600 * 1000;
  const expires = new Date(ends + GRACE_MS).toISOString();

  for (const p of known) {
    // Only the payment row is touched: a gift (manual row) for the same subject sits beside it and access takes the best.
    // Select-then-write rather than upsert, so this works whichever primary key the entitlements table has.
    const { data: cur } = await db.from("entitlements").select("*").eq("email", email).eq("product", p.product).eq("source", "payment").maybeSingle();
    const active = cur && (!cur.expires_at || new Date(cur.expires_at) > new Date());
    const row = {
      plan: p.period === "y" ? "annual" : "monthly", tier: p.tier,
      starts_at: active ? cur.starts_at : new Date().toISOString(), expires_at: expires, note: `Paddle ${txn.id}`,
    };
    const [{ error }, { error: perr }] = await Promise.all([
      cur ? db.from("entitlements").update(row).eq("email", email).eq("product", p.product).eq("source", "payment")
          : db.from("entitlements").insert({ email, product: p.product, source: "payment", ...row }),
      db.from("payments").upsert({ ...base, email, price_id: p.price_id, product: p.product, tier: p.tier, status: "granted" },
        { onConflict: "txn_id" }),
    ]);
    if (error) throw error;
    if (perr) throw perr;
  }
}

async function refund(adj: any) {
  if (adj.action !== "refund" || adj.status !== "approved") return;
  // Paddle can label a refund of the whole amount "partial" at adjustment level when it was raised per item, so also
  // accept an adjustment whose items are all full.
  const items: any[] = adj.items ?? [];
  if (adj.type !== "full" && !(items.length && items.every((i) => i.type === "full"))) return;
  const { data: pay } = await db.from("payments").select("*").eq("txn_id", adj.transaction_id).maybeSingle();
  if (!pay) return;
  await db.from("payments").update({ status: "refunded" }).eq("txn_id", pay.txn_id);
  later(() => withdraw(referralDeps, pay.txn_id));
  const sid = /^school:(.+)$/.exec(pay.note ?? "")?.[1];
  if (sid) await db.from("schools").update({ expires_at: new Date().toISOString() }).eq("id", sid); // Teacher plan licence ends at once
  if (pay.product) {
    await db.from("entitlements").update({ expires_at: new Date().toISOString() })
      .eq("email", pay.email).eq("product", pay.product).eq("source", "payment");
  }
}

Deno.serve(async (req) => {
  if (req.method !== "POST") return new Response("Method not allowed", { status: 405 });
  const raw = await req.text();
  if (!(await verify(raw, req.headers.get("paddle-signature")))) return new Response("Bad signature", { status: 401 });
  const t0 = Date.now();
  try {
    const ev = JSON.parse(raw);
    console.log("webhook", ev.event_type, ev.data?.id);
    if (ev.event_type === "transaction.completed") {
      await fulfil(ev.data);
      later(() => referralFor(ev.data));
    }
    else if (ev.event_type === "adjustment.updated") await refund(ev.data);
    console.log("done", ev.event_type, `${Date.now() - t0}ms`);
    return new Response("ok");
  } catch (e) {
    console.error(e);
    return new Response("error", { status: 500 }); // Paddle retries on non-2xx
  }
});
