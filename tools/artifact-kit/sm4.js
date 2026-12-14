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

/* ---------- flowchart animation ---------- */
/* chart: {nodes:[{id,k:'term'|'proc'|'io'|'dec',x,y,w,h,t}], lines:[[x1,y1,x2,y2,arrowDir?]], labels:[[x,y,text]]}
   frame: {cap, ps, py, n (active node id), vars [[k,v]], hl, out, cond [text, bool], pass} */
function fcSvg(c, f) {
  let s = "";
  const arr = (x, y, d) => { const a = 7, p = { r: [[x, y], [x - a * 1.5, y - a], [x - a * 1.5, y + a]], l: [[x, y], [x + a * 1.5, y - a], [x + a * 1.5, y + a]], u: [[x, y], [x - a, y + a * 1.5], [x + a, y + a * 1.5]], d: [[x, y], [x - a, y - a * 1.5], [x + a, y - a * 1.5]] }[d]; return `<polygon points="${p.map((q) => q.join(",")).join(" ")}" style="fill:var(--muted)"/>`; };
  c.lines.forEach((l) => { s += SV.line(l[0], l[1], l[2], l[3], "", { style: "stroke:var(--muted);stroke-width:2" }); if (l[4]) s += arr(l[2], l[3], l[4]); });
  c.nodes.forEach((n) => {
    const on = n.id === f.n, st = `fill:${on ? "var(--accent-soft)" : "var(--surface)"};stroke:${on ? ACC : MUT};stroke-width:${on ? 4 : 2}`;
    const x0 = n.x - n.w / 2, y0 = n.y - n.h / 2;
    if (n.k === "dec") s += `<polygon points="${n.x},${y0} ${x0 + n.w},${n.y} ${n.x},${y0 + n.h} ${x0},${n.y}" style="${st}"/>`;
    else if (n.k === "io") s += `<polygon points="${x0 + 12},${y0} ${x0 + n.w},${y0} ${x0 + n.w - 12},${y0 + n.h} ${x0},${y0 + n.h}" style="${st}"/>`;
    else s += SV.rect(x0, y0, n.w, n.h, "", { rx: n.k === "term" ? n.h / 2 : 6, style: st });
    s += SV.text(n.x, n.y + 5, esc(n.t), "lbl bd", { "text-anchor": "middle", style: "font-size:13px;font-family:var(--mono)" });
  });
  (c.labels || []).forEach((l) => (s += SV.text(l[0], l[1], l[2], "sm bd", { "text-anchor": "middle" })));
  // right-hand panel: pass, variables, condition, output
  const X = 432, W = 272;
  s += SV.text(X, 28, f.pass ? "Pass " + f.pass : "Before the loop", "lbl bd t1", { "text-anchor": "start" });
  const vs = f.vars || [], m = vs.length;
  if (m) {
    const g = 10, w = Math.floor((W - (m - 1) * g) / m);
    vs.forEach(([k, v], i) => {
      const x = X + i * (w + g), hi = (f.hl || []).includes(k), t = String(fv(v));
      s += SV.rect(x, 44, w, 64, "", { rx: 10, style: `fill:var(--surface);stroke:${hi ? ACC : MUT};stroke-width:${hi ? 4 : 2}` });
      s += SV.text(x + w / 2, 64, k, "sm", { "text-anchor": "middle" });
      s += SV.text(x + w / 2, 94, t, "lbl bd", { "text-anchor": "middle", style: `font-size:${t.length > 8 ? 13 : 19}px;font-family:var(--mono)` });
    });
  }
  if (f.cond) {
    s += SV.rect(X, 126, W, 58, "", { rx: 10, style: `fill:var(--soft);stroke:${f.cond[1] ? GOOD : BAD};stroke-width:2` });
    s += SV.text(X + W / 2, 148, f.cond[0], "lbl bd", { "text-anchor": "middle", style: "font-family:var(--mono);font-size:14px" });
    s += SV.text(X + W / 2, 172, f.cond[1] ? "TRUE" : "FALSE", "lbl bd " + (f.cond[1] ? "t3" : "t2"), { "text-anchor": "middle" });
  } else if (f.note) s += SV.text(X + W / 2, 160, f.note, "lbl bd " + (f.nc || "t1"), { "text-anchor": "middle" });
  let ot = (f.out || []).join("  "); if (ot.length > 26) ot = "…" + ot.slice(-25);
  s += SV.rect(X, 204, W, 64, "", { rx: 10, style: "fill:var(--soft);stroke:var(--line);stroke-width:2" });
  s += SV.text(X + 12, 224, "Output", "sm", { "text-anchor": "start" });
  s += SV.text(X + 12, 252, esc(ot), "lbl bd", { "text-anchor": "start", style: "font-family:var(--mono);font-size:15px" });
  if (f.inp) {
    const t = f.inp.length ? "Still to type: " + f.inp.map(fv).join("  ") : "Nothing left to type";
    s += SV.rect(X, 286, W, 40, "", { rx: 10, style: "fill:var(--surface);stroke:var(--line);stroke-width:2" });
    s += SV.text(X + W / 2, 311, esc(t), "sm bd", { "text-anchor": "middle", style: "font-family:var(--mono)" });
  }
  return s;
}
function flow(el, o) {
  Lib.algo(el, { w: 720, h: 400, label: o.label, pseudo: o.pseudo, py: o.py, dwell: o.dwell || 2200, frames: o.frames.map((f) => ({ cap: f.cap, ps: f.ps, py: f.py, svg: fcSvg(o.chart, f) })) });
}

/* ---------- gap fill: lines with [[answer|alternative]] gaps ---------- */
const norm = (s) => String(s).replace(/<-/g, "←").replace(/[“”]/g, '"').replace(/\s+/g, " ").trim().toUpperCase();
function gaps(el, o) {
  el.classList.add("gp");
  const ans = [];
  const body = o.lines.map((l) => l.split(/(\[\[.+?\]\])/).map((p) => {
    const m = p.match(/^\[\[(.+)\]\]$/); if (!m) return esc(p);
    const alts = m[1].split("|"); ans.push(alts); const w = Math.max(...alts.map((a) => a.length));
    return `<input data-k="${ans.length - 1}" size="${Math.max(2, w + 1)}" autocomplete="off" autocapitalize="off" spellcheck="false" aria-label="Gap ${ans.length}">`;
  }).join("")).map((l) => `<span class="ln">${l || " "}</span>`).join("");
  el.innerHTML = `${o.prompt ? `<p>${o.prompt}</p>` : ""}<pre class="cp">${body}</pre><div class="row"><button class="b pri" data-a="c">Check</button><button class="b" data-a="s">Show answers</button><button class="b" data-a="r">Clear</button></div><div class="msg" aria-live="polite"></div>`;
  const ins = $$("input", el), msg = $(".msg", el);
  $("[data-a=c]", el).onclick = () => { let ok = 0; ins.forEach((i) => { const g = ans[+i.dataset.k].some((a) => norm(a) === norm(i.value)); i.classList.toggle("ok", g); i.classList.toggle("no", !g); if (g) ok++; });
    msg.textContent = ok === ins.length ? "All correct. " + (o.done || "") : `${ok} of ${ins.length} correct. Fix the red ones.`; };
  $("[data-a=s]", el).onclick = () => { ins.forEach((i) => { i.value = ans[+i.dataset.k][0]; i.classList.remove("no"); i.classList.add("ok"); }); msg.textContent = o.done || ""; };
  $("[data-a=r]", el).onclick = () => { ins.forEach((i) => { i.value = ""; i.classList.remove("ok", "no"); }); msg.textContent = ""; };
}

/* ---------- trace table: cells "=x" are given, "" stays empty, anything else is typed ---------- */
function ttab(el, o) {
  el.classList.add("tt");
  const nq = (s) => norm(s).replace(/^"(.*)"$/, "$1");
  el.innerHTML = `${o.prompt ? `<p>${o.prompt}</p>` : ""}${o.code ? `<pre class="cp" style="background:var(--surface);border:1px solid var(--line);border-radius:10px">${o.code.map((l) => `<span class="ln">${esc(l) || " "}</span>`).join("")}</pre>` : ""}
    <div class="tw"><table><tr>${o.cols.map((c) => `<th>${c}</th>`).join("")}</tr>${o.rows.map((r) => `<tr>${r.map((c) => c === "" ? `<td></td>` : c[0] === "=" ? `<td class="given">${esc(c.slice(1))}</td>` : `<td><input data-a="${esc(c)}" autocomplete="off" autocapitalize="off" spellcheck="false" aria-label="cell"></td>`).join("")}</tr>`).join("")}</table></div>
    <div class="row"><button class="b pri" data-a="c">Check</button><button class="b" data-a="s">Show answers</button><button class="b" data-a="r">Clear</button></div><div class="msg" aria-live="polite"></div>`;
  const ins = $$("input", el), msg = $(".msg", el);
  $("[data-a=c]", el).onclick = () => { let ok = 0; ins.forEach((i) => { const g = i.dataset.a.split("|").some((a) => nq(a) === nq(i.value)); i.classList.toggle("ok", g); i.classList.toggle("no", !g); if (g) ok++; });
    msg.textContent = ok === ins.length ? "All correct. " + (o.done || "") : `${ok} of ${ins.length} cells correct. Leave a cell empty only when nothing changes on that row.`; };
  $("[data-a=s]", el).onclick = () => { ins.forEach((i) => { i.value = i.dataset.a.split("|")[0]; i.classList.remove("no"); i.classList.add("ok"); }); msg.textContent = o.done || ""; };
  $("[data-a=r]", el).onclick = () => { ins.forEach((i) => { i.value = ""; i.classList.remove("ok", "no"); }); msg.textContent = ""; };
}

/* ---------- structure recall: [[n:word]] is blanked from level n up; the last level is a blank page ---------- */
function recall(el, o) {
  el.classList.add("rc");
  const names = o.levels || ["Level 1: keywords", "Level 2: more gone", "Level 3: nearly all", "Blank page"];
  el.innerHTML = `${o.prompt ? `<p>${o.prompt}</p>` : ""}<div class="lv">${names.map((n, i) => `<button class="b" data-l="${i + 1}" aria-pressed="false">${n}</button>`).join("")}</div><div class="stage"></div>`;
  const stage = $(".stage", el), bs = $$("[data-l]", el);
  const show = (L) => {
    bs.forEach((b) => b.setAttribute("aria-pressed", +b.dataset.l === L));
    if (L === names.length) {
      stage.innerHTML = `<p>Write the whole structure from memory, then compare.</p><textarea spellcheck="false" aria-label="Write the structure"></textarea><div class="row"><button class="b pri" data-a="m">Compare with the model</button></div><pre class="cp" hidden style="background:var(--surface);border:1px solid var(--line);border-radius:10px;margin-top:8px">${o.lines.map((l) => `<span class="ln">${esc(l.replace(/\[\[\d:(.+?)\]\]/g, "$1")) || " "}</span>`).join("")}</pre>`;
      $("[data-a=m]", stage).onclick = () => ($("pre", stage).hidden = false);
      return;
    }
    gaps(stage, { lines: o.lines.map((l) => l.replace(/\[\[(\d):(.+?)\]\]/g, (m, n, w) => (+n <= L ? `[[${w}]]` : w))), done: L < names.length - 1 ? "Now try the next level." : "Now try the blank page." });
  };
  bs.forEach((b) => (b.onclick = () => show(+b.dataset.l))); show(1);
}
Lib.codePanel($("#ex1"), { pseudo: ["Number ← [4, 9, 7, 2, 5]", "FOR Index ← 1 TO 5", "    IF Number[Index] = 7", "      THEN", "        OUTPUT \"Found it\"", "    ENDIF", "NEXT Index"], py: ["number = [4, 9, 7, 2, 5]", "for index in range(5):", "    if number[index] == 7:", "        print(\"Found it\")"] });
Lib.codePanel($("#ex2"), { pseudo: ["Name ← [\"Lan\", \"Huy\", \"Mai\", \"Tom\"]", "INPUT Wanted", "FOR Index ← 1 TO 4", "    IF Name[Index] = Wanted", "      THEN", "        OUTPUT \"Found at position \", Index", "    ENDIF", "NEXT Index"], py: ["name = [\"Lan\", \"Huy\", \"Mai\", \"Tom\"]", "wanted = input()", "for index in range(4):", "    if name[index] == wanted:", "        print(\"Found at position\", index + 1)"] });
Lib.codePanel($("#ex3"), { pseudo: ["Fruit ← [\"apple\", \"banana\", \"mango\", \"kiwi\"]", "INPUT Wanted", "Found ← FALSE", "FOR Index ← 1 TO 4", "    IF Fruit[Index] = Wanted", "      THEN", "        Found ← TRUE", "    ENDIF", "NEXT Index", "IF Found", "  THEN", "    OUTPUT \"In stock\"", "  ELSE", "    OUTPUT \"Not in stock\"", "ENDIF"], py: ["fruit = [\"apple\", \"banana\", \"mango\", \"kiwi\"]", "wanted = input()", "found = False", "for index in range(4):", "    if fruit[index] == wanted:", "        found = True", "if found:", "    print(\"In stock\")", "else:", "    print(\"Not in stock\")"] });
Lib.codePanel($("#ex4"), { pseudo: ["Item ← [\"pen\", \"ruler\", \"bag\"]", "Price ← [5, 8, 120]", "INPUT Wanted", "FOR Index ← 1 TO 3", "    IF Item[Index] = Wanted", "      THEN", "        OUTPUT Price[Index]", "    ENDIF", "NEXT Index"], py: ["item = [\"pen\", \"ruler\", \"bag\"]", "price = [5, 8, 120]", "wanted = input()", "for index in range(3):", "    if item[index] == wanted:", "        print(price[index])"] });
Lib.codePanel($("#ex5"), { pseudo: ["Colour ← [\"red\", \"blue\", \"red\", \"green\", \"red\"]", "Count ← 0", "FOR Index ← 1 TO 5", "    IF Colour[Index] = \"red\"", "      THEN", "        Count ← Count + 1", "    ENDIF", "NEXT Index", "OUTPUT Count"], py: ["colour = [\"red\", \"blue\", \"red\", \"green\", \"red\"]", "count = 0", "for index in range(5):", "    if colour[index] == \"red\":", "        count = count + 1", "print(count)"] });
Lib.codePanel($("#ex6"), { pseudo: ["Code ← [31, 14, 25, 48, 19, 52]", "INPUT Wanted", "Found ← FALSE", "Index ← 1", "WHILE Index <= 6 AND NOT Found DO", "    IF Code[Index] = Wanted", "      THEN", "        Found ← TRUE", "      ELSE", "        Index ← Index + 1", "    ENDIF", "ENDWHILE", "IF Found", "  THEN", "    OUTPUT \"Found at \", Index", "  ELSE", "    OUTPUT \"Not found\"", "ENDIF"], py: ["code = [31, 14, 25, 48, 19, 52]", "wanted = int(input())", "found = False", "index = 0", "while index < 6 and not found:", "    if code[index] == wanted:", "        found = True", "    else:", "        index = index + 1", "if found:", "    print(\"Found at\", index + 1)", "else:", "    print(\"Not found\")"] });
tr($("#a1"), { label: "Linear search: found", title: "Looking for 8", pseudo: ["INPUT Wanted", "Found ← FALSE", "FOR Index ← 1 TO 6", "    IF Number[Index] = Wanted", "      THEN", "        Found ← TRUE", "    ENDIF", "NEXT Index", "IF Found", "  THEN", "    OUTPUT \"Found\"", "  ELSE", "    OUTPUT \"Not found\"", "ENDIF"], py: ["wanted = int(input())", "found = False", "for index in range(6):", "    if number[index] == wanted:", "        found = True", "if found:", "    print(\"Found\")", "else:", "    print(\"Not found\")"], frames: [{"cap": "We are looking for <b>8</b>. Found starts FALSE.", "ps": [0, 1], "py": [0, 1], "vars": [["Wanted", 8], ["Index", null], ["Found", false]], "hl": [], "out": [], "cells": [12, 5, 19, 8, 3, 14], "cc": {}}, {"cap": "Is Number[1] the one? It holds 12.", "ps": [2, 3], "py": [2, 3], "vars": [["Wanted", 8], ["Index", 1], ["Found", false]], "hl": ["Index"], "out": [], "cells": [12, 5, 19, 8, 3, 14], "cc": {"0": "cur"}, "cond": ["12 = 8", false]}, {"cap": "Is Number[2] the one? It holds 5.", "ps": [2, 3], "py": [2, 3], "vars": [["Wanted", 8], ["Index", 2], ["Found", false]], "hl": ["Index"], "out": [], "cells": [12, 5, 19, 8, 3, 14], "cc": {"0": "no", "1": "cur"}, "cond": ["5 = 8", false]}, {"cap": "Is Number[3] the one? It holds 19.", "ps": [2, 3], "py": [2, 3], "vars": [["Wanted", 8], ["Index", 3], ["Found", false]], "hl": ["Index"], "out": [], "cells": [12, 5, 19, 8, 3, 14], "cc": {"0": "no", "1": "no", "2": "cur"}, "cond": ["19 = 8", false]}, {"cap": "Is Number[4] the one? It holds 8.", "ps": [2, 3], "py": [2, 3], "vars": [["Wanted", 8], ["Index", 4], ["Found", false]], "hl": ["Index"], "out": [], "cells": [12, 5, 19, 8, 3, 14], "cc": {"0": "no", "1": "no", "2": "no", "3": "cur"}, "cond": ["8 = 8", true]}, {"cap": "Yes! <b>Found ← TRUE</b>.", "ps": [5], "py": [4], "vars": [["Wanted", 8], ["Index", 4], ["Found", true]], "hl": ["Found"], "out": [], "cells": [12, 5, 19, 8, 3, 14], "cc": {"0": "no", "1": "no", "2": "no", "3": "ok"}}, {"cap": "Is Number[5] the one? It holds 3.", "ps": [2, 3], "py": [2, 3], "vars": [["Wanted", 8], ["Index", 5], ["Found", true]], "hl": ["Index"], "out": [], "cells": [12, 5, 19, 8, 3, 14], "cc": {"0": "no", "1": "no", "2": "no", "3": "ok", "4": "cur"}, "cond": ["3 = 8", false]}, {"cap": "Is Number[6] the one? It holds 14.", "ps": [2, 3], "py": [2, 3], "vars": [["Wanted", 8], ["Index", 6], ["Found", true]], "hl": ["Index"], "out": [], "cells": [12, 5, 19, 8, 3, 14], "cc": {"0": "no", "1": "no", "2": "no", "3": "ok", "4": "no", "5": "cur"}, "cond": ["14 = 8", false]}, {"cap": "The loop is over. Check the flag.", "ps": [8, 10], "py": [5, 6], "vars": [["Wanted", 8], ["Index", 6], ["Found", true]], "hl": [], "out": ["Found"], "cells": [12, 5, 19, 8, 3, 14], "cc": {"0": "no", "1": "no", "2": "no", "3": "ok", "4": "no", "5": "no"}}] });
tr($("#a2"), { label: "Linear search: not found", title: "Looking for 10", pseudo: ["INPUT Wanted", "Found ← FALSE", "FOR Index ← 1 TO 6", "    IF Number[Index] = Wanted", "      THEN", "        Found ← TRUE", "    ENDIF", "NEXT Index", "IF Found", "  THEN", "    OUTPUT \"Found\"", "  ELSE", "    OUTPUT \"Not found\"", "ENDIF"], py: ["wanted = int(input())", "found = False", "for index in range(6):", "    if number[index] == wanted:", "        found = True", "if found:", "    print(\"Found\")", "else:", "    print(\"Not found\")"], frames: [{"cap": "We are looking for <b>10</b>. Found starts FALSE.", "ps": [0, 1], "py": [0, 1], "vars": [["Wanted", 10], ["Index", null], ["Found", false]], "hl": [], "out": [], "cells": [12, 5, 19, 8, 3, 14], "cc": {}}, {"cap": "Is Number[1] the one? It holds 12.", "ps": [2, 3], "py": [2, 3], "vars": [["Wanted", 10], ["Index", 1], ["Found", false]], "hl": ["Index"], "out": [], "cells": [12, 5, 19, 8, 3, 14], "cc": {"0": "cur"}, "cond": ["12 = 10", false]}, {"cap": "Is Number[2] the one? It holds 5.", "ps": [2, 3], "py": [2, 3], "vars": [["Wanted", 10], ["Index", 2], ["Found", false]], "hl": ["Index"], "out": [], "cells": [12, 5, 19, 8, 3, 14], "cc": {"0": "no", "1": "cur"}, "cond": ["5 = 10", false]}, {"cap": "Is Number[3] the one? It holds 19.", "ps": [2, 3], "py": [2, 3], "vars": [["Wanted", 10], ["Index", 3], ["Found", false]], "hl": ["Index"], "out": [], "cells": [12, 5, 19, 8, 3, 14], "cc": {"0": "no", "1": "no", "2": "cur"}, "cond": ["19 = 10", false]}, {"cap": "Is Number[4] the one? It holds 8.", "ps": [2, 3], "py": [2, 3], "vars": [["Wanted", 10], ["Index", 4], ["Found", false]], "hl": ["Index"], "out": [], "cells": [12, 5, 19, 8, 3, 14], "cc": {"0": "no", "1": "no", "2": "no", "3": "cur"}, "cond": ["8 = 10", false]}, {"cap": "Is Number[5] the one? It holds 3.", "ps": [2, 3], "py": [2, 3], "vars": [["Wanted", 10], ["Index", 5], ["Found", false]], "hl": ["Index"], "out": [], "cells": [12, 5, 19, 8, 3, 14], "cc": {"0": "no", "1": "no", "2": "no", "3": "no", "4": "cur"}, "cond": ["3 = 10", false]}, {"cap": "Is Number[6] the one? It holds 14.", "ps": [2, 3], "py": [2, 3], "vars": [["Wanted", 10], ["Index", 6], ["Found", false]], "hl": ["Index"], "out": [], "cells": [12, 5, 19, 8, 3, 14], "cc": {"0": "no", "1": "no", "2": "no", "3": "no", "4": "no", "5": "cur"}, "cond": ["14 = 10", false]}, {"cap": "The loop is over. Check the flag.", "ps": [8, 12], "py": [7, 8], "vars": [["Wanted", 10], ["Index", 6], ["Found", false]], "hl": [], "out": ["Not found"], "cells": [12, 5, 19, 8, 3, 14], "cc": {"0": "no", "1": "no", "2": "no", "3": "no", "4": "no", "5": "no"}}] });

recall($("#rc1"), { lines: ["[[2:Found]] ← [[1:FALSE]]", "[[1:FOR]] Index ← 1 [[1:TO]] 10", "    [[2:IF]] List[[[3:Index]]] [[1:=]] Wanted", "      THEN", "        [[2:Found]] ← [[1:TRUE]]", "    [[3:ENDIF]]", "[[1:NEXT]] [[3:Index]]"] });
const N4 = "    ";
Lib.order($("#o1"), { prompt: "Put the lines in order.", items: ["INPUT Wanted", "Found ← FALSE", "FOR Index ← 1 TO 10", N4 + "IF List[Index] = Wanted", N4 + N4 + "THEN Found ← TRUE", N4 + "ENDIF", "NEXT Index", "IF NOT Found THEN OUTPUT \"Missing\""], done: "Set up, loop, compare, report." });
(() => { const go = () => { const a = nums($("#li").value), v = +$("#lv").value, at = a.indexOf(v), k = at < 0 ? a.length : at + 1; $("#lt").innerHTML = `<div class="tw"><table class="t"><tr><th>Position</th><th>Item</th><th>Same as ${v}?</th></tr>${a.slice(0, k).map((n, i) => `<tr><td>${i + 1}</td><td>${n}</td><td>${n === v ? "<b>YES</b>" : "no"}</td></tr>`).join("")}</table></div><p><b>${at < 0 ? "Not found" : "Found at position " + (at + 1)}</b> after ${k} comparisons.</p>`; }; $("#li").oninput = $("#lv").oninput = go; go(); })();
gaps($("#g1"), { prompt: "Search Pet[1:20] for \"cat\".", lines: ["Found ← [[FALSE]]", "FOR Index ← 1 TO [[20]]", '    IF Pet[ [[Index]] ] = "cat"', "      THEN", "        Found ← [[TRUE]]", "    ENDIF", "[[NEXT]] Index", "IF Found", "  THEN", '    OUTPUT "Yes"', "  [[ELSE]]", '    OUTPUT "No"', "ENDIF"] });
Lib.calc($("#c1"), { qs: [
  { q: "Looking for 8", a: 1, sol: "It is first." }, { q: "Looking for 6", a: 4, sol: "Fourth item." }, { q: "Looking for 9", a: 6, sol: "Last item." }, { q: "Looking for 100", a: 6, sol: "Every item is checked before we know it is missing." }] });
ttab($("#tt1"), { prompt: "List is [4, 7, 2, 9] and Wanted is 2. Only fill Found when it changes.", code: ["Found ← FALSE", "FOR Index ← 1 TO 4", "    IF List[Index] = Wanted", "      THEN", "        Found ← TRUE", "    ENDIF", "NEXT Index", "OUTPUT Found"], cols: ["Index", "List[Index]", "Found", "OUTPUT"],
  rows: [["", "", "=FALSE", ""], ["=1", "4", "", ""], ["=2", "7", "", ""], ["=3", "2", "TRUE", ""], ["=4", "9", "", ""], ["", "", "", "TRUE"]], done: "The FOR loop carries on to the end even after finding it." });
Lib.quiz($("#qz1"), { qs: [
  { q: "IF Index = Wanted is used in the search. What is wrong?", opts: ["It compares the position, not the item", "Nothing", "It needs >", "Wanted should be 0"], a: 0, why: "Use List[Index] = Wanted." },
  { q: "ELSE Found ← FALSE is added inside the loop. What goes wrong?", opts: ["A later mismatch wipes out an earlier match", "Nothing", "The loop never ends", "It searches twice"], a: 0, why: "Only the last item would decide the answer." },
  { q: "Does the list need to be in order?", opts: ["No", "Yes", "Only for names", "Only for numbers"], a: 0, why: "Every item is checked." }] });
Lib.cards($("#fc1"), { cards: [["Linear search", "Checking each item in turn until it is found or the list ends."], ["Flag", "A Boolean variable that records whether something has happened."], ["Index", "The position of an item in an array."], ["Comparison", "One test of an item against the value wanted."]] });

