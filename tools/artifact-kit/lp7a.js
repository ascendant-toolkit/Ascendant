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

const PS1 = ["FOR Count ← 1 TO 4", "    OUTPUT Count * 2", "NEXT Count", "OUTPUT \"Done\""], PY1 = ["for count in range(1, 5):", "    print(count * 2)", "print(\"Done\")"], PS2 = ["Total ← 0", "FOR Count ← 1 TO 5", "    INPUT Number", "    Total ← Total + Number", "NEXT Count", "OUTPUT Total / 5"], PY2 = ["total = 0", "for count in range(1, 6):", "    number = int(input())", "    total = total + number", "print(total / 5)"], PS3 = ["FOR Count ← 10 TO 1 STEP -3", "    OUTPUT Count", "NEXT Count", "OUTPUT \"Lift off\""], PY3 = ["for count in range(10, 0, -3):", "    print(count)", "print(\"Lift off\")"];
flow($("#aF1"), { label: "FOR loop flowchart", pseudo: PS1, py: PY1, chart: {"nodes": [{"id": "a", "k": "proc", "x": 190, "y": 30, "w": 180, "h": 40, "t": "Count ← 1"}, {"id": "d", "k": "dec", "x": 190, "y": 125, "w": 190, "h": 74, "t": "Count <= 4 ?"}, {"id": "b", "k": "io", "x": 190, "y": 222, "w": 190, "h": 40, "t": "OUTPUT Count * 2"}, {"id": "u", "k": "proc", "x": 190, "y": 292, "w": 190, "h": 40, "t": "Count ← Count + 1"}, {"id": "e", "k": "io", "x": 335, "y": 368, "w": 150, "h": 38, "t": "OUTPUT \"Done\""}], "lines": [[190, 50, 190, 88, "d"], [190, 162, 190, 202, "d"], [190, 242, 190, 272, "d"], [95, 292, 40, 292], [40, 292, 40, 125], [40, 125, 95, 125, "r"], [285, 125, 335, 125], [335, 125, 335, 349, "d"]], "labels": [[214, 186, "Yes"], [310, 115, "No"], [66, 282, "NEXT"]]}, frames: [{"n": "a", "cap": "<b>FOR Count ← 1 TO 4</b> starts by setting the counter to the <b>start value</b>, 1. You never write this line yourself: FOR does it.", "ps": [0], "py": [0], "vars": [["Count", 1]], "hl": ["Count"], "out": []}, {"n": "d", "cap": "Pass 1. FOR checks for you: is Count still inside 1 TO 4? <b>1 &lt;= 4</b>, so the body runs.", "ps": [0], "py": [0], "vars": [["Count", 1]], "hl": [], "out": [], "pass": 1, "cond": ["1 <= 4", true]}, {"n": "b", "cap": "The body: <b>OUTPUT Count * 2</b> shows 1 × 2 = <b>2</b>.", "ps": [1], "py": [1], "vars": [["Count", 1]], "hl": [], "out": ["2"], "pass": 1}, {"n": "u", "cap": "<b>NEXT Count</b> adds 1 to the counter for you. Count is now <b>2</b>. Back up to the test.", "ps": [2], "py": [0], "vars": [["Count", 2]], "hl": ["Count"], "out": ["2"], "pass": 1}, {"n": "d", "cap": "Pass 2. FOR checks for you: is Count still inside 1 TO 4? <b>2 &lt;= 4</b>, so the body runs.", "ps": [0], "py": [0], "vars": [["Count", 2]], "hl": [], "out": ["2"], "pass": 2, "cond": ["2 <= 4", true]}, {"n": "b", "cap": "The body: <b>OUTPUT Count * 2</b> shows 2 × 2 = <b>4</b>.", "ps": [1], "py": [1], "vars": [["Count", 2]], "hl": [], "out": ["2", "4"], "pass": 2}, {"n": "u", "cap": "<b>NEXT Count</b> adds 1 to the counter for you. Count is now <b>3</b>. Back up to the test.", "ps": [2], "py": [0], "vars": [["Count", 3]], "hl": ["Count"], "out": ["2", "4"], "pass": 2}, {"n": "d", "cap": "Pass 3. FOR checks for you: is Count still inside 1 TO 4? <b>3 &lt;= 4</b>, so the body runs.", "ps": [0], "py": [0], "vars": [["Count", 3]], "hl": [], "out": ["2", "4"], "pass": 3, "cond": ["3 <= 4", true]}, {"n": "b", "cap": "The body: <b>OUTPUT Count * 2</b> shows 3 × 2 = <b>6</b>.", "ps": [1], "py": [1], "vars": [["Count", 3]], "hl": [], "out": ["2", "4", "6"], "pass": 3}, {"n": "u", "cap": "<b>NEXT Count</b> adds 1 to the counter for you. Count is now <b>4</b>. Back up to the test.", "ps": [2], "py": [0], "vars": [["Count", 4]], "hl": ["Count"], "out": ["2", "4", "6"], "pass": 3}, {"n": "d", "cap": "Pass 4. FOR checks for you: is Count still inside 1 TO 4? <b>4 &lt;= 4</b>, so the body runs.", "ps": [0], "py": [0], "vars": [["Count", 4]], "hl": [], "out": ["2", "4", "6"], "pass": 4, "cond": ["4 <= 4", true]}, {"n": "b", "cap": "The body: <b>OUTPUT Count * 2</b> shows 4 × 2 = <b>8</b>.", "ps": [1], "py": [1], "vars": [["Count", 4]], "hl": [], "out": ["2", "4", "6", "8"], "pass": 4}, {"n": "u", "cap": "<b>NEXT Count</b> adds 1 to the counter for you. Count is now <b>5</b>. Back up to the test.", "ps": [2], "py": [0], "vars": [["Count", 5]], "hl": ["Count"], "out": ["2", "4", "6", "8"], "pass": 4}, {"n": "d", "cap": "Count is 5. <b>5 &lt;= 4</b> is FALSE: the counter has gone past the end value, so the loop stops after exactly <b>4 passes</b>.", "ps": [0], "py": [0], "vars": [["Count", 5]], "hl": [], "out": ["2", "4", "6", "8"], "cond": ["5 <= 4", false]}, {"n": "e", "cap": "The program carries on with the line after NEXT. The body ran 4 times because <b>4 − 1 + 1 = 4</b>.", "ps": [3], "py": [2], "vars": [["Count", 5]], "hl": [], "out": ["2", "4", "6", "8", "Done"], "note": "4 passes", "nc": "t3"}] });
tr($("#aF2"), { label: "FOR loop with input", title: "Average of 5 numbers", pseudo: PS2, py: PY2, frames: [{"cap": "<b>Total ← 0</b>. A running total must start at 0, <b>before</b> the loop.", "ps": [0], "py": [0], "vars": [["Count", null], ["Number", null], ["Total", 0]], "hl": ["Total"], "out": [], "inp": [4, 7, 3, 9, 2]}, {"cap": "Pass 1: Count is <b>1</b>.", "ps": [1], "py": [1], "vars": [["Count", 1], ["Number", null], ["Total", 0]], "hl": ["Count"], "out": [], "inp": [4, 7, 3, 9, 2]}, {"cap": "<b>INPUT Number</b>: 4 is typed in.", "ps": [2], "py": [2], "vars": [["Count", 1], ["Number", 4], ["Total", 0]], "hl": ["Number"], "out": [], "inp": [7, 3, 9, 2]}, {"cap": "<b>Total ← Total + Number</b>: 0 + 4 = <b>4</b>.", "ps": [3], "py": [3], "vars": [["Count", 1], ["Number", 4], ["Total", 4]], "hl": ["Total"], "out": [], "inp": [7, 3, 9, 2]}, {"cap": "Pass 2: Count is <b>2</b>.", "ps": [1], "py": [1], "vars": [["Count", 2], ["Number", 4], ["Total", 4]], "hl": ["Count"], "out": [], "inp": [7, 3, 9, 2]}, {"cap": "<b>INPUT Number</b>: 7 is typed in.", "ps": [2], "py": [2], "vars": [["Count", 2], ["Number", 7], ["Total", 4]], "hl": ["Number"], "out": [], "inp": [3, 9, 2]}, {"cap": "<b>Total ← Total + Number</b>: 4 + 7 = <b>11</b>.", "ps": [3], "py": [3], "vars": [["Count", 2], ["Number", 7], ["Total", 11]], "hl": ["Total"], "out": [], "inp": [3, 9, 2]}, {"cap": "Pass 3: Count is <b>3</b>.", "ps": [1], "py": [1], "vars": [["Count", 3], ["Number", 7], ["Total", 11]], "hl": ["Count"], "out": [], "inp": [3, 9, 2]}, {"cap": "<b>INPUT Number</b>: 3 is typed in.", "ps": [2], "py": [2], "vars": [["Count", 3], ["Number", 3], ["Total", 11]], "hl": ["Number"], "out": [], "inp": [9, 2]}, {"cap": "<b>Total ← Total + Number</b>: 11 + 3 = <b>14</b>.", "ps": [3], "py": [3], "vars": [["Count", 3], ["Number", 3], ["Total", 14]], "hl": ["Total"], "out": [], "inp": [9, 2]}, {"cap": "Pass 4: Count is <b>4</b>.", "ps": [1], "py": [1], "vars": [["Count", 4], ["Number", 3], ["Total", 14]], "hl": ["Count"], "out": [], "inp": [9, 2]}, {"cap": "<b>INPUT Number</b>: 9 is typed in.", "ps": [2], "py": [2], "vars": [["Count", 4], ["Number", 9], ["Total", 14]], "hl": ["Number"], "out": [], "inp": [2]}, {"cap": "<b>Total ← Total + Number</b>: 14 + 9 = <b>23</b>.", "ps": [3], "py": [3], "vars": [["Count", 4], ["Number", 9], ["Total", 23]], "hl": ["Total"], "out": [], "inp": [2]}, {"cap": "Pass 5: Count is <b>5</b>.", "ps": [1], "py": [1], "vars": [["Count", 5], ["Number", 9], ["Total", 23]], "hl": ["Count"], "out": [], "inp": [2]}, {"cap": "<b>INPUT Number</b>: 2 is typed in.", "ps": [2], "py": [2], "vars": [["Count", 5], ["Number", 2], ["Total", 23]], "hl": ["Number"], "out": [], "inp": []}, {"cap": "<b>Total ← Total + Number</b>: 23 + 2 = <b>25</b>.", "ps": [3], "py": [3], "vars": [["Count", 5], ["Number", 2], ["Total", 25]], "hl": ["Total"], "out": [], "inp": []}, {"cap": "Count reached 5, the end value, so the loop is over. <b>OUTPUT Total / 5</b> = 25 / 5 = <b>5.0</b>, the average.", "ps": [5], "py": [4], "vars": [["Count", 5], ["Number", 2], ["Total", 25]], "hl": [], "out": ["5.0"], "note": "5 inputs read, one per pass", "nc": "t3", "inp": []}] });
tr($("#aF3"), { label: "FOR loop with STEP -3", title: "STEP -3", pseudo: PS3, py: PY3, frames: [{"cap": "<b>STEP -3</b> makes the counter go <b>down</b> by 3 each time. The start (10) is bigger than the end (1).", "ps": [0], "py": [0], "vars": [["Count", null]], "hl": [], "out": []}, {"cap": "Count is <b>10</b>. OUTPUT 10.", "ps": [1], "py": [1], "vars": [["Count", 10]], "hl": ["Count"], "out": ["10"]}, {"cap": "NEXT Count: 10 − 3 = <b>7</b>. Still not past 1, so go round again.", "ps": [2], "py": [0], "vars": [["Count", 10]], "hl": ["Count"], "out": ["10"], "note": "next value 7", "nc": "t1"}, {"cap": "Count is <b>7</b>. OUTPUT 7.", "ps": [1], "py": [1], "vars": [["Count", 7]], "hl": ["Count"], "out": ["10", "7"]}, {"cap": "NEXT Count: 7 − 3 = <b>4</b>. Still not past 1, so go round again.", "ps": [2], "py": [0], "vars": [["Count", 7]], "hl": ["Count"], "out": ["10", "7"], "note": "next value 4", "nc": "t1"}, {"cap": "Count is <b>4</b>. OUTPUT 4.", "ps": [1], "py": [1], "vars": [["Count", 4]], "hl": ["Count"], "out": ["10", "7", "4"]}, {"cap": "NEXT Count: 4 − 3 = <b>1</b>. Still not past 1, so go round again.", "ps": [2], "py": [0], "vars": [["Count", 4]], "hl": ["Count"], "out": ["10", "7", "4"], "note": "next value 1", "nc": "t1"}, {"cap": "Count is <b>1</b>. OUTPUT 1.", "ps": [1], "py": [1], "vars": [["Count", 1]], "hl": ["Count"], "out": ["10", "7", "4", "1"]}, {"cap": "NEXT Count: 1 − 3 = <b>-2</b>. -2 is past the end value 1, so the loop stops.", "ps": [2], "py": [0], "vars": [["Count", 1]], "hl": ["Count"], "out": ["10", "7", "4", "1"], "note": "next value -2", "nc": "t2"}, {"cap": "The body ran 4 times: 10, 7, 4, 1. With a step, count the values rather than using End − Start + 1.", "ps": [3], "py": [2], "vars": [["Count", 1]], "hl": [], "out": ["10", "7", "4", "1", "Lift off"], "note": "4 passes", "nc": "t3"}] });
Lib.codePanel($("#cdA"), { pseudo: ["FOR Count ← 1 TO 10", "    OUTPUT Count", "NEXT Count"], py: ["for count in range(1, 11):", "    print(count)"] });
Lib.codePanel($("#cdB"), { pseudo: ["FOR Count ← 0 TO 20 STEP 5", "    OUTPUT Count", "NEXT Count", "// 0 5 10 15 20"], py: ["for count in range(0, 21, 5):", "    print(count)", "# 0 5 10 15 20"] });
Lib.codePanel($("#cdC"), { pseudo: ["FOR Count ← 5 TO 1 STEP -1", "    OUTPUT Count", "NEXT Count", "// 5 4 3 2 1"], py: ["for count in range(5, 0, -1):", "    print(count)", "# 5 4 3 2 1"] });
Lib.codePanel($("#cdD"), { pseudo: ["FOR Row ← 1 TO 12", '    OUTPUT Row, " x 7 = ", Row * 7', "NEXT Row"], py: ["for row in range(1, 13):", '    print(row, "x 7 =", row * 7)'] });
Lib.codePanel($("#cdE"), { pseudo: PS2, py: PY2 });


/* ---------- Memorise ---------- */
recall($("#rc1"), { lines: ["[[1:FOR]] Count [[2:←]] [[3:1]] [[1:TO]] [[3:10]]", "    [[3:OUTPUT]] [[3:Count]]", "[[1:NEXT]] [[2:Count]]"] });
recall($("#rc2"), { lines: ["[[1:FOR]] Count [[2:←]] [[3:10]] [[1:TO]] [[3:0]] [[1:STEP]] [[2:-2]]", "    [[3:OUTPUT]] Count", "[[1:NEXT]] [[2:Count]]"] });
recall($("#rc3"), { lines: ["[[2:Total]] ← [[1:0]]", "[[3:FOR]] Count ← 1 [[3:TO]] [[1:8]]", "    [[2:INPUT]] Number", "    Total ← [[1:Total]] + [[2:Number]]", "[[3:NEXT]] [[3:Count]]", "[[2:OUTPUT]] [[1:Total]]"] });
const N4 = "\u00a0\u00a0\u00a0\u00a0";
Lib.order($("#o1"), { prompt: "Put the lines in order to output the average of 10 numbers.", items: ["Total ← 0", "FOR Count ← 1 TO 10", N4 + "INPUT Number", N4 + "Total ← Total + Number", "NEXT Count", "OUTPUT Total / 10"], done: "Set up, loop, body, NEXT, then output." });
Lib.order($("#o2"), { prompt: "Put the lines in order for a countdown from 5.", items: ['OUTPUT "Get ready"', "FOR Count ← 5 TO 1 STEP -1", N4 + "OUTPUT Count", "NEXT Count", 'OUTPUT "Go!"'], done: "A negative STEP counts down." });


/* ---------- Explore ---------- */
const STEPS = [-3, -2, -1, 1, 2, 3];
const vals = (s, e, st) => { const v = []; if (st > 0) for (let i = s; i <= e && v.length < 60; i += st) v.push(i); else for (let i = s; i >= e && v.length < 60; i += st) v.push(i); return v; };
const hdr = (s, e, st) => `FOR Count ← ${s} TO ${e}${st !== 1 ? " STEP " + st : ""}`;
const pyr = (s, e, st) => `for count in range(${s}, ${e + (st > 0 ? 1 : -1)}${st !== 1 ? ", " + st : ""}):`;
(() => {
  let a, b, c;
  const upd = () => {
    if (!a || !b || !c) return; const s = a.get(), e = b.get(), st = STEPS[c.get()], v = vals(s, e, st);
    Lib.codePanel($("#fcode"), { pseudo: [hdr(s, e, st), "    OUTPUT Count", "NEXT Count"], py: [pyr(s, e, st), "    print(count)"] });
    $("#fchips").innerHTML = v.map((x) => `<span>${x}</span>`).join("") || "<em>no values: the body never runs</em>";
    $("#fn").textContent = v.length; $("#fl").textContent = v.length ? v[v.length - 1] : "–";
    $("#fvd").innerHTML = !v.length ? (st > 0 && s > e ? `Counting up from ${s} can never reach ${e}, so the body runs <b>0 times</b>. Try a negative step.` : `Counting down from ${s} can never reach ${e}, so the body runs <b>0 times</b>.`)
      : Math.abs(st) === 1 ? `Passes = |${e} − ${s}| + 1 = <b>${v.length}</b>.` : `With STEP ${st}, list the values: <b>${v.length}</b> passes.${v[v.length - 1] !== e ? ` The counter never equals ${e}; it stops at ${v[v.length - 1]} because the next value would go past.` : ""}`;
  };
  a = Lib.slider($("#s1"), { id: "fs", label: "Start ", min: -5, max: 20, value: 1, onInput: upd });
  b = Lib.slider($("#s2"), { id: "fe", label: "End ", min: -5, max: 20, value: 10, onInput: upd });
  c = Lib.slider($("#s3"), { id: "ft", label: "Step ", min: 0, max: 5, value: 3, fmt: (i) => STEPS[i], onInput: upd });
  upd();
})();
(() => {
  const T = ["1 2 3 4 5 6", "2 4 6 8 10", "10 9 8 7 6", "3 6 9 12 15", "0 5 10 15 20", "9 7 5 3 1", "20 17 14 11"];
  $("#tsel").innerHTML = T.map((t, i) => `<option value="${i}">${t}</option>`).join("");
  let a, b, c;
  const upd = () => {
    if (!a || !b || !c) return; const s = a.get(), e = b.get(), st = STEPS[c.get()], y = vals(s, e, st).join(" "), t = T[+$("#tsel").value];
    Lib.codePanel($("#tcode"), { pseudo: [hdr(s, e, st), "    OUTPUT Count", "NEXT Count"], py: [pyr(s, e, st), "    print(count)"] });
    $("#tt").textContent = t; $("#ty").textContent = y || "(nothing)";
    const ok = y === t; $("#tvd").innerHTML = ok ? "✓ Target hit. Pick another target." : "Not yet. Check the first value, the last value and the gap between values.";
    $("#tvd").style.borderColor = ok ? "var(--good)" : "";
  };
  a = Lib.slider($("#t1"), { id: "ts", label: "Start ", min: 0, max: 20, value: 1, onInput: upd });
  b = Lib.slider($("#t2"), { id: "te", label: "End ", min: 0, max: 20, value: 5, onInput: upd });
  c = Lib.slider($("#t3"), { id: "tst", label: "Step ", min: 0, max: 5, value: 3, fmt: (i) => STEPS[i], onInput: upd });
  $("#tsel").onchange = upd; upd();
})();
(() => {
  const E = [["Count", (c) => c, "count"], ["Count * 2", (c) => c * 2, "count * 2"], ["Count * Count", (c) => c * c, "count * count"], ["Count * 2 - 1", (c) => c * 2 - 1, "count * 2 - 1"], ["10 - Count", (c) => 10 - c, "10 - count"], ["Count MOD 3", (c) => c % 3, "count % 3"]];
  $("#bsel").innerHTML = E.map((e, i) => `<option value="${i}">${e[0]}</option>`).join("");
  let a;
  const upd = () => { if (!a) return; const n = a.get(), e = E[+$("#bsel").value];
    Lib.codePanel($("#bcode"), { pseudo: [`FOR Count ← 1 TO ${n}`, `    OUTPUT ${e[0]}`, "NEXT Count"], py: [`for count in range(1, ${n + 1}):`, `    print(${e[2]})`] });
    $("#btab").innerHTML = `<div class="tw"><table class="t"><tr><th>Count</th>${Array.from({ length: n }, (_, i) => `<td>${i + 1}</td>`).join("")}</tr><tr><th>Output</th>${Array.from({ length: n }, (_, i) => `<td><b>${e[1](i + 1)}</b></td>`).join("")}</tr></table></div>`; };
  a = Lib.slider($("#b1"), { id: "be", label: "End value ", min: 1, max: 12, value: 6, onInput: upd });
  $("#bsel").onchange = upd; upd();
})();


/* ---------- Practise ---------- */
gaps($("#g1"), { prompt: "a) Output the numbers 1 to 10.", lines: ["FOR [[Count]] ← 1 [[TO]] 10", "    OUTPUT Count", "[[NEXT]] Count"] });
gaps($("#g2"), { prompt: "b) Output 10, 8, 6, 4, 2, 0.", lines: ["FOR Count ← [[10]] TO [[0]] [[STEP]] [[-2]]", "    OUTPUT Count", "NEXT [[Count]]"] });
gaps($("#g3"), { prompt: "c) Input 8 numbers and output the total.", lines: ["Total ← [[0]]", "FOR Count ← 1 TO [[8]]", "    [[INPUT]] Number", "    Total ← [[Total]] + Number", "[[NEXT]] Count", "OUTPUT [[Total]]"] });
gaps($("#g4"), { prompt: "d) Output the 7 times table up to 7 × 12.", lines: ["FOR Row ← 1 TO [[12]]", '    OUTPUT "7 x ", [[Row]], " = ", [[7 * Row|Row * 7|7*Row|Row*7]]', "NEXT [[Row]]"] });
gaps($("#g5"), { prompt: "e) Output the square numbers 1, 4, 9, 16, 25.", lines: ["FOR N ← [[1]] TO [[5]]", "    OUTPUT [[N * N|N*N|N ^ 2|N^2]]", "NEXT N"] });
gaps($("#g6"), { prompt: "f) Input 30 marks and count how many are 50 or more.", lines: ["Passes ← 0", "FOR Student ← 1 TO [[30]]", "    INPUT Mark", "    IF Mark [[>=]] 50", "      THEN", "        Passes ← [[Passes + 1|Passes+1]]", "    [[ENDIF]]", "NEXT [[Student]]", "OUTPUT Passes"] });
const cq = (l) => `<span class="cq">${l.map(Lib.esc).join("\n")}</span>`;
Lib.calc($("#c1"), { qs: [
  { q: "FOR I ← 1 TO 10", a: 10, hint: "End − Start + 1.", sol: "10 − 1 + 1 = 10." },
  { q: "FOR I ← 0 TO 10", a: 11, hint: "0 counts as a value.", sol: "10 − 0 + 1 = 11." },
  { q: "FOR I ← 5 TO 12", a: 8, hint: "End − Start + 1.", sol: "12 − 5 + 1 = 8." },
  { q: "FOR I ← 1 TO 20 STEP 5", a: 4, hint: "List the values.", sol: "1, 6, 11, 16. The next would be 21, past 20. So 4." },
  { q: "FOR I ← 10 TO 1 STEP -1", a: 10, hint: "Counting down, same idea.", sol: "10, 9, ... 1 is 10 values." },
  { q: "FOR I ← 2 TO 2", a: 1, hint: "Start and end are the same.", sol: "Just 2, so 1 pass." },
  { q: "FOR I ← 7 TO 3", a: 0, hint: "No STEP means counting up.", sol: "7 is already past 3, so 0 passes." },
  { q: "FOR I ← 0 TO 100 STEP 10", a: 11, hint: "0, 10, 20 ...", sol: "0, 10, ... 100 is 11 values." },
  { q: "FOR I ← 3 TO 30 STEP 3", a: 10, hint: "3, 6, 9 ...", sol: "3 to 30 in threes is 10 values." }] });
Lib.calc($("#c2"), { qs: [
  { q: cq(["FOR X ← 1 TO 3", "    OUTPUT X * 10", "NEXT X"]), t: ["102030", "10,20,30"], ph: "output", hint: "X is 1, then 2, then 3.", sol: "10 20 30" },
  { q: cq(["FOR X ← 5 TO 1 STEP -2", "    OUTPUT X", "NEXT X"]), t: ["531", "5,3,1"], ph: "output", hint: "Start at 5 and take 2 off each time.", sol: "5 3 1" },
  { q: cq(["FOR X ← 1 TO 4", "    OUTPUT X MOD 2", "NEXT X"]), t: ["1010", "1,0,1,0"], ph: "output", hint: "MOD 2 gives the remainder after dividing by 2.", sol: "1 0 1 0" },
  { q: cq(["Total ← 0", "FOR X ← 1 TO 4", "    Total ← Total + X", "NEXT X", "OUTPUT Total"]), a: 10, hint: "1 + 2 + 3 + 4.", sol: "10. The OUTPUT is after NEXT, so only the final total is shown." },
  { q: cq(["FOR X ← 1 TO 3", '    OUTPUT "Hi"', "NEXT X"]), t: ["HIHIHI", "HI,HI,HI"], ph: "output", hint: "The body does not use X.", sol: "Hi Hi Hi" },
  { q: cq(["Answer ← 1", "FOR X ← 1 TO 4", "    Answer ← Answer * 2", "NEXT X", "OUTPUT Answer"]), a: 16, hint: "Double 1 four times.", sol: "1 → 2 → 4 → 8 → 16." },
  { q: cq(["FOR X ← 2 TO 10 STEP 4", "    OUTPUT X", "NEXT X"]), t: ["2610", "2,6,10"], ph: "output", hint: "2, then add 4.", sol: "2 6 10" },
  { q: cq(["FOR X ← 1 TO 6", "    IF X MOD 2 = 0", "      THEN", "        OUTPUT X", "    ENDIF", "NEXT X"]), t: ["246", "2,4,6"], ph: "output", hint: "Only even values are output.", sol: "2 4 6" },
  { q: cq(["Count ← 0", "FOR X ← 1 TO 20", "    IF X > 15", "      THEN", "        Count ← Count + 1", "    ENDIF", "NEXT X", "OUTPUT Count"]), a: 5, hint: "How many of 1 to 20 are above 15?", sol: "16, 17, 18, 19, 20: 5." }] });
ttab($("#tt1"), { prompt: "a) Fill in each row. Total starts at 0.", code: ["Total ← 0", "FOR Count ← 1 TO 4", "    Total ← Total + Count * 2", "NEXT Count", "OUTPUT Total"], cols: ["Count", "Total", "OUTPUT"],
  rows: [["", "=0", ""], ["1", "2", ""], ["2", "6", ""], ["3", "12", ""], ["4", "20", ""], ["", "", "20"]], done: "OUTPUT is after NEXT, so it happens once, at the end." });
ttab($("#tt2"), { prompt: "b) The inputs are 4, 9, 2, 11, 7. Only fill Big when it changes.", code: ["Big ← 0", "FOR Count ← 1 TO 5", "    INPUT Num", "    IF Num > Big", "      THEN", "        Big ← Num", "    ENDIF", "NEXT Count", "OUTPUT Big"], cols: ["Count", "Num", "Big", "OUTPUT"],
  rows: [["", "", "=0", ""], ["=1", "4", "4", ""], ["2", "9", "9", ""], ["3", "2", "", ""], ["4", "11", "11", ""], ["5", "7", "", ""], ["", "", "", "11"]], done: "This is the largest-value pattern from 7.3." });
Lib.quiz($("#qz1"), { qs: [
  { q: "What is wrong?" + cq(["FOR Count ← 1 TO 10", "    OUTPUT Count", "NEXT Number"]), opts: ["NEXT must name the counter: NEXT Count", "TO should be UNTIL", "OUTPUT needs brackets", "Nothing"], a: 0, why: "The variable after NEXT must match the one after FOR." },
  { q: "What is wrong?" + cq(["FOR Count = 1 TO 5", "    OUTPUT Count", "NEXT Count"]), opts: ["= should be the assignment arrow ←", "5 should be 6", "Count should be lower case", "Nothing"], a: 0, why: "Pseudocode uses ← to give the counter its start value." },
  { q: "This should output 1 to 10. What is wrong?" + cq(["FOR Count ← 1 TO 9", "    OUTPUT Count", "NEXT Count"]), opts: ["The end value should be 10", "The start should be 0", "It needs STEP 1", "Nothing"], a: 0, why: "TO includes the end value, so 1 TO 10 outputs 1 to 10." },
  { q: "This should count down 10 to 1. What is wrong?" + cq(["FOR Count ← 10 TO 1", "    OUTPUT Count", "NEXT Count"]), opts: ["It needs STEP -1, otherwise it runs 0 times", "10 and 1 are the wrong way round", "NEXT should be ENDFOR", "Nothing"], a: 0, why: "Without a step the counter goes up, and 10 is already past 1." },
  { q: "This should total 5 inputs. What is wrong?" + cq(["FOR Count ← 1 TO 5", "    Total ← 0", "    INPUT Num", "    Total ← Total + Num", "NEXT Count"]), opts: ["Total ← 0 must go before the loop", "INPUT must go before the loop", "The loop should be 0 TO 5", "Nothing"], a: 0, why: "Inside the loop Total is reset to 0 on every pass." },
  { q: "Why does this only output 1, 3, 5?" + cq(["FOR Count ← 1 TO 6", "    OUTPUT Count", "    Count ← Count + 1", "NEXT Count"]), opts: ["The counter is changed inside the loop as well as by NEXT", "TO 6 should be TO 3", "OUTPUT is in the wrong place", "FOR always skips values"], a: 0, why: "Never change the counter yourself; NEXT already adds 1." }] });
Lib.classify($("#cl1"), { prompt: "Drag each task: is a FOR loop the right choice?", buckets: [{ label: "FOR fits (count known)" }, { label: "Not FOR (count unknown)" }], items: [
  { text: "Output the 9 times table up to 9 × 12", b: 0 }, { text: "Input the marks of 32 students", b: 0 }, { text: "Print 100 raffle tickets", b: 0 },
  { text: "Add up the numbers 1 to 1000", b: 0 }, { text: "Draw a row of 20 stars", b: 0 }, { text: "Check each of the 7 days of rainfall", b: 0 },
  { text: "Ask for a password until it is correct", b: 1 }, { text: "Add numbers until the user types −1", b: 1 }, { text: "Keep a game running while the player has lives", b: 1 }, { text: "Roll a dice until it lands on 6", b: 1 }],
  done: "If you can say the number of repeats before the loop starts, use FOR." });
Lib.match($("#m1"), { prompt: "Match each pseudocode loop to its Python range.", pairs: [["FOR I ← 1 TO 10", "range(1, 11)"], ["FOR I ← 0 TO 9", "range(0, 10)"], ["FOR I ← 2 TO 20 STEP 2", "range(2, 21, 2)"], ["FOR I ← 10 TO 1 STEP -1", "range(10, 0, -1)"], ["FOR I ← 5 TO 15 STEP 5", "range(5, 16, 5)"]], done: "Python's range stops before its end value." });
Lib.cards($("#fc1"), { cards: [
  ["Count-controlled loop", "A loop that repeats a set number of times, known before it starts. FOR is the count-controlled loop."],
  ["Counter (loop variable)", "The variable after FOR. The loop sets it to the start value and NEXT changes it on each pass."],
  ["Start value", "The first value the counter takes."],
  ["End value", "The last value the counter can take. It is included."],
  ["STEP", "How much the counter changes on each pass. A negative step counts down."],
  ["NEXT", "Ends the body, changes the counter and sends the program back to the top of the loop."],
  ["Body", "The indented lines inside the loop that are repeated."],
  ["Pass (iteration)", "One run through the body."]] });

