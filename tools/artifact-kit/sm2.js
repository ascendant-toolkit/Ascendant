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
Lib.codePanel($("#ex1"), { pseudo: ["Passes ← 0", "FOR Student ← 1 TO 5", "    INPUT Mark", "    IF Mark >= 50", "      THEN", "        Passes ← Passes + 1", "    ENDIF", "NEXT Student", "OUTPUT Passes"], py: ["passes = 0", "for student in range(5):", "    mark = int(input())", "    if mark >= 50:", "        passes = passes + 1", "print(passes)"] });
Lib.codePanel($("#ex2"), { pseudo: ["HotDays ← 0", "FOR Day ← 1 TO 7", "    INPUT Temp", "    IF Temp > 30", "      THEN", "        HotDays ← HotDays + 1", "    ENDIF", "NEXT Day", "OUTPUT HotDays"], py: ["hot_days = 0", "for day in range(7):", "    temp = int(input())", "    if temp > 30:", "        hot_days = hot_days + 1", "print(hot_days)"] });
Lib.codePanel($("#ex3"), { pseudo: ["Yes ← 0", "FOR Person ← 1 TO 6", "    INPUT Answer", "    IF Answer = \"Y\"", "      THEN", "        Yes ← Yes + 1", "    ENDIF", "NEXT Person", "OUTPUT Yes"], py: ["yes = 0", "for person in range(6):", "    answer = input()", "    if answer == \"Y\":", "        yes = yes + 1", "print(yes)"] });
Lib.codePanel($("#ex4"), { pseudo: ["Evens ← 0", "FOR Count ← 1 TO 6", "    INPUT Number", "    IF MOD(Number, 2) = 0", "      THEN", "        Evens ← Evens + 1", "    ENDIF", "NEXT Count", "OUTPUT Evens"], py: ["evens = 0", "for count in range(6):", "    number = int(input())", "    if number % 2 == 0:", "        evens = evens + 1", "print(evens)"] });
Lib.codePanel($("#ex5"), { pseudo: ["Children ← 0", "Adults ← 0", "FOR Visitor ← 1 TO 5", "    INPUT Age", "    IF Age < 18", "      THEN", "        Children ← Children + 1", "      ELSE", "        Adults ← Adults + 1", "    ENDIF", "NEXT Visitor", "OUTPUT Children, Adults"], py: ["children = 0", "adults = 0", "for visitor in range(5):", "    age = int(input())", "    if age < 18:", "        children = children + 1", "    else:", "        adults = adults + 1", "print(children, adults)"] });
Lib.codePanel($("#ex6"), { pseudo: ["Count ← 0", "INPUT Name", "WHILE Name <> \"END\" DO", "    Count ← Count + 1", "    INPUT Name", "ENDWHILE", "OUTPUT Count"], py: ["count = 0", "name = input()", "while name != \"END\":", "    count = count + 1", "    name = input()", "print(count)"] });
Lib.codePanel($("#ex7"), { pseudo: ["Tries ← 0", "REPEAT", "    INPUT PIN", "    Tries ← Tries + 1", "UNTIL PIN = 4321", "OUTPUT Tries"], py: ["tries = 0", "while True:", "    pin = int(input())", "    tries = tries + 1", "    if pin == 4321:", "        break", "print(tries)"] });
Lib.codePanel($("#ex8"), { pseudo: ["DECLARE Stock : ARRAY[1:5] OF INTEGER", "Stock ← [14, 3, 22, 9, 30]", "Low ← 0", "FOR Index ← 1 TO 5", "    IF Stock[Index] < 10", "      THEN", "        Low ← Low + 1", "    ENDIF", "NEXT Index", "OUTPUT Low"], py: ["stock = [14, 3, 22, 9, 30]", "low = 0", "for index in range(5):", "    if stock[index] < 10:", "        low = low + 1", "print(low)"] });
tr($("#a1"), { label: "Counting animation", title: "Counting passes", pseudo: ["Passes ← 0", "FOR Student ← 1 TO 5", "    INPUT Mark", "    IF Mark >= 50", "      THEN", "        Passes ← Passes + 1", "    ENDIF", "NEXT Student", "OUTPUT Passes"], py: ["passes = 0", "for student in range(5):", "    mark = int(input())", "    if mark >= 50:", "        passes = passes + 1", "print(passes)"], frames: [{"cap": "<b>Passes starts at 0</b>.", "ps": [0], "py": [0], "vars": [["Passes", 0], ["Student", null], ["Mark", null]], "hl": ["Passes"], "out": [], "inp": [70, 45, 50, 33, 91]}, {"cap": "<b>INPUT Mark</b> reads 70.", "ps": [2], "py": [2], "vars": [["Passes", 0], ["Student", 1], ["Mark", 70]], "hl": ["Mark"], "out": [], "inp": [45, 50, 33, 91]}, {"cap": "Is 70 at least 50?", "ps": [3], "py": [3], "vars": [["Passes", 0], ["Student", 1], ["Mark", 70]], "hl": [], "out": [], "inp": [45, 50, 33, 91], "cond": ["70 >= 50", true]}, {"cap": "Yes, so <b>add 1</b>. Passes is now <b>1</b>.", "ps": [5], "py": [4], "vars": [["Passes", 1], ["Student", 1], ["Mark", 70]], "hl": ["Passes"], "out": [], "inp": [45, 50, 33, 91]}, {"cap": "<b>INPUT Mark</b> reads 45.", "ps": [2], "py": [2], "vars": [["Passes", 1], ["Student", 2], ["Mark", 45]], "hl": ["Mark"], "out": [], "inp": [50, 33, 91]}, {"cap": "Is 45 at least 50?", "ps": [3], "py": [3], "vars": [["Passes", 1], ["Student", 2], ["Mark", 45]], "hl": [], "out": [], "inp": [50, 33, 91], "cond": ["45 >= 50", false]}, {"cap": "<b>INPUT Mark</b> reads 50.", "ps": [2], "py": [2], "vars": [["Passes", 1], ["Student", 3], ["Mark", 50]], "hl": ["Mark"], "out": [], "inp": [33, 91]}, {"cap": "Is 50 at least 50?", "ps": [3], "py": [3], "vars": [["Passes", 1], ["Student", 3], ["Mark", 50]], "hl": [], "out": [], "inp": [33, 91], "cond": ["50 >= 50", true]}, {"cap": "Yes, so <b>add 1</b>. Passes is now <b>2</b>.", "ps": [5], "py": [4], "vars": [["Passes", 2], ["Student", 3], ["Mark", 50]], "hl": ["Passes"], "out": [], "inp": [33, 91]}, {"cap": "<b>INPUT Mark</b> reads 33.", "ps": [2], "py": [2], "vars": [["Passes", 2], ["Student", 4], ["Mark", 33]], "hl": ["Mark"], "out": [], "inp": [91]}, {"cap": "Is 33 at least 50?", "ps": [3], "py": [3], "vars": [["Passes", 2], ["Student", 4], ["Mark", 33]], "hl": [], "out": [], "inp": [91], "cond": ["33 >= 50", false]}, {"cap": "<b>INPUT Mark</b> reads 91.", "ps": [2], "py": [2], "vars": [["Passes", 2], ["Student", 5], ["Mark", 91]], "hl": ["Mark"], "out": [], "inp": []}, {"cap": "Is 91 at least 50?", "ps": [3], "py": [3], "vars": [["Passes", 2], ["Student", 5], ["Mark", 91]], "hl": [], "out": [], "inp": [], "cond": ["91 >= 50", true]}, {"cap": "Yes, so <b>add 1</b>. Passes is now <b>3</b>.", "ps": [5], "py": [4], "vars": [["Passes", 3], ["Student", 5], ["Mark", 91]], "hl": ["Passes"], "out": [], "inp": []}, {"cap": "<b>OUTPUT Passes</b> shows 3.", "ps": [8], "py": [5], "vars": [["Passes", 3], ["Student", 5], ["Mark", 91]], "hl": [], "out": ["3"], "inp": []}] });

recall($("#rc1"), { lines: ["[[2:Count]] ← [[1:0]]", "[[1:FOR]] Item ← 1 [[1:TO]] 10", "    INPUT Number", "    [[2:IF]] Number > 100", "      [[2:THEN]]", "        Count ← [[1:Count]] + [[1:1]]", "    [[3:ENDIF]]", "[[1:NEXT]] [[3:Item]]", "[[2:OUTPUT]] [[3:Count]]"] });
const N4 = "    ";
Lib.order($("#o1"), { prompt: "Put the lines in order.", items: ["Count ← 0", "FOR Item ← 1 TO 10", N4 + "INPUT Number", N4 + "IF Number > 100", N4 + N4 + "THEN Count ← Count + 1", N4 + "ENDIF", "NEXT Item", "OUTPUT Count"], done: "Zero, loop, input, test, add one, output." });
(() => { const T = { ">=": (a, b) => a >= b, ">": (a, b) => a > b, "<": (a, b) => a < b, "<=": (a, b) => a <= b, "=": (a, b) => a === b };
  const go = () => { const a = nums($("#li").value), v = +$("#lv").value, op = $("#lop").value; let c = 0; $("#lt").innerHTML = `<div class="tw"><table class="t"><tr><th>Number</th><th>Test</th><th>Count</th></tr>${a.map((n) => { const y = T[op](n, v); if (y) c++; return `<tr><td>${n}</td><td>${n} ${Lib.esc(op)} ${v} is ${y ? "<b>TRUE</b>" : "FALSE"}</td><td>${c}</td></tr>`; }).join("")}</table></div><p><b>OUTPUT ${c}</b></p>`; };
  ["li", "lv", "lop"].forEach((i) => ($("#" + i).oninput = go)); go(); })();
gaps($("#g1"), { prompt: "a) Count the numbers over 100.", lines: ["Count ← [[0]]", "FOR Item ← 1 TO 10", "    INPUT Number", "    IF Number [[>]] 100", "      THEN", "        Count ← [[Count + 1|Count+1]]", "    [[ENDIF]]", "NEXT Item", "OUTPUT [[Count]]"] });
gaps($("#g2"), { prompt: "b) Count how many of 8 names are \"Sam\".", lines: ["Sams ← [[0]]", "FOR Person ← 1 TO [[8]]", "    [[INPUT]] Name", '    IF Name [[=]] "Sam"', "      THEN", "        Sams ← Sams + [[1]]", "    ENDIF", "NEXT Person", "OUTPUT Sams"] });
Lib.calc($("#c1"), { qs: [
  { q: "Count if >= 50. Inputs: 50, 49, 51, 80", a: 3, sol: "50, 51 and 80." },
  { q: "Count if > 50. Inputs: 50, 49, 51, 80", a: 2, sol: "51 and 80. 50 is not over 50." },
  { q: "Count if even. Inputs: 1, 2, 3, 4, 5, 6", a: 3, sol: "2, 4, 6." },
  { q: "Count if < 0. Inputs: -3, 0, 4, -1", a: 2, sol: "-3 and -1. 0 is not below 0." },
  { q: "Names typed: Lan, Huy, Mai, Tom, END. How many counted?", a: 4, sol: "END stops the loop and is not counted." }] });
ttab($("#tt1"), { prompt: "Inputs: 8, 15, 12, 4. Only fill Count when it changes.", code: ["Count ← 0", "FOR Item ← 1 TO 4", "    INPUT Number", "    IF Number > 10", "      THEN", "        Count ← Count + 1", "    ENDIF", "NEXT Item", "OUTPUT Count"], cols: ["Item", "Number", "Count", "OUTPUT"],
  rows: [["", "", "=0", ""], ["=1", "8", "", ""], ["=2", "15", "1", ""], ["=3", "12", "2", ""], ["=4", "4", "", ""], ["", "", "", "2"]], done: "Count only changes when the condition is TRUE." });
Lib.quiz($("#qz1"), { qs: [
  { q: "Count ← 1 before the loop. What goes wrong?", opts: ["The answer is one too big", "The answer is one too small", "Nothing", "The loop runs once less"], a: 0, why: "It has counted something that never happened." },
  { q: "Which line counts?", opts: ["Count ← Count + 1", "Count ← Count + Mark", "Count ← 1", "Mark ← Mark + 1"], a: 0, why: "Adding 1 each time." },
  { q: "Count ← 0 is inside the loop. The final count can only be…", opts: ["0 or 1", "Correct", "Always 0", "Too big"], a: 0, why: "It is reset on every pass." }] });
Lib.cards($("#fc1"), { cards: [["Counting", "Adding 1 to a count each time something happens."], ["Counter", "The variable that stores how many so far."], ["Condition", "A test that is TRUE or FALSE, such as Mark >= 50."], ["MOD", "The remainder after division. MOD(n, 2) = 0 means n is even."]] });

