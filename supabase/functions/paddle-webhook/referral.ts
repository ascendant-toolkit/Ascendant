// Refer a friend: when someone who was invited first pays, whoever invited them gets one month free. A referrer with a
// running subscription has their next bill moved back a month; anyone else gets a single-use code for a monthly plan.
// Database and Paddle access are passed in so this can be tested without either.

export type Deps = {
  db: any;
  paddle: (method: string, path: string, body?: unknown) => Promise<any>; // resolves to the response's data, throws on failure
  notify: (to: string, subject: string, html: string) => Promise<void>;
  alert: (note: string) => Promise<void>;
  graceMs: number;
};

const newCode = (n: number) => crypto.randomUUID().replace(/-/g, "").slice(0, n).toUpperCase();

export function addMonth(iso: string): string {
  const d = new Date(iso), day = d.getUTCDate();
  d.setUTCDate(1);
  d.setUTCMonth(d.getUTCMonth() + 1);
  d.setUTCDate(Math.min(day, new Date(Date.UTC(d.getUTCFullYear(), d.getUTCMonth() + 1, 0)).getUTCDate()));
  return d.toISOString();
}

// Moves the referrer's next bill back a month and their access with it. False if they have no subscription to move.
async function extend({ db, paddle, graceMs }: Deps, referrer: string): Promise<boolean> {
  const { data: pays } = await db.from("payments").select("customer_id, note").eq("email", referrer).eq("status", "granted");
  const customers = [...new Set((pays ?? []).map((p: any) => p.customer_id).filter(Boolean))];
  if (!customers.length) return false;
  const subs = await paddle("GET", `/subscriptions?customer_id=${customers.join(",")}&status=active`);
  const sub = (subs ?? []).find((s: any) => s.next_billed_at && !s.scheduled_change);
  if (!sub) return false;
  const next = addMonth(sub.next_billed_at);
  await paddle("PATCH", `/subscriptions/${sub.id}`, { next_billed_at: next, proration_billing_mode: "do_not_bill" });

  const expires = new Date(new Date(next).getTime() + graceMs).toISOString();
  const { data: prices } = await db.from("paddle_prices").select("*").in("price_id", sub.items.map((i: any) => i.price.id));
  for (const p of prices ?? []) {
    if (p.kind === "teacher") {
      for (const pay of pays ?? []) {
        const sid = /^school:(.+)$/.exec(pay.note ?? "")?.[1];
        if (sid) await db.from("schools").update({ expires_at: expires }).eq("id", sid);
      }
    } else if (p.product) {
      await db.from("entitlements").update({ expires_at: expires }).eq("email", referrer).eq("product", p.product).eq("source", "payment");
    }
  }
  return true;
}

export async function reward(deps: Deps, txn: any, email: string) {
  const { db, paddle, notify, alert } = deps;
  if (!(Number(txn.details?.totals?.total) > 0)) return; // a free checkout (including a reward code) earns nothing

  let { data: me } = await db.from("referrals").select("*").eq("email", email).maybeSingle();
  if (!me?.referred_by) {
    // Bought without signing up first: the code travels with the checkout instead.
    const ref = String(txn.custom_data?.ref ?? "").trim().toUpperCase();
    if (!ref) return;
    const { data: earlier } = await db.from("payments").select("txn_id").eq("email", email).neq("txn_id", txn.id).limit(1);
    if (earlier?.length) return;
    me = { ...(me ?? { email, code: newCode(8) }), referred_by: ref };
    const { error } = await db.from("referrals").upsert(me, { onConflict: "email" });
    if (error) throw error;
  }

  const { data: from } = await db.from("referrals").select("email").eq("code", me.referred_by).maybeSingle();
  if (!from || from.email === email) return;
  const { data: own } = await db.from("payments").select("txn_id").eq("email", from.email).eq("customer_id", txn.customer_id).limit(1);
  if (own?.length) return; // same Paddle customer under two emails

  // The row is claimed first: a redelivered or later payment then does nothing.
  const { error: taken } = await db.from("referral_rewards").insert({ referred: email, referrer: from.email, txn_id: txn.id });
  if (taken) return;
  const done = (change: Record<string, unknown>) => db.from("referral_rewards").update(change).eq("referred", email);

  try {
    let extended = false;
    try { extended = await extend(deps, from.email); }
    catch (e) { console.error("referral extension failed, sending a code instead", e); }
    if (extended) {
      await done({ kind: "extended" });
      await notify(from.email, "Your free month on Ascendant",
        "<p>Someone you invited has joined a paid plan, so your next payment has moved back by one month. There is nothing you need to do.</p>");
      return;
    }
    const { data: monthly } = await db.from("paddle_prices").select("price_id").eq("period", "m");
    const code = `REF${newCode(10)}`;
    const discount = await paddle("POST", "/discounts", {
      description: `Referral reward ${txn.id}`, type: "percentage", amount: "100", code,
      recur: false, usage_limit: 1, enabled_for_checkout: true, restrict_to: (monthly ?? []).map((p: any) => p.price_id),
    });
    await done({ kind: "code", code, discount_id: discount.id });
    await notify(from.email, "Your free month on Ascendant",
      `<p>Someone you invited has joined a paid plan. Your code for one free month is <b>${code}</b>.</p>` +
      `<p>Enter it at checkout on any monthly plan. It works once. After the free month the plan renews at the normal price unless you cancel.</p>`);
  } catch (e) {
    console.error("referral reward failed", e);
    await alert(`Referral reward not issued to ${from.email} (transaction ${txn.id}): give them a free month by hand.`);
  }
}

// A refunded purchase takes back a reward code that has not been used yet.
export async function withdraw({ db, paddle }: Deps, txnId: string) {
  const { data: r } = await db.from("referral_rewards").select("*").eq("txn_id", txnId).maybeSingle();
  if (!r || r.kind !== "code") return;
  await paddle("PATCH", `/discounts/${r.discount_id}`, { status: "archived" });
  await db.from("referral_rewards").update({ kind: "cancelled" }).eq("referred", r.referred);
}
