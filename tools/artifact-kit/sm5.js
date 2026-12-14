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
Lib.codePanel($("#ex1"), { pseudo: ["A ← 3", "B ← 8", "Temp ← A", "A ← B", "B ← Temp", "OUTPUT A, B"], py: ["a = 3", "b = 8", "temp = a", "a = b", "b = temp", "print(a, b)"] });
Lib.codePanel($("#ex2"), { pseudo: ["INPUT A", "INPUT B", "IF A > B", "  THEN", "    Temp ← A", "    A ← B", "    B ← Temp", "ENDIF", "OUTPUT A, B"], py: ["a = int(input())", "b = int(input())", "if a > b:", "    temp = a", "    a = b", "    b = temp", "print(a, b)"] });
Lib.codePanel($("#ex3"), { pseudo: ["Num ← [6, 2, 9, 4]", "FOR Index ← 1 TO 3", "    IF Num[Index] > Num[Index + 1]", "      THEN", "        Temp ← Num[Index]", "        Num[Index] ← Num[Index + 1]", "        Num[Index + 1] ← Temp", "    ENDIF", "NEXT Index", "OUTPUT Num"], py: ["num = [6, 2, 9, 4]", "for index in range(3):", "    if num[index] > num[index + 1]:", "        temp = num[index]", "        num[index] = num[index + 1]", "        num[index + 1] = temp", "print(num)"] });
Lib.codePanel($("#ex4"), { pseudo: ["Num ← [6, 2, 9, 4]", "FOR Pass ← 1 TO 3", "    FOR Index ← 1 TO 3", "        IF Num[Index] > Num[Index + 1]", "          THEN", "            Temp ← Num[Index]", "            Num[Index] ← Num[Index + 1]", "            Num[Index + 1] ← Temp", "        ENDIF", "    NEXT Index", "NEXT Pass", "OUTPUT Num"], py: ["num = [6, 2, 9, 4]", "for pass_num in range(3):", "    for index in range(3):", "        if num[index] > num[index + 1]:", "            temp = num[index]", "            num[index] = num[index + 1]", "            num[index + 1] = temp", "print(num)"] });
Lib.codePanel($("#ex5"), { pseudo: ["Num ← [6, 2, 9, 4]", "FOR Pass ← 1 TO 3", "    FOR Index ← 1 TO 3", "        IF Num[Index] < Num[Index + 1]", "          THEN", "            Temp ← Num[Index]", "            Num[Index] ← Num[Index + 1]", "            Num[Index + 1] ← Temp", "        ENDIF", "    NEXT Index", "NEXT Pass", "OUTPUT Num"], py: ["num = [6, 2, 9, 4]", "for pass_num in range(3):", "    for index in range(3):", "        if num[index] < num[index + 1]:", "            temp = num[index]", "            num[index] = num[index + 1]", "            num[index + 1] = temp", "print(num)"] });
Lib.codePanel($("#ex6"), { pseudo: ["Name ← [\"Zed\", \"Amy\", \"Max\"]", "FOR Pass ← 1 TO 2", "    FOR Index ← 1 TO 2", "        IF Name[Index] > Name[Index + 1]", "          THEN", "            Temp ← Name[Index]", "            Name[Index] ← Name[Index + 1]", "            Name[Index + 1] ← Temp", "        ENDIF", "    NEXT Index", "NEXT Pass", "OUTPUT Name"], py: ["name = [\"Zed\", \"Amy\", \"Max\"]", "for pass_num in range(2):", "    for index in range(2):", "        if name[index] > name[index + 1]:", "            temp = name[index]", "            name[index] = name[index + 1]", "            name[index + 1] = temp", "print(name)"] });
Lib.codePanel($("#ex7"), { pseudo: ["Num ← [2, 1, 3, 4, 5]", "REPEAT", "    Swapped ← FALSE", "    FOR Index ← 1 TO 4", "        IF Num[Index] > Num[Index + 1]", "          THEN", "            Temp ← Num[Index]", "            Num[Index] ← Num[Index + 1]", "            Num[Index + 1] ← Temp", "            Swapped ← TRUE", "        ENDIF", "    NEXT Index", "UNTIL NOT Swapped", "OUTPUT Num"], py: ["num = [2, 1, 3, 4, 5]", "swapped = True", "while swapped:", "    swapped = False", "    for index in range(4):", "        if num[index] > num[index + 1]:", "            temp = num[index]", "            num[index] = num[index + 1]", "            num[index + 1] = temp", "            swapped = True", "print(num)"] });
tr($("#a1"), { label: "One pass of a bubble sort", title: "One pass", pseudo: ["FOR Pass ← 1 TO 4", "    FOR Index ← 1 TO 4", "        IF Num[Index] > Num[Index + 1]", "          THEN", "            Temp ← Num[Index]", "            Num[Index] ← Num[Index + 1]", "            Num[Index + 1] ← Temp", "        ENDIF", "    NEXT Index", "NEXT Pass"], py: ["for pass_num in range(4):", "    for index in range(4):", "        if num[index] > num[index + 1]:", "            temp = num[index]", "            num[index] = num[index + 1]", "            num[index + 1] = temp"], frames: [{"cap": "Compare neighbours from left to right. Swap when the left one is bigger.", "ps": [0], "py": [0], "vars": [["Pass", null], ["Index", null], ["Temp", null]], "hl": [], "out": [], "cells": [5, 3, 8, 1, 4], "cc": {}}, {"cap": "Pass 1: compare positions 1 and 2.", "ps": [1, 2], "py": [1, 2], "vars": [["Pass", 1], ["Index", 1], ["Temp", null]], "hl": ["Index"], "out": [], "cells": [5, 3, 8, 1, 4], "cc": {"0": "cur", "1": "cur"}, "cond": ["5 > 3", true]}, {"cap": "Swap them, using Temp.", "ps": [4, 5, 6], "py": [3, 4, 5], "vars": [["Pass", 1], ["Index", 1], ["Temp", 5]], "hl": ["Temp"], "out": [], "cells": [3, 5, 8, 1, 4], "cc": {"0": "warn", "1": "warn"}}, {"cap": "Pass 1: compare positions 2 and 3.", "ps": [1, 2], "py": [1, 2], "vars": [["Pass", 1], ["Index", 2], ["Temp", 5]], "hl": ["Index"], "out": [], "cells": [3, 5, 8, 1, 4], "cc": {"1": "cur", "2": "cur"}, "cond": ["5 > 8", false]}, {"cap": "Pass 1: compare positions 3 and 4.", "ps": [1, 2], "py": [1, 2], "vars": [["Pass", 1], ["Index", 3], ["Temp", 5]], "hl": ["Index"], "out": [], "cells": [3, 5, 8, 1, 4], "cc": {"2": "cur", "3": "cur"}, "cond": ["8 > 1", true]}, {"cap": "Swap them, using Temp.", "ps": [4, 5, 6], "py": [3, 4, 5], "vars": [["Pass", 1], ["Index", 3], ["Temp", 8]], "hl": ["Temp"], "out": [], "cells": [3, 5, 1, 8, 4], "cc": {"2": "warn", "3": "warn"}}, {"cap": "Pass 1: compare positions 4 and 5.", "ps": [1, 2], "py": [1, 2], "vars": [["Pass", 1], ["Index", 4], ["Temp", 8]], "hl": ["Index"], "out": [], "cells": [3, 5, 1, 8, 4], "cc": {"3": "cur", "4": "cur"}, "cond": ["8 > 4", true]}, {"cap": "Swap them, using Temp.", "ps": [4, 5, 6], "py": [3, 4, 5], "vars": [["Pass", 1], ["Index", 4], ["Temp", 8]], "hl": ["Temp"], "out": [], "cells": [3, 5, 1, 4, 8], "cc": {"3": "warn", "4": "warn"}}, {"cap": "End of pass 1. <b>8</b> is in its final place.", "ps": [9], "py": [1], "vars": [["Pass", 1], ["Index", 4], ["Temp", 8]], "hl": [], "out": [], "cells": [3, 5, 1, 4, 8], "cc": {"4": "sorted"}}] });
tr($("#a2"), { label: "Full bubble sort", title: "Full sort", pseudo: ["FOR Pass ← 1 TO 4", "    FOR Index ← 1 TO 4", "        IF Num[Index] > Num[Index + 1]", "          THEN", "            Temp ← Num[Index]", "            Num[Index] ← Num[Index + 1]", "            Num[Index + 1] ← Temp", "        ENDIF", "    NEXT Index", "NEXT Pass"], py: ["for pass_num in range(4):", "    for index in range(4):", "        if num[index] > num[index + 1]:", "            temp = num[index]", "            num[index] = num[index + 1]", "            num[index + 1] = temp"], frames: [{"cap": "Compare neighbours from left to right. Swap when the left one is bigger.", "ps": [0], "py": [0], "vars": [["Pass", null], ["Index", null], ["Temp", null]], "hl": [], "out": [], "cells": [5, 3, 8, 1, 4], "cc": {}}, {"cap": "Pass 1: compare positions 1 and 2.", "ps": [1, 2], "py": [1, 2], "vars": [["Pass", 1], ["Index", 1], ["Temp", null]], "hl": ["Index"], "out": [], "cells": [5, 3, 8, 1, 4], "cc": {"0": "cur", "1": "cur"}, "cond": ["5 > 3", true]}, {"cap": "Swap them, using Temp.", "ps": [4, 5, 6], "py": [3, 4, 5], "vars": [["Pass", 1], ["Index", 1], ["Temp", 5]], "hl": ["Temp"], "out": [], "cells": [3, 5, 8, 1, 4], "cc": {"0": "warn", "1": "warn"}}, {"cap": "Pass 1: compare positions 2 and 3.", "ps": [1, 2], "py": [1, 2], "vars": [["Pass", 1], ["Index", 2], ["Temp", 5]], "hl": ["Index"], "out": [], "cells": [3, 5, 8, 1, 4], "cc": {"1": "cur", "2": "cur"}, "cond": ["5 > 8", false]}, {"cap": "Pass 1: compare positions 3 and 4.", "ps": [1, 2], "py": [1, 2], "vars": [["Pass", 1], ["Index", 3], ["Temp", 5]], "hl": ["Index"], "out": [], "cells": [3, 5, 8, 1, 4], "cc": {"2": "cur", "3": "cur"}, "cond": ["8 > 1", true]}, {"cap": "Swap them, using Temp.", "ps": [4, 5, 6], "py": [3, 4, 5], "vars": [["Pass", 1], ["Index", 3], ["Temp", 8]], "hl": ["Temp"], "out": [], "cells": [3, 5, 1, 8, 4], "cc": {"2": "warn", "3": "warn"}}, {"cap": "Pass 1: compare positions 4 and 5.", "ps": [1, 2], "py": [1, 2], "vars": [["Pass", 1], ["Index", 4], ["Temp", 8]], "hl": ["Index"], "out": [], "cells": [3, 5, 1, 8, 4], "cc": {"3": "cur", "4": "cur"}, "cond": ["8 > 4", true]}, {"cap": "Swap them, using Temp.", "ps": [4, 5, 6], "py": [3, 4, 5], "vars": [["Pass", 1], ["Index", 4], ["Temp", 8]], "hl": ["Temp"], "out": [], "cells": [3, 5, 1, 4, 8], "cc": {"3": "warn", "4": "warn"}}, {"cap": "End of pass 1. <b>8</b> is in its final place.", "ps": [9], "py": [1], "vars": [["Pass", 1], ["Index", 4], ["Temp", 8]], "hl": [], "out": [], "cells": [3, 5, 1, 4, 8], "cc": {"4": "sorted"}}, {"cap": "Pass 2: compare positions 1 and 2.", "ps": [1, 2], "py": [1, 2], "vars": [["Pass", 2], ["Index", 1], ["Temp", 8]], "hl": ["Index"], "out": [], "cells": [3, 5, 1, 4, 8], "cc": {"4": "sorted", "0": "cur", "1": "cur"}, "cond": ["3 > 5", false]}, {"cap": "Pass 2: compare positions 2 and 3.", "ps": [1, 2], "py": [1, 2], "vars": [["Pass", 2], ["Index", 2], ["Temp", 8]], "hl": ["Index"], "out": [], "cells": [3, 5, 1, 4, 8], "cc": {"4": "sorted", "1": "cur", "2": "cur"}, "cond": ["5 > 1", true]}, {"cap": "Swap them, using Temp.", "ps": [4, 5, 6], "py": [3, 4, 5], "vars": [["Pass", 2], ["Index", 2], ["Temp", 5]], "hl": ["Temp"], "out": [], "cells": [3, 1, 5, 4, 8], "cc": {"4": "sorted", "1": "warn", "2": "warn"}}, {"cap": "Pass 2: compare positions 3 and 4.", "ps": [1, 2], "py": [1, 2], "vars": [["Pass", 2], ["Index", 3], ["Temp", 5]], "hl": ["Index"], "out": [], "cells": [3, 1, 5, 4, 8], "cc": {"4": "sorted", "2": "cur", "3": "cur"}, "cond": ["5 > 4", true]}, {"cap": "Swap them, using Temp.", "ps": [4, 5, 6], "py": [3, 4, 5], "vars": [["Pass", 2], ["Index", 3], ["Temp", 5]], "hl": ["Temp"], "out": [], "cells": [3, 1, 4, 5, 8], "cc": {"4": "sorted", "2": "warn", "3": "warn"}}, {"cap": "Pass 2: compare positions 4 and 5.", "ps": [1, 2], "py": [1, 2], "vars": [["Pass", 2], ["Index", 4], ["Temp", 5]], "hl": ["Index"], "out": [], "cells": [3, 1, 4, 5, 8], "cc": {"4": "cur", "3": "cur"}, "cond": ["5 > 8", false]}, {"cap": "End of pass 2. <b>5</b> is in its final place.", "ps": [9], "py": [1], "vars": [["Pass", 2], ["Index", 4], ["Temp", 5]], "hl": [], "out": [], "cells": [3, 1, 4, 5, 8], "cc": {"4": "sorted", "3": "sorted"}}, {"cap": "Pass 3: compare positions 1 and 2.", "ps": [1, 2], "py": [1, 2], "vars": [["Pass", 3], ["Index", 1], ["Temp", 5]], "hl": ["Index"], "out": [], "cells": [3, 1, 4, 5, 8], "cc": {"4": "sorted", "3": "sorted", "0": "cur", "1": "cur"}, "cond": ["3 > 1", true]}, {"cap": "Swap them, using Temp.", "ps": [4, 5, 6], "py": [3, 4, 5], "vars": [["Pass", 3], ["Index", 1], ["Temp", 3]], "hl": ["Temp"], "out": [], "cells": [1, 3, 4, 5, 8], "cc": {"4": "sorted", "3": "sorted", "0": "warn", "1": "warn"}}, {"cap": "Pass 3: compare positions 2 and 3.", "ps": [1, 2], "py": [1, 2], "vars": [["Pass", 3], ["Index", 2], ["Temp", 3]], "hl": ["Index"], "out": [], "cells": [1, 3, 4, 5, 8], "cc": {"4": "sorted", "3": "sorted", "1": "cur", "2": "cur"}, "cond": ["3 > 4", false]}, {"cap": "Pass 3: compare positions 3 and 4.", "ps": [1, 2], "py": [1, 2], "vars": [["Pass", 3], ["Index", 3], ["Temp", 3]], "hl": ["Index"], "out": [], "cells": [1, 3, 4, 5, 8], "cc": {"4": "sorted", "3": "cur", "2": "cur"}, "cond": ["4 > 5", false]}, {"cap": "Pass 3: compare positions 4 and 5.", "ps": [1, 2], "py": [1, 2], "vars": [["Pass", 3], ["Index", 4], ["Temp", 3]], "hl": ["Index"], "out": [], "cells": [1, 3, 4, 5, 8], "cc": {"4": "cur", "3": "cur"}, "cond": ["5 > 8", false]}, {"cap": "End of pass 3. <b>4</b> is in its final place.", "ps": [9], "py": [1], "vars": [["Pass", 3], ["Index", 4], ["Temp", 3]], "hl": [], "out": [], "cells": [1, 3, 4, 5, 8], "cc": {"4": "sorted", "3": "sorted", "2": "sorted"}}, {"cap": "Pass 4: compare positions 1 and 2.", "ps": [1, 2], "py": [1, 2], "vars": [["Pass", 4], ["Index", 1], ["Temp", 3]], "hl": ["Index"], "out": [], "cells": [1, 3, 4, 5, 8], "cc": {"4": "sorted", "3": "sorted", "2": "sorted", "0": "cur", "1": "cur"}, "cond": ["1 > 3", false]}, {"cap": "Pass 4: compare positions 2 and 3.", "ps": [1, 2], "py": [1, 2], "vars": [["Pass", 4], ["Index", 2], ["Temp", 3]], "hl": ["Index"], "out": [], "cells": [1, 3, 4, 5, 8], "cc": {"4": "sorted", "3": "sorted", "2": "cur", "1": "cur"}, "cond": ["3 > 4", false]}, {"cap": "Pass 4: compare positions 3 and 4.", "ps": [1, 2], "py": [1, 2], "vars": [["Pass", 4], ["Index", 3], ["Temp", 3]], "hl": ["Index"], "out": [], "cells": [1, 3, 4, 5, 8], "cc": {"4": "sorted", "3": "cur", "2": "cur"}, "cond": ["4 > 5", false]}, {"cap": "Pass 4: compare positions 4 and 5.", "ps": [1, 2], "py": [1, 2], "vars": [["Pass", 4], ["Index", 4], ["Temp", 3]], "hl": ["Index"], "out": [], "cells": [1, 3, 4, 5, 8], "cc": {"4": "cur", "3": "cur", "2": "sorted"}, "cond": ["5 > 8", false]}, {"cap": "End of pass 4. <b>3</b> is in its final place.", "ps": [9], "py": [1], "vars": [["Pass", 4], ["Index", 4], ["Temp", 3]], "hl": [], "out": [], "cells": [1, 3, 4, 5, 8], "cc": {"4": "sorted", "3": "sorted", "2": "sorted", "1": "sorted"}}] });

recall($("#rc1"), { prompt: "The swap", lines: ["[[2:IF]] A [[1:>]] B", "  [[2:THEN]]", "    [[1:Temp]] ← [[2:A]]", "    [[3:A]] ← [[2:B]]", "    [[3:B]] ← [[1:Temp]]", "[[3:ENDIF]]"] });
recall($("#rc2"), { prompt: "The loops (10 items)", lines: ["[[1:FOR]] Pass ← 1 TO [[2:9]]", "    [[1:FOR]] Index ← 1 TO [[2:9]]", "        IF N[Index] [[1:>]] N[[[2:Index + 1]]]", "          THEN", "            Temp ← N[Index]", "            N[Index] ← N[[[3:Index + 1]]]", "            N[Index + 1] ← [[3:Temp]]", "        ENDIF", "    [[1:NEXT]] Index", "[[1:NEXT]] Pass"] });
const N4 = "    ";
Lib.order($("#o1"), { prompt: "Put one pass in order.", items: ["FOR Index ← 1 TO 9", N4 + "IF N[Index] > N[Index + 1]", N4 + N4 + "Temp ← N[Index]", N4 + N4 + "N[Index] ← N[Index + 1]", N4 + N4 + "N[Index + 1] ← Temp", N4 + "ENDIF", "NEXT Index"], done: "Compare, save, move, put back." });
(() => { const go = () => { const a = nums($("#li").value, 10); let rows = `<tr><td>start</td><td>${a.join("  ")}</td><td></td></tr>`; for (let p = 1; p < a.length; p++) { let s = 0; for (let i = 0; i < a.length - 1; i++) if (a[i] > a[i + 1]) { [a[i], a[i + 1]] = [a[i + 1], a[i]]; s++; } rows += `<tr><td>${p}</td><td>${a.join("  ")}</td><td>${s}</td></tr>`; if (!s) break; } $("#lt").innerHTML = `<div class="tw"><table class="t"><tr><th>Pass</th><th>List</th><th>Swaps</th></tr>${rows}</table></div>`; }; $("#li").oninput = go; go(); })();
gaps($("#g1"), { prompt: "a) Swap X and Y.", lines: ["Temp ← [[X]]", "X ← [[Y]]", "Y ← [[Temp]]"] });
gaps($("#g2"), { prompt: "b) One pass of a list of 8 items.", lines: ["FOR Index ← 1 TO [[7]]", "    IF L[Index] [[>]] L[Index [[+]] 1]", "      THEN", "        Temp ← L[ [[Index]] ]", "        L[Index] ← L[Index + 1]", "        L[Index + 1] ← [[Temp]]", "    ENDIF", "NEXT Index"] });
Lib.calc($("#c1"), { qs: [
  { q: "4, 1, 3, 2", t: ["1324"], ph: "numbers", sol: "1, 3, 2, 4." },
  { q: "9, 5, 7, 2", t: ["5729"], ph: "numbers", sol: "5, 7, 2, 9." },
  { q: "1, 2, 3, 4", t: ["1234"], ph: "numbers", sol: "No swaps: already sorted." },
  { q: "8, 6, 4, 2", t: ["6428"], ph: "numbers", sol: "8 moves all the way to the end." }] });
ttab($("#tt1"), { prompt: "One pass of [3, 1, 2]. Fill the list after each comparison.", code: ["FOR Index ← 1 TO 2", "    IF N[Index] > N[Index + 1]", "      THEN", "        Temp ← N[Index]", "        N[Index] ← N[Index + 1]", "        N[Index + 1] ← Temp", "    ENDIF", "NEXT Index"], cols: ["Index", "Temp", "N[1]", "N[2]", "N[3]"],
  rows: [["", "", "=3", "=1", "=2"], ["=1", "3", "1", "3", ""], ["=2", "3", "", "2", "3"]], done: "3 has bubbled to the end." });
Lib.quiz($("#qz1"), { qs: [
  { q: "A ← B then B ← A is used to swap. What happens?", opts: ["Both end up with B's old value", "They swap", "Both become 0", "An error always"], a: 0, why: "A's old value was overwritten." },
  { q: "A list has 6 items. Index should go from 1 to…", opts: ["5", "6", "7", "1"], a: 0, why: "Index + 1 must not pass 6." },
  { q: "A pass makes no swaps. This means…", opts: ["The list is sorted", "The sort has failed", "The list is empty", "Start again"], a: 0, why: "Every pair is already in order." }] });
Lib.cards($("#fc1"), { cards: [["Bubble sort", "Sorting by repeatedly comparing and swapping neighbouring items."], ["Pass", "One trip along the list."], ["Ascending", "Smallest to largest."], ["Descending", "Largest to smallest."], ["Temporary variable", "Holds a value so it is not lost during a swap."]] });

