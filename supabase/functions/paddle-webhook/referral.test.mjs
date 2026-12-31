// Run with: node --test supabase/functions/paddle-webhook/referral.test.mjs
import test from "node:test";
import assert from "node:assert/strict";
import { addMonth, reward, withdraw } from "./referral.ts";

// Just enough of the Supabase query builder over in-memory tables.
function fakeDb(tables) {
  const from = (name) => {
    const rows = (tables[name] ??= []);
    const filters = [];
    let patch, max;
    const run = () => {
      const hit = rows.filter((r) => filters.every((f) => f(r)));
      if (patch) hit.forEach((r) => Object.assign(r, patch));
      return { data: max ? hit.slice(0, max) : hit, error: null };
    };
    const q = {
      select: () => q,
      eq: (k, v) => (filters.push((r) => r[k] === v), q),
      neq: (k, v) => (filters.push((r) => r[k] !== v), q),
      in: (k, v) => (filters.push((r) => v.includes(r[k])), q),
      limit: (n) => ((max = n), q),
      update: (p) => ((patch = p), q),
      maybeSingle: async () => ({ data: run().data[0] ?? null }),
      then: (ok, no) => Promise.resolve(run()).then(ok, no),
      insert: async (row) => {
        if (name === "referral_rewards" && rows.some((r) => r.referred === row.referred)) return { error: { code: "23505" } };
        rows.push({ kind: "pending", ...row });
        return { error: null };
      },
      upsert: async (row) => {
        const cur = rows.find((r) => r.email === row.email);
        cur ? Object.assign(cur, row) : rows.push({ ...row });
        return { error: null };
      },
    };
    return q;
  };
  return { from };
}

function setup({ subs = [], tables = {}, fail = false } = {}) {
  const t = {
    referrals: [{ email: "ann@x.test", code: "ANN1" }, { email: "bob@x.test", code: "BOB1", referred_by: "ANN1" }],
    payments: [{ txn_id: "t1", email: "bob@x.test", customer_id: "c_bob", status: "granted" }],
    paddle_prices: [{ price_id: "pm", period: "m", kind: "student", product: "ig-econ" }, { price_id: "py", period: "y", kind: "student", product: "ig-econ" }],
    referral_rewards: [],
    ...tables,
  };
  const calls = [], mails = [], alerts = [];
  const deps = {
    db: fakeDb(t), graceMs: 3 * 864e5,
    paddle: async (method, path, body) => {
      calls.push({ method, path, body });
      if (fail && method === "POST") throw new Error("403");
      return path.startsWith("/subscriptions?") ? subs : { id: "dsc_1" };
    },
    notify: async (to) => mails.push(to),
    alert: async (note) => alerts.push(note),
  };
  return { t, calls, mails, alerts, deps };
}
const txn = (over = {}) => ({ id: "t1", customer_id: "c_bob", details: { totals: { total: "999" } }, ...over });

test("add a month, clamped to the month's end", () => {
  assert.equal(addMonth("2027-01-31T10:00:00Z"), "2027-02-28T10:00:00.000Z");
  assert.equal(addMonth("2026-12-15T00:00:00Z"), "2027-01-15T00:00:00.000Z");
});

test("referrer without a subscription gets a single-use monthly code, once", async () => {
  const s = setup();
  await reward(s.deps, txn(), "bob@x.test");
  await reward(s.deps, txn({ id: "t2" }), "bob@x.test");
  const posts = s.calls.filter((c) => c.method === "POST");
  assert.equal(posts.length, 1);
  assert.deepEqual([posts[0].body.usage_limit, posts[0].body.recur, posts[0].body.amount, posts[0].body.restrict_to], [1, false, "100", ["pm"]]);
  assert.match(posts[0].body.code, /^REF[0-9A-F]{10}$/);
  assert.equal(s.t.referral_rewards[0].kind, "code");
  assert.deepEqual(s.mails, ["ann@x.test"]);
});

test("subscriber's next bill and access move back a month", async () => {
  const s = setup({
    subs: [{ id: "sub_1", next_billed_at: "2027-03-10T00:00:00Z", items: [{ price: { id: "py" } }] }],
    tables: {
      payments: [{ txn_id: "t0", email: "ann@x.test", customer_id: "c_ann", status: "granted" }],
      entitlements: [{ email: "ann@x.test", product: "ig-econ", source: "payment", expires_at: "old" }],
    },
  });
  await reward(s.deps, txn(), "bob@x.test");
  const patch = s.calls.find((c) => c.method === "PATCH");
  assert.deepEqual(patch.body, { next_billed_at: "2027-04-10T00:00:00.000Z", proration_billing_mode: "do_not_bill" });
  assert.equal(s.t.entitlements[0].expires_at, "2027-04-13T00:00:00.000Z");
  assert.equal(s.t.referral_rewards[0].kind, "extended");
  assert.ok(!s.calls.some((c) => c.method === "POST"));
});

test("nothing for a free checkout, self-referral or shared Paddle customer", async () => {
  const free = setup();
  await reward(free.deps, txn({ details: { totals: { total: "0" } } }), "bob@x.test");
  const self = setup({ tables: { referrals: [{ email: "bob@x.test", code: "BOB1", referred_by: "BOB1" }] } });
  await reward(self.deps, txn(), "bob@x.test");
  const same = setup({ tables: { payments: [{ txn_id: "t0", email: "ann@x.test", customer_id: "c_bob", status: "granted" }] } });
  await reward(same.deps, txn(), "bob@x.test");
  for (const s of [free, self, same]) assert.equal(s.calls.length, 0);
});

test("code from the checkout counts for a new buyer, not for an existing one", async () => {
  const fresh = setup({ tables: { referrals: [{ email: "ann@x.test", code: "ANN1" }] } });
  await reward(fresh.deps, txn({ custom_data: { ref: "ann1" } }), "bob@x.test");
  assert.equal(fresh.t.referral_rewards.length, 1);
  const old = setup({ tables: { referrals: [{ email: "ann@x.test", code: "ANN1" }], payments: [{ txn_id: "t0", email: "bob@x.test" }] } });
  await reward(old.deps, txn({ custom_data: { ref: "ANN1" } }), "bob@x.test");
  assert.equal(old.t.referral_rewards.length, 0);
});

test("Paddle refusing the code alerts the admin and keeps the reward on record", async () => {
  const s = setup({ fail: true });
  await reward(s.deps, txn(), "bob@x.test");
  assert.equal(s.t.referral_rewards[0].kind, "pending");
  assert.equal(s.alerts.length, 1);
});

test("refund withdraws the code", async () => {
  const s = setup();
  await reward(s.deps, txn(), "bob@x.test");
  await withdraw(s.deps, "t1");
  assert.deepEqual(s.calls.at(-1), { method: "PATCH", path: "/discounts/dsc_1", body: { status: "archived" } });
  assert.equal(s.t.referral_rewards[0].kind, "cancelled");
});
