// Run with: node --test supabase/functions/newsletter/render.test.mjs
import test from "node:test";
import assert from "node:assert/strict";
import { render } from "./render.ts";

test("intro, numbered cards, lists, buttons and unsubscribe", () => {
  const h = render("Hi\nthere\n\n## News | What's new\n- one\n- [two](https://x.test/a)\n\n## Plain\n[Go](https://ascendant.academy/)", "https://x.test/u?t=1");
  assert.match(h, /Hi<br>there/);
  assert.match(h, />01 &middot; News<[\s\S]*>What's new<\/h2>[\s\S]*<li[^>]*><a href="https:\/\/x\.test\/a"/);
  assert.match(h, />02<\/div>/);
  assert.match(h, /<a href="https:\/\/ascendant\.academy\/\?utm_source=newsletter&amp;utm_medium=email" style="display:inline-block[^>]*>Go<\/a>/);
  assert.match(h, /href="https:\/\/x\.test\/u\?t=1"/);
});

test("markup typed into the editor is escaped, and only https links are made", () => {
  const h = render('<script>x</script> [bad](javascript:alert(1))\n## <b>t\n[q](https://x.test/"onclick)', "u");
  assert.ok(!h.includes("<script>"));
  assert.ok(!h.includes("<b>t"));
  assert.ok(!h.includes('href="javascript'));
  assert.ok(!h.includes('"onclick'));
});

test("countdown counts from the send day and drops out once passed; quotes are set apart", () => {
  const body = "## Exams\n{countdown 2027-04-26 | to go}\n> Think first";
  const h = render(body, "u", Date.parse("2027-04-24T08:00:00Z"));
  assert.match(h, />2<\/div><div[^>]*>days to go</);
  assert.match(h, /border-left:3px solid[^>]*>&ldquo;Think first&rdquo;<\/p>/);
  assert.ok(!render(body, "u", Date.parse("2027-05-01")).includes("to go<"));
});
