// Run with: node --test supabase/functions/paddle-webhook/licence.test.mjs
import test from "node:test";
import assert from "node:assert/strict";
import { ALL_COURSES, licenceFor, mergeLicence } from "./licence.ts";

test("all-courses plan", () => assert.deepEqual(licenceFor(null), { products: ALL_COURSES, seats: 60 }));

test("single subject covers both levels", () => {
  assert.deepEqual(licenceFor("ig-econ"), { products: ["ig-econ", "a-econ"], seats: 30 });
  assert.deepEqual(licenceFor("ig-cs"), { products: ["ig-cs", "a-cs"], seats: 30 });
});

test("renewal leaves a live licence unchanged", () =>
  assert.deepEqual(mergeLicence(licenceFor("ig-cs"), licenceFor("ig-cs"), true), licenceFor("ig-cs")));

test("upgrade and second subject add on", () => {
  assert.deepEqual(mergeLicence(licenceFor("ig-econ"), licenceFor(null), true), licenceFor(null));
  assert.deepEqual(mergeLicence(licenceFor("ig-econ"), licenceFor("ig-cs"), true), { products: ALL_COURSES, seats: 30 });
});

test("a live licence is never reduced", () =>
  assert.deepEqual(mergeLicence(licenceFor(null), licenceFor("ig-econ"), true), licenceFor(null)));

test("an ended licence takes the new plan", () =>
  assert.deepEqual(mergeLicence(licenceFor(null), licenceFor("ig-econ"), false), licenceFor("ig-econ")));
