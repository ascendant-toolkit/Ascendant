// Run with: node --test supabase/functions/newsletter/render.test.mjs
import test from "node:test";
import assert from "node:assert/strict";
import { render } from "./render.ts";

test("headings, lists, links and paragraphs", () => {
  const h = render("Hi\nthere\n\n## New\n- one\n- [two](https://x.test/a)\nafter", "https://x.test/u?t=1");
  assert.match(h, /<p>Hi<br>there<\/p><h2[^>]*>New<\/h2><ul><li>one<\/li><li><a href="https:\/\/x\.test\/a"[^>]*>two<\/a><\/li><\/ul><p>after<\/p>/);
  assert.match(h, /href="https:\/\/x\.test\/u\?t=1"/);
});

test("markup typed into the editor is escaped, and only https links are made", () => {
  const h = render('<script>x</script> [bad](javascript:alert(1)) [q](https://x.test/"onclick)', "u");
  assert.ok(!h.includes("<script>"));
  assert.ok(!h.includes('href="javascript'));
  assert.ok(!h.includes('"onclick'));
});
