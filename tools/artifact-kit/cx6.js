const op = (v) => ({ opacity: Math.max(0, Math.min(1, v)) });
const halo = { style: "paint-order:stroke;stroke:var(--surface);stroke-width:5px" };
const arrow = (x1, y1, x2, y2, dir, cls, v) => `<g style="opacity:${Math.max(0, Math.min(1, v))}">${SV.line(x1, y1, x2, y2, cls, { "stroke-width": 2.5 })}${SV.arrowHead(x2, y2, dir, cls === "c2" ? "dot2" : cls === "c3" ? "dot3" : cls === "c4" ? "dot4" : "dot1")}</g>`;
const axes = (x0, y0, x1, y1, xl, yl) => SV.line(x0, y0, x1, y0) + SV.line(x0, y0, x0, y1) + SV.text(x1, y0 + 26, xl, "sm", { "text-anchor": "end" }) + SV.text(x0 + 6, y1 - 6, yl, "sm");
const tag = (x, y, t, c, v = 1, a = "start") => SV.text(x, y, t, "lbl bd " + c, { "text-anchor": a, ...halo, ...op(v) });
/* click a button, show its row of results */
function btnTable(btnId, outId, rows, heads) {
  const box = $("#" + btnId), out = $("#" + outId); if (!box || !out) return;
  box.innerHTML = rows.map((r, i) => `<button class="b" data-i="${i}">${r[0]}</button>`).join("");
  const show = (i) => { const r = rows[i]; $$("button", box).forEach((b, k) => b.classList.toggle("pri", k === i)); out.innerHTML = `<div class="tw"><table class="t"><tr>${heads.map((h) => `<th>${h}</th>`).join("")}</tr><tr>${r.map((c, k) => `<td>${k ? c : "<b>" + c + "</b>"}</td>`).join("")}</tr></table></div>`; };
  $$("button", box).forEach((b) => (b.onclick = () => show(+b.dataset.i))); show(0);
}
const GOOD = "var(--good)", BAD = "var(--bad)", ACC = "var(--accent)", MUT = "var(--muted)", WARN = "var(--warn)";
const fv = (v) => (v === null || v === undefined ? "?" : v === true ? "TRUE" : v === false ? "FALSE" : typeof v === "string" ? '"' + v + '"' : v);
/* One animation frame: variable boxes, optional character cells or input queue, a condition result, and the output so far. */
function trSvg(f, o) {
  const W = 640; let s = SV.text(14, 24, f.title || o.title || "", "lbl bd", { "text-anchor": "start" });
  if (f.right) s += SV.text(W - 14, 24, f.right, "lbl bd t4", { "text-anchor": "end" });
  const vs = f.vars || [], n = vs.length;
  if (n) {
    const gap = 10, w = Math.min(150, Math.floor((W - 28 - (n - 1) * gap) / n)), tot = n * w + (n - 1) * gap, x0 = (W - tot) / 2;
    vs.forEach(([k, v], i) => {
      const x = x0 + i * (w + gap), hi = (f.hl || []).includes(k), t = String(fv(v));
      s += SV.rect(x, 38, w, 58, "", { rx: 10, style: `fill:var(--surface);stroke:${hi ? ACC : MUT};stroke-width:${hi ? 4 : 2}` });
      s += SV.text(x + w / 2, 56, k, "sm", { "text-anchor": "middle" });
      s += SV.text(x + w / 2, 84, t, "lbl bd", { "text-anchor": "middle", style: `font-size:${t.length > 9 ? 13 : t.length > 6 ? 16 : 20}px;font-family:var(--mono)` });
    });
  }
  if (f.cells) {
    const a = f.cells, m = a.length, g = 5, w = Math.min(44, Math.floor((W - 28 - (m - 1) * g) / m)), tot = m * w + (m - 1) * g, x0 = (W - tot) / 2;
    s += Lib.cells(a, { x0, y: 112, w, h: 38, gap: g, cls: f.cc || {}, idx: false });
    a.forEach((_, i) => (s += SV.text(x0 + i * (w + g) + w / 2, 166, i + 1, "sm", { "text-anchor": "middle" })));
  } else if (f.inp) {
    const t = f.inp.length ? "Waiting to be typed in:   " + f.inp.map(fv).join("    ") : "Nothing left to input";
    s += SV.rect(14, 114, W - 28, 36, "", { rx: 10, style: "fill:var(--soft);stroke:var(--line);stroke-width:2" });
    s += SV.text(W / 2, 138, t, "lbl bd", { "text-anchor": "middle", style: "font-family:var(--mono);font-size:15px" });
  }
  if (f.cond) s += SV.text(W / 2, 196, `${f.cond[0]}   is   ${f.cond[1] ? "TRUE" : "FALSE"}`, "lbl bd " + (f.cond[1] ? "t3" : "t2"), { "text-anchor": "middle", style: "font-family:var(--mono)" });
  else if (f.note) s += SV.text(W / 2, 196, f.note, "lbl bd " + (f.nc || ""), { "text-anchor": "middle" });
  let ot = (f.out || []).join("   "); if (ot.length > 62) ot = "…" + ot.slice(-61);
  s += SV.rect(14, 212, W - 28, 44, "", { rx: 10, style: "fill:var(--soft);stroke:var(--line);stroke-width:2" });
  s += SV.text(26, 229, "Output", "sm", { "text-anchor": "start" });
  s += SV.text(26, 249, ot, "lbl bd", { "text-anchor": "start", style: "font-family:var(--mono);font-size:15px" });
  return s;
}
function tr(el, o) {
  Lib.algo(el, { w: 640, h: 270, label: o.label, pseudo: o.pseudo, py: o.py, dwell: o.dwell || 2000, frames: o.frames.map((f) => ({ cap: f.cap, ps: f.ps, py: f.py, svg: trSvg(f, o) })) });
}
const nums = (v, k = 20) => v.trim().split(/[\s,]+/).filter(Boolean).map(Number).filter((x) => !isNaN(x)).slice(0, k);

function pick(id, items, render) {
  const B = $("#" + id + "B"), O = $("#" + id + "O");
  B.innerHTML = items.map((t, i) => `<button class="b" data-i="${i}">${t.label}</button>`).join("");
  const show = (i) => { $$("button", B).forEach((b, k) => b.classList.toggle("pri", k === i)); O.innerHTML = render(items[i]); };
  $$("button", B).forEach((b) => (b.onclick = () => show(+b.dataset.i)));
  show(0);
}
const scoreBar = (m, max) => `<div style="background:var(--soft);border-radius:7px;height:14px;margin:6px 0 2px"><div class="bar ${m === max ? "b3" : m === 0 ? "b2" : "b4"}" style="width:${Math.max(2, (m / max) * 100)}%"></div></div><small>${m} of ${max} marks</small>`;

tr($("#stA"), { label: "Taking an ID apart", title: "Taking an ID apart", pseudo: ["ID ← \"SIS11B047\"", "Year ← SUBSTRING(ID, 4, 2)", "Class ← SUBSTRING(ID, 6, 1)", "Number ← SUBSTRING(ID, LENGTH(ID) - 2, 3)", "OUTPUT \"Year \", Year, \", class \", Class, \", number \", Number"], py: ["id_code = \"SIS11B047\"", "year = id_code[3:5]", "class_letter = id_code[5]", "number = id_code[-3:]", "print(f\"Year {year}, class {class_letter}, number {number}\")"], dwell: 2600, frames: [{"cap": "<b>ID ← \"SIS11B047\"</b>. Number the characters from 1.", "ps": [0], "py": [0], "vars": [["ID", "SIS11B047"], ["Year", null], ["Class", null], ["Number", null]], "hl": ["ID"], "out": [], "cells": ["S", "I", "S", "1", "1", "B", "0", "4", "7"]}, {"cap": "<b>Year</b>: Start at 4 and take 2. Result \"11\".", "ps": [1], "py": [1], "vars": [["ID", "SIS11B047"], ["Year", "11"], ["Class", null], ["Number", null]], "hl": ["Year"], "out": [], "cells": ["S", "I", "S", "1", "1", "B", "0", "4", "7"], "cc": {"3": "cur", "4": "cur"}}, {"cap": "<b>Class</b>: Start at 6 and take 1. Result \"B\".", "ps": [2], "py": [2], "vars": [["ID", "SIS11B047"], ["Year", "11"], ["Class", "B"], ["Number", null]], "hl": ["Class"], "out": [], "cells": ["S", "I", "S", "1", "1", "B", "0", "4", "7"], "cc": {"5": "cur"}}, {"cap": "<b>Number</b>: LENGTH is 9, so the last 3 start at 9 - 2 = 7. Result \"047\".", "ps": [3], "py": [3], "vars": [["ID", "SIS11B047"], ["Year", "11"], ["Class", "B"], ["Number", "047"]], "hl": ["Number"], "out": [], "cells": ["S", "I", "S", "1", "1", "B", "0", "4", "7"], "cc": {"6": "cur", "7": "cur", "8": "cur"}}, {"cap": "<b>OUTPUT</b> the pieces, separated by commas.", "ps": [4], "py": [4], "vars": [["ID", "SIS11B047"], ["Year", "11"], ["Class", "B"], ["Number", "047"]], "hl": [], "out": ["Year 11, class B, number 047"], "cells": ["S", "I", "S", "1", "1", "B", "0", "4", "7"]}] });
tr($("#stB"), { label: "Searching for a character", title: "Find the @ sign", pseudo: ["Email ← \"an@sis.vn\"", "Position ← 1", "Found ← FALSE", "REPEAT", "    IF SUBSTRING(Email, Position, 1) = '@'", "      THEN", "        Found ← TRUE", "      ELSE", "        Position ← Position + 1", "    ENDIF", "// stop when found or at the end", "UNTIL Found OR Position > LENGTH(Email)", "OUTPUT Position"], py: ["email = \"an@sis.vn\"", "position = 1", "found = False", "while not found and position <= len(email):", "    if email[position - 1] == \"@\":", "        found = True", "    else:", "        position = position + 1", "print(position)"], dwell: 1600, frames: [{"cap": "Start at position 1 with <b>Found ← FALSE</b>.", "ps": [0, 1, 2], "py": [0, 1, 2], "vars": [["Position", 1], ["Found", false]], "hl": ["Position", "Found"], "out": [], "cells": ["a", "n", "@", "s", "i", "s", ".", "v", "n"]}, {"cap": "Is character 1, \"a\", the @ sign?", "ps": [4], "py": [4], "vars": [["Position", 1], ["Found", false]], "hl": [], "out": [], "cells": ["a", "n", "@", "s", "i", "s", ".", "v", "n"], "cc": {"0": "cur"}, "cond": ["\"a\" = \"@\"", false]}, {"cap": "FALSE, so move on: <b>Position ← 2</b>.", "ps": [8], "py": [7], "vars": [["Position", 2], ["Found", false]], "hl": ["Position"], "out": [], "cells": ["a", "n", "@", "s", "i", "s", ".", "v", "n"], "cc": {"1": "cur"}}, {"cap": "Is character 2, \"n\", the @ sign?", "ps": [4], "py": [4], "vars": [["Position", 2], ["Found", false]], "hl": [], "out": [], "cells": ["a", "n", "@", "s", "i", "s", ".", "v", "n"], "cc": {"1": "cur"}, "cond": ["\"n\" = \"@\"", false]}, {"cap": "FALSE, so move on: <b>Position ← 3</b>.", "ps": [8], "py": [7], "vars": [["Position", 3], ["Found", false]], "hl": ["Position"], "out": [], "cells": ["a", "n", "@", "s", "i", "s", ".", "v", "n"], "cc": {"2": "cur"}}, {"cap": "Is character 3, \"@\", the @ sign?", "ps": [4], "py": [4], "vars": [["Position", 3], ["Found", false]], "hl": [], "out": [], "cells": ["a", "n", "@", "s", "i", "s", ".", "v", "n"], "cc": {"2": "cur"}, "cond": ["\"@\" = \"@\"", true]}, {"cap": "TRUE, so <b>Found ← TRUE</b>. The loop stops.", "ps": [6, 11], "py": [5], "vars": [["Position", 3], ["Found", true]], "hl": ["Found"], "out": [], "cells": ["a", "n", "@", "s", "i", "s", ".", "v", "n"], "cc": {"2": "ok"}}, {"cap": "<b>OUTPUT Position</b>: the @ is at position 3.", "ps": [12], "py": [8], "vars": [["Position", 3], ["Found", true]], "hl": [], "out": ["3"], "cells": ["a", "n", "@", "s", "i", "s", ".", "v", "n"], "cc": {"2": "ok"}}] });
tr($("#stC"), { label: "Finding two initials", title: "Find two initials", pseudo: ["Name ← \"mai tran\"", "First ← SUBSTRING(Name, 1, 1)", "FOR Index ← 2 TO LENGTH(Name)", "    IF SUBSTRING(Name, Index - 1, 1) = ' '", "      THEN", "        Second ← SUBSTRING(Name, Index, 1)", "    ENDIF", "NEXT Index", "OUTPUT UCASE(First), UCASE(Second)"], py: ["name = \"mai tran\"", "first = name[0]", "for index in range(1, len(name)):", "    if name[index - 1] == \" \":", "        second = name[index]", "print(first.upper() + second.upper())"], dwell: 1700, frames: [{"cap": "<b>First</b> is the character at position 1.", "ps": [0, 1], "py": [0, 1], "vars": [["Index", null], ["First", "m"], ["Second", null]], "hl": ["First"], "out": [], "cells": ["m", "a", "i", " ", "t", "r", "a", "n"], "cc": {"0": "ok"}}, {"cap": "Index 2: is the character <b>before</b> it a space?", "ps": [2, 3], "py": [2, 3], "vars": [["Index", 2], ["First", "m"], ["Second", null]], "hl": ["Index"], "out": [], "cells": ["m", "a", "i", " ", "t", "r", "a", "n"], "cc": {"0": "cur"}, "cond": ["\"m\" = \" \"", false]}, {"cap": "Index 3: is the character <b>before</b> it a space?", "ps": [2, 3], "py": [2, 3], "vars": [["Index", 3], ["First", "m"], ["Second", null]], "hl": ["Index"], "out": [], "cells": ["m", "a", "i", " ", "t", "r", "a", "n"], "cc": {"0": "ok", "1": "cur"}, "cond": ["\"a\" = \" \"", false]}, {"cap": "Index 4: is the character <b>before</b> it a space?", "ps": [2, 3], "py": [2, 3], "vars": [["Index", 4], ["First", "m"], ["Second", null]], "hl": ["Index"], "out": [], "cells": ["m", "a", "i", " ", "t", "r", "a", "n"], "cc": {"0": "ok", "2": "cur"}, "cond": ["\"i\" = \" \"", false]}, {"cap": "Index 5: is the character <b>before</b> it a space?", "ps": [2, 3], "py": [2, 3], "vars": [["Index", 5], ["First", "m"], ["Second", null]], "hl": ["Index"], "out": [], "cells": ["m", "a", "i", " ", "t", "r", "a", "n"], "cc": {"0": "ok", "3": "cur"}, "cond": ["\" \" = \" \"", true]}, {"cap": "Yes, so <b>Second</b> is the character at position 5: \"t\".", "ps": [5], "py": [4], "vars": [["Index", 5], ["First", "m"], ["Second", "t"]], "hl": ["Second"], "out": [], "cells": ["m", "a", "i", " ", "t", "r", "a", "n"], "cc": {"0": "ok", "4": "ok"}}, {"cap": "Index 6: is the character <b>before</b> it a space?", "ps": [2, 3], "py": [2, 3], "vars": [["Index", 6], ["First", "m"], ["Second", "t"]], "hl": ["Index"], "out": [], "cells": ["m", "a", "i", " ", "t", "r", "a", "n"], "cc": {"0": "ok", "4": "cur"}, "cond": ["\"t\" = \" \"", false]}, {"cap": "Index 7: is the character <b>before</b> it a space?", "ps": [2, 3], "py": [2, 3], "vars": [["Index", 7], ["First", "m"], ["Second", "t"]], "hl": ["Index"], "out": [], "cells": ["m", "a", "i", " ", "t", "r", "a", "n"], "cc": {"0": "ok", "5": "cur"}, "cond": ["\"r\" = \" \"", false]}, {"cap": "Index 8: is the character <b>before</b> it a space?", "ps": [2, 3], "py": [2, 3], "vars": [["Index", 8], ["First", "m"], ["Second", "t"]], "hl": ["Index"], "out": [], "cells": ["m", "a", "i", " ", "t", "r", "a", "n"], "cc": {"0": "ok", "6": "cur"}, "cond": ["\"a\" = \" \"", false]}, {"cap": "<b>UCASE</b> turns both initials into capitals.", "ps": [8], "py": [5], "vars": [["Index", 8], ["First", "m"], ["Second", "t"]], "hl": [], "out": ["MT"], "cells": ["m", "a", "i", " ", "t", "r", "a", "n"], "cc": {"0": "ok", "4": "ok"}}] });
const TASKS = [{"label": "Month", "s": "2027-03-15", "st": 6, "n": 2, "what": "the month from a date"}, {"label": "Area code", "s": "0236-555-789", "st": 1, "n": 4, "what": "the area code at the start"}, {"label": "Surname", "s": "Linh Pham", "st": 6, "n": 4, "what": "the surname"}, {"label": "Last three", "s": "INV-2045-HQ7", "st": 10, "n": 3, "what": "the last 3 characters"}, {"label": "Middle", "s": "AB-7391-XZ", "st": 4, "n": 4, "what": "the four digits in the middle"}, {"label": "Seat row", "s": "ROW14SEATC", "st": 4, "n": 2, "what": "the row number"}];

const cellsHtml = (s, hi) => [...s].map((c, i) => `<span class="${hi(i) ? "m1" : ""}">${esc(c === " " ? "␣" : c)}<small>${i + 1}</small></span>`).join("");

(() => {
  let cur = TASKS[0], a, b;
  const upd = () => {
    if (!a || !b) return;
    const s = cur.s, st = a.get(), n = b.get(), got = s.substr(st - 1, n), want = s.substr(cur.st - 1, cur.n);
    $("#hCells").innerHTML = cellsHtml(s, (i) => i >= st - 1 && i < st - 1 + n);
    $("#hCode").innerHTML = ac(`SUBSTRING(Text, ${st}, ${n})   returns   "${esc(got)}"`);
    $("#hV").innerHTML = st === cur.st && n === cur.n ? `<b>Correct.</b> It starts at position ${st} and takes ${n} character${n > 1 ? "s" : ""}.` : got === want ? "Same characters. Check the start and the number." : st !== cur.st ? "Check the <b>start</b>: which position is the first character you want?" : "The start is right. Now <b>count</b> how many characters you want.";
  };
  const ac = (t) => `<pre class="cp" style="margin:8px 0"><span class="ln">${t}</span></pre>`;
  const show = (i) => {
    cur = TASKS[i]; $$("#hB button").forEach((x, k) => x.classList.toggle("pri", k === i));
    $("#hT").innerHTML = `Text ← "${cur.s}". Extract <b>${cur.what}</b>: <code>${esc(cur.s.substr(cur.st - 1, cur.n))}</code>`;
    if (a) { a.set(1); b.set(1); }
    upd();
  };
  $("#hB").innerHTML = TASKS.map((t, i) => `<button class="b" data-i="${i}">${t.label}</button>`).join("");
  $$("#hB button").forEach((x) => (x.onclick = () => show(+x.dataset.i)));
  a = Lib.slider($("#h1"), { id: "hs", label: "Start position ", min: 1, max: 12, value: 1, onInput: upd });
  b = Lib.slider($("#h2"), { id: "hn", label: "How many characters ", min: 1, max: 8, value: 1, onInput: upd });
  show(0);
})();

(() => {
  const P = ["First N", "Last N", "After the first N", "Positions A to B"], inp = $("#pT"); let mode = 0, a, b;
  const upd = () => {
    if (!a || !b) return;
    const s = inp.value, L = s.length; $("#p2").hidden = mode !== 3;
    if (!L) { $("#pCells").innerHTML = ""; $("#pO").innerHTML = "<p>Type some text.</p>"; return; }
    const n = Math.min(a.get(), L); let st, ln, code, py;
    if (mode === 0) { st = 1; ln = n; code = `SUBSTRING(Text, 1, ${n})`; py = `text[:${n}]`; }
    if (mode === 1) { st = L - n + 1; ln = n; code = `SUBSTRING(Text, LENGTH(Text) - ${n} + 1, ${n})`; py = `text[-${n}:]`; }
    if (mode === 2) { st = n + 1; ln = L - n; code = `SUBSTRING(Text, ${n + 1}, LENGTH(Text) - ${n})`; py = `text[${n}:]`; }
    if (mode === 3) { const z = Math.max(n, Math.min(b.get(), L)); st = n; ln = z - n + 1; code = `SUBSTRING(Text, ${n}, ${z} - ${n} + 1)`; py = `text[${n - 1}:${z}]`; }
    $("#pCells").innerHTML = cellsHtml(s, (i) => i >= st - 1 && i < st - 1 + ln);
    $("#pO").innerHTML = `<div class="tw"><table class="t mono"><tr><th>Pseudocode</th><td>${code}</td></tr><tr><th>Start, number</th><td>${st}, ${ln}</td></tr><tr><th>Result</th><td>"${esc(s.substr(st - 1, ln))}"</td></tr><tr><th>Python</th><td>${py}</td></tr></table></div>`;
  };
  $("#pB").innerHTML = P.map((t, i) => `<button class="b${i ? "" : " pri"}" data-i="${i}">${t}</button>`).join("");
  $$("#pB button").forEach((x) => (x.onclick = () => { mode = +x.dataset.i; $$("#pB button").forEach((y) => y.classList.toggle("pri", y === x)); upd(); }));
  a = Lib.slider($("#p1"), { id: "pa", label: "N or A ", min: 1, max: 12, value: 3, onInput: upd });
  b = Lib.slider($("#p2"), { id: "pb", label: "B ", min: 1, max: 20, value: 8, onInput: upd });
  inp.addEventListener("input", upd); upd();
})();
Lib.classify($("#cl1"), { prompt: "A student wants to use strings in Paper 2 pseudocode. Sort each line.", buckets: [{"label": "Earns the mark"}, {"label": "Loses the mark"}], items: [{"text": "Initial ← SUBSTRING(Name, 1, 1)", "b": 0}, {"text": "Last ← SUBSTRING(Word, LENGTH(Word), 1)", "b": 0}, {"text": "OUTPUT UCASE(Name)", "b": 0}, {"text": "UNTIL LENGTH(Code) = 6", "b": 0}, {"text": "IF SUBSTRING(Code, 1, 2) = \"GY\"", "b": 0}, {"text": "SUBSTRING(Name, 0, 1) for the first letter", "b": 1}, {"text": "UCASE(Name) on a line by itself", "b": 1}, {"text": "Initial ← Name[0]", "b": 1}, {"text": "UNTIL LENGTH = 6", "b": 1}, {"text": "SUBSTRING(Code, 4, 6) for positions 4 to 6", "b": 1}], done: "The result must be used, positions start at 1, and the third value is how many." });
Lib.match($("#m1"), { prompt: "Match the term to its meaning.", pairs: [["LENGTH(\"Hoi An\")", "6"], ["SUBSTRING(\"Hoi An\", 5, 2)", "\"An\""], ["UCASE(\"Hoi An\")", "\"HOI AN\""], ["LCASE(\"Hoi An\")", "\"hoi an\""], ["SUBSTRING(\"Hoi An\", 1, 3)", "\"Hoi\""], ["SUBSTRING(\"Hoi An\", LENGTH(\"Hoi An\"), 1)", "\"n\""]], done: "Spaces count, and positions start at 1." });
Lib.order($("#o1"), { prompt: "Count how many times the letter a appears in a word, in capitals or not.", items: ["INPUT Word", "Total ← 0", "FOR Index ← 1 TO LENGTH(Word)", "Letter ← LCASE(SUBSTRING(Word, Index, 1))", "IF Letter = 'a' THEN Total ← Total + 1 ENDIF", "NEXT Index", "OUTPUT Total"], done: "Input, set the total, loop, extract and change case, test, end loop, output." });
Lib.calc($("#c1"), { qs: [
  {"q": "Code ← \"HUE-2027-04\". What start position does SUBSTRING need to extract 2027?", "a": 5, "sol": "H1 U2 E3 -4, so 2 is at position <b>5</b>."},
  {"q": "Code ← \"HUE-2027-04\". What does SUBSTRING(Code, 10, 2) return?", "t": ["04"], "sol": "Position 10 is 0, and 2 characters give <b>04</b>."},
  {"q": "What is LENGTH(\"Dragon Bridge\")?", "a": 13, "sol": "Dragon (6) + space (1) + Bridge (6) = <b>13</b>."},
  {"q": "Word ← \"KEYBOARD\". What does SUBSTRING(Word, LENGTH(Word) - 4, 5) return?", "t": ["BOARD"], "sol": "8 - 4 = position 4, take 5: <b>BOARD</b>."},
  {"q": "You want positions 6 to 11 of a string. How many characters is that?", "a": 6, "sol": "11 - 6 + 1 = <b>6</b>."},
  {"q": "Word ← \"PROGRAM\". What does SUBSTRING(Word, 4, LENGTH(Word) - 3) return?", "t": ["GRAM"], "sol": "Start at 4, take 7 - 3 = 4: <b>GRAM</b>."},
] });
Lib.quiz($("#qz1"), { qs: [
  { q: "What does SUBSTRING(\"Marble\", 2, 3) return?", opts: ["arb", "ar", "Mar", "rbl"], a: 0, why: "Start at position 2 (a) and take 3 characters." },
  { q: "Code is \"VN-482-K\". Which line extracts 482?", opts: ["SUBSTRING(Code, 4, 3)", "SUBSTRING(Code, 3, 3)", "SUBSTRING(Code, 4, 6)", "SUBSTRING(Code, 3, 6)"], a: 0, why: "4 is at position 4, and there are 3 digits." },
  { q: "Which gives the last character of any string Word?", opts: ["SUBSTRING(Word, LENGTH(Word), 1)", "SUBSTRING(Word, LENGTH(Word) - 1, 1)", "SUBSTRING(Word, 1, LENGTH(Word))", "SUBSTRING(Word, -1, 1)"], a: 0, why: "The last position equals the length." },
  { q: "Which loop test finds that a code is exactly 5 characters?", opts: ["UNTIL LENGTH(Code) = 5", "UNTIL LENGTH(Code) <> 5", "UNTIL Code = 5", "UNTIL SUBSTRING(Code, 5, 1)"], a: 0, why: "REPEAT stops when the condition becomes TRUE." },
  { q: "Why does a line containing only UCASE(Name) earn nothing?", opts: ["The result is not stored, output or compared", "UCASE needs two values", "UCASE only works on characters", "It must be in a loop"], a: 0, why: "A function returns a value, which must be used." },
] });
Lib.cards($("#fc1"), { cards: [
  ["LENGTH", "Returns the number of characters in a string, spaces included."],
  ["SUBSTRING", "SUBSTRING(String, Start, Number): takes Number characters from Start."],
  ["UCASE / LCASE", "Return the string in upper or lower case."],
  ["Position 1", "The first character in exam pseudocode."],
  ["Last character", "SUBSTRING(S, LENGTH(S), 1)"],
  ["Positions A to B", "Number of characters = B - A + 1."],
  ["Format check", "Testing part of a string with SUBSTRING."],
  ["Length check", "Testing LENGTH of the input, usually in a loop."],
] });
