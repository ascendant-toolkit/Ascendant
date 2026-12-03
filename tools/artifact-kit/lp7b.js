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

const PS1 = ["Number ← 3", "WHILE Number > 0 DO", "    OUTPUT Number", "    Number ← Number - 1", "ENDWHILE", "OUTPUT \"Go!\""], PY1 = ["number = 3", "while number > 0:", "    print(number)", "    number = number - 1", "print(\"Go!\")"], PS2 = ["INPUT Age", "WHILE Age < 0 OR Age > 120 DO", "    OUTPUT \"Invalid\"", "    INPUT Age", "ENDWHILE", "OUTPUT \"Accepted\""], PY2 = ["age = int(input())", "while age < 0 or age > 120:", "    print(\"Invalid\")", "    age = int(input())", "print(\"Accepted\")"], PS4 = ["Total ← 0", "INPUT Number", "WHILE Number <> -1 DO", "    Total ← Total + Number", "    INPUT Number", "ENDWHILE", "OUTPUT Total"], PY4 = ["total = 0", "number = int(input())", "while number != -1:", "    total = total + number", "    number = int(input())", "print(total)"];
flow($("#aW1"), { label: "WHILE loop flowchart", pseudo: PS1, py: PY1, chart: {"nodes": [{"id": "a", "k": "proc", "x": 190, "y": 30, "w": 180, "h": 40, "t": "Number ← 3"}, {"id": "d", "k": "dec", "x": 190, "y": 125, "w": 190, "h": 74, "t": "Number > 0 ?"}, {"id": "b", "k": "io", "x": 190, "y": 222, "w": 190, "h": 40, "t": "OUTPUT Number"}, {"id": "u", "k": "proc", "x": 190, "y": 292, "w": 190, "h": 40, "t": "Number ← Number - 1"}, {"id": "e", "k": "io", "x": 325.0, "y": 368, "w": 160, "h": 38, "t": "OUTPUT \"Go!\""}], "lines": [[190, 50, 190, 88, "d"], [190, 162, 190, 202, "d"], [190, 242, 190, 272, "d"], [95, 292, 40, 292], [40, 292, 40, 125], [40, 125, 95.0, 125, "r"], [285.0, 125, 325.0, 125], [325.0, 125, 325.0, 349, "d"]], "labels": [[214, 186, "Yes"], [307.0, 115, "No"], [64, 330, "ENDWHILE"]]}, frames: [{"n": "a", "cap": "<b>Number ← 3</b>. The variable in the condition must have a value <b>before</b> the loop.", "ps": [0], "py": [0], "vars": [["Number", 3]], "hl": ["Number"], "out": []}, {"n": "d", "cap": "The test comes <b>first</b>. Is 3 &gt; 0? TRUE, so go into the body.", "ps": [1], "py": [1], "vars": [["Number", 3]], "hl": [], "out": [], "pass": 1, "cond": ["3 > 0", true]}, {"n": "b", "cap": "<b>OUTPUT Number</b> shows 3.", "ps": [2], "py": [2], "vars": [["Number", 3]], "hl": [], "out": ["3"], "pass": 1}, {"n": "u", "cap": "<b>Number ← Number - 1</b>. Number is now 2. This line moves the condition towards FALSE. <b>ENDWHILE</b> sends us back to the test.", "ps": [3, 4], "py": [3], "vars": [["Number", 2]], "hl": ["Number"], "out": ["3"], "pass": 1}, {"n": "d", "cap": "The test comes <b>first</b>. Is 2 &gt; 0? TRUE, so go into the body.", "ps": [1], "py": [1], "vars": [["Number", 2]], "hl": [], "out": ["3"], "pass": 2, "cond": ["2 > 0", true]}, {"n": "b", "cap": "<b>OUTPUT Number</b> shows 2.", "ps": [2], "py": [2], "vars": [["Number", 2]], "hl": [], "out": ["3", "2"], "pass": 2}, {"n": "u", "cap": "<b>Number ← Number - 1</b>. Number is now 1. This line moves the condition towards FALSE. <b>ENDWHILE</b> sends us back to the test.", "ps": [3, 4], "py": [3], "vars": [["Number", 1]], "hl": ["Number"], "out": ["3", "2"], "pass": 2}, {"n": "d", "cap": "The test comes <b>first</b>. Is 1 &gt; 0? TRUE, so go into the body.", "ps": [1], "py": [1], "vars": [["Number", 1]], "hl": [], "out": ["3", "2"], "pass": 3, "cond": ["1 > 0", true]}, {"n": "b", "cap": "<b>OUTPUT Number</b> shows 1.", "ps": [2], "py": [2], "vars": [["Number", 1]], "hl": [], "out": ["3", "2", "1"], "pass": 3}, {"n": "u", "cap": "<b>Number ← Number - 1</b>. Number is now 0. This line moves the condition towards FALSE. <b>ENDWHILE</b> sends us back to the test.", "ps": [3, 4], "py": [3], "vars": [["Number", 0]], "hl": ["Number"], "out": ["3", "2", "1"], "pass": 3}, {"n": "d", "cap": "Is 0 &gt; 0? <b>FALSE</b>, so the body is skipped and the program jumps past ENDWHILE.", "ps": [1], "py": [1], "vars": [["Number", 0]], "hl": [], "out": ["3", "2", "1"], "cond": ["0 > 0", false]}, {"n": "e", "cap": "<b>OUTPUT \"Go!\"</b>. The body ran 3 times. The test was made 4 times: one more than the passes.", "ps": [5], "py": [4], "vars": [["Number", 0]], "hl": [], "out": ["3", "2", "1", "Go!"], "note": "3 passes, 4 tests", "nc": "t3"}] });
flow($("#aW2"), { label: "WHILE validation", pseudo: PS2, py: PY2, chart: {"nodes": [{"id": "a", "k": "io", "x": 190, "y": 30, "w": 180, "h": 40, "t": "INPUT Age"}, {"id": "d", "k": "dec", "x": 190, "y": 125, "w": 250, "h": 74, "t": "Age < 0 OR Age > 120 ?"}, {"id": "b", "k": "io", "x": 190, "y": 222, "w": 190, "h": 40, "t": "OUTPUT \"Invalid\""}, {"id": "u", "k": "io", "x": 190, "y": 292, "w": 190, "h": 40, "t": "INPUT Age"}, {"id": "e", "k": "io", "x": 355.0, "y": 368, "w": 160, "h": 38, "t": "OUTPUT \"Accepted\""}], "lines": [[190, 50, 190, 88, "d"], [190, 162, 190, 202, "d"], [190, 242, 190, 272, "d"], [95, 292, 40, 292], [40, 292, 40, 125], [40, 125, 65.0, 125, "r"], [315.0, 125, 355.0, 125], [355.0, 125, 355.0, 349, "d"]], "labels": [[214, 186, "Yes"], [337.0, 115, "No"], [64, 330, "ENDWHILE"]]}, frames: [{"n": "a", "cap": "<b>INPUT Age</b> happens <b>before</b> the loop, so the condition has something to test. The user types 150.", "ps": [0], "py": [0], "vars": [["Age", 150]], "hl": ["Age"], "out": [], "inp": [-5, 16]}, {"n": "d", "cap": "Is 150 outside 0 to 120? <b>TRUE</b>, so the value is invalid and the body runs.", "ps": [1], "py": [1], "vars": [["Age", 150]], "hl": [], "out": [], "pass": 1, "cond": ["150 < 0 OR 150 > 120", true], "inp": [-5, 16]}, {"n": "b", "cap": "<b>OUTPUT \"Invalid\"</b> tells the user what went wrong.", "ps": [2], "py": [2], "vars": [["Age", 150]], "hl": [], "out": ["Invalid"], "pass": 1, "inp": [-5, 16]}, {"n": "u", "cap": "<b>INPUT Age</b> again, inside the loop. The user types -5. Back to the test.", "ps": [3, 4], "py": [3], "vars": [["Age", -5]], "hl": ["Age"], "out": ["Invalid"], "pass": 1, "inp": [16]}, {"n": "d", "cap": "Is -5 outside 0 to 120? <b>TRUE</b>, so the value is invalid and the body runs.", "ps": [1], "py": [1], "vars": [["Age", -5]], "hl": [], "out": ["Invalid"], "pass": 2, "cond": ["-5 < 0 OR -5 > 120", true], "inp": [16]}, {"n": "b", "cap": "<b>OUTPUT \"Invalid\"</b> tells the user what went wrong.", "ps": [2], "py": [2], "vars": [["Age", -5]], "hl": [], "out": ["Invalid", "Invalid"], "pass": 2, "inp": [16]}, {"n": "u", "cap": "<b>INPUT Age</b> again, inside the loop. The user types 16. Back to the test.", "ps": [3, 4], "py": [3], "vars": [["Age", 16]], "hl": ["Age"], "out": ["Invalid", "Invalid"], "pass": 2, "inp": []}, {"n": "d", "cap": "Is 16 outside 0 to 120? <b>FALSE</b>, so the loop is skipped.", "ps": [1], "py": [1], "vars": [["Age", 16]], "hl": [], "out": ["Invalid", "Invalid"], "cond": ["16 < 0 OR 16 > 120", false], "inp": []}, {"n": "e", "cap": "<b>OUTPUT \"Accepted\"</b>. The body ran 2 times, once for each invalid value.", "ps": [5], "py": [4], "vars": [["Age", 16]], "hl": [], "out": ["Invalid", "Invalid", "Accepted"], "note": "2 passes", "nc": "t3", "inp": []}] });
flow($("#aW3"), { label: "WHILE validation, valid first time", pseudo: PS2, py: PY2, chart: {"nodes": [{"id": "a", "k": "io", "x": 190, "y": 30, "w": 180, "h": 40, "t": "INPUT Age"}, {"id": "d", "k": "dec", "x": 190, "y": 125, "w": 250, "h": 74, "t": "Age < 0 OR Age > 120 ?"}, {"id": "b", "k": "io", "x": 190, "y": 222, "w": 190, "h": 40, "t": "OUTPUT \"Invalid\""}, {"id": "u", "k": "io", "x": 190, "y": 292, "w": 190, "h": 40, "t": "INPUT Age"}, {"id": "e", "k": "io", "x": 355.0, "y": 368, "w": 160, "h": 38, "t": "OUTPUT \"Accepted\""}], "lines": [[190, 50, 190, 88, "d"], [190, 162, 190, 202, "d"], [190, 242, 190, 272, "d"], [95, 292, 40, 292], [40, 292, 40, 125], [40, 125, 65.0, 125, "r"], [315.0, 125, 355.0, 125], [355.0, 125, 355.0, 349, "d"]], "labels": [[214, 186, "Yes"], [337.0, 115, "No"], [64, 330, "ENDWHILE"]]}, frames: [{"n": "a", "cap": "<b>INPUT Age</b> happens <b>before</b> the loop, so the condition has something to test. The user types 16.", "ps": [0], "py": [0], "vars": [["Age", 16]], "hl": ["Age"], "out": [], "inp": []}, {"n": "d", "cap": "Is 16 outside 0 to 120? <b>FALSE</b>, so the loop is skipped without running the body even once.", "ps": [1], "py": [1], "vars": [["Age", 16]], "hl": [], "out": [], "cond": ["16 < 0 OR 16 > 120", false], "inp": []}, {"n": "e", "cap": "<b>OUTPUT \"Accepted\"</b>. The first value was valid, so the body ran <b>0 times</b>. Only a WHILE loop can do that.", "ps": [5], "py": [4], "vars": [["Age", 16]], "hl": [], "out": ["Accepted"], "note": "0 passes", "nc": "t3", "inp": []}] });
tr($("#aW4"), { label: "WHILE with a rogue value", title: "Rogue value -1", pseudo: PS4, py: PY4, frames: [{"cap": "<b>Total ← 0</b>.", "ps": [0], "py": [0], "vars": [["Number", null], ["Total", 0]], "hl": ["Total"], "out": [], "inp": [5, 8, 2, -1]}, {"cap": "<b>INPUT Number</b> before the loop reads the first value, 5.", "ps": [1], "py": [1], "vars": [["Number", 5], ["Total", 0]], "hl": ["Number"], "out": [], "inp": [8, 2, -1]}, {"cap": "Is 5 &lt;&gt; -1? TRUE, so this is real data.", "ps": [2], "py": [2], "vars": [["Number", 5], ["Total", 0]], "hl": [], "out": [], "cond": ["5 <> -1", true], "inp": [8, 2, -1]}, {"cap": "<b>Total ← Total + Number</b>: 0 + 5 = 5.", "ps": [3], "py": [3], "vars": [["Number", 5], ["Total", 5]], "hl": ["Total"], "out": [], "inp": [8, 2, -1]}, {"cap": "<b>INPUT Number</b> at the <b>end</b> of the body reads the next value, 8.", "ps": [4], "py": [4], "vars": [["Number", 8], ["Total", 5]], "hl": ["Number"], "out": [], "inp": [2, -1]}, {"cap": "Is 8 &lt;&gt; -1? TRUE, so this is real data.", "ps": [2], "py": [2], "vars": [["Number", 8], ["Total", 5]], "hl": [], "out": [], "cond": ["8 <> -1", true], "inp": [2, -1]}, {"cap": "<b>Total ← Total + Number</b>: 5 + 8 = 13.", "ps": [3], "py": [3], "vars": [["Number", 8], ["Total", 13]], "hl": ["Total"], "out": [], "inp": [2, -1]}, {"cap": "<b>INPUT Number</b> at the <b>end</b> of the body reads the next value, 2.", "ps": [4], "py": [4], "vars": [["Number", 2], ["Total", 13]], "hl": ["Number"], "out": [], "inp": [-1]}, {"cap": "Is 2 &lt;&gt; -1? TRUE, so this is real data.", "ps": [2], "py": [2], "vars": [["Number", 2], ["Total", 13]], "hl": [], "out": [], "cond": ["2 <> -1", true], "inp": [-1]}, {"cap": "<b>Total ← Total + Number</b>: 13 + 2 = 15.", "ps": [3], "py": [3], "vars": [["Number", 2], ["Total", 15]], "hl": ["Total"], "out": [], "inp": [-1]}, {"cap": "<b>INPUT Number</b> at the <b>end</b> of the body reads the next value, -1.", "ps": [4], "py": [4], "vars": [["Number", -1], ["Total", 15]], "hl": ["Number"], "out": [], "inp": []}, {"cap": "Is -1 &lt;&gt; -1? FALSE. The <b>rogue value</b> -1 stops the loop and is never added.", "ps": [2], "py": [2], "vars": [["Number", -1], ["Total", 15]], "hl": [], "out": [], "cond": ["-1 <> -1", false], "inp": []}, {"cap": "<b>OUTPUT Total</b>: 15. If -1 had been typed first, the body would have run 0 times and the output would be 0.", "ps": [6], "py": [5], "vars": [["Number", -1], ["Total", 15]], "hl": [], "out": ["15"], "note": "3 values added", "nc": "t3", "inp": []}] });
Lib.codePanel($("#cdA"), { pseudo: PS1, py: PY1 });
Lib.codePanel($("#cdB"), { pseudo: PS2, py: PY2 });
Lib.codePanel($("#cdC"), { pseudo: PS4, py: PY4 });
Lib.codePanel($("#cdD"), { pseudo: ["Population ← 1000", "Years ← 0", "WHILE Population < 2000 DO", "    Population ← Population * 1.1", "    Years ← Years + 1", "ENDWHILE", "OUTPUT Years"], py: ["population = 1000", "years = 0", "while population < 2000:", "    population = population * 1.1", "    years = years + 1", "print(years)"] });
Lib.codePanel($("#cdE"), { pseudo: ["Count ← 1", "WHILE Count <= 10 DO", "    OUTPUT Count", "    Count ← Count + 1", "ENDWHILE"], py: ["count = 1", "while count <= 10:", "    print(count)", "    count = count + 1"] });
Lib.codePanel($("#cdG"), { pseudo: ["Lives ← 3", "Score ← 0", "WHILE Lives > 0 DO", "    INPUT Hit", '    IF Hit = "Y"', "      THEN", "        Lives ← Lives - 1", "      ELSE", "        Score ← Score + 10", "    ENDIF", "ENDWHILE", 'OUTPUT "Game over. Score: ", Score'],
  py: ["lives = 3", "score = 0", "while lives > 0:", "    hit = input()", '    if hit == "Y":', "        lives = lives - 1", "    else:", "        score = score + 10", 'print("Game over. Score:", score)'] });
Lib.codePanel($("#cdH"), { pseudo: ["INPUT Temperature", "WHILE Temperature < 20 DO", '    OUTPUT "Heater on"', "    INPUT Temperature", "ENDWHILE", 'OUTPUT "Heater off"'], py: ["temperature = float(input())", "while temperature < 20:", '    print("Heater on")', "    temperature = float(input())", 'print("Heater off")'] });


/* ---------- Memorise ---------- */
recall($("#rc1"), { lines: ["Number ← [[3:5]]", "[[1:WHILE]] Number [[2:>]] [[3:0]] [[1:DO]]", "    [[3:OUTPUT]] Number", "    Number ← [[2:Number - 1]]", "[[1:ENDWHILE]]"] });
recall($("#rc2"), { lines: ["[[2:INPUT]] Mark", "[[1:WHILE]] Mark [[3:<]] 0 [[2:OR]] Mark [[3:>]] 100 [[1:DO]]", '    [[3:OUTPUT]] "Invalid"', "    [[2:INPUT]] [[3:Mark]]", "[[1:ENDWHILE]]"] });
recall($("#rc3"), { lines: ["Total ← [[2:0]]", "[[2:INPUT]] Number", "[[1:WHILE]] Number [[2:<>]] [[3:-1]] [[1:DO]]", "    Total ← [[3:Total + Number]]", "    [[2:INPUT]] [[3:Number]]", "[[1:ENDWHILE]]", "OUTPUT [[3:Total]]"] });
const N4 = "    ";
Lib.order($("#o1"), { prompt: "Put the validation loop in order.", items: ["INPUT Mark", "WHILE Mark < 0 OR Mark > 100 DO", N4 + 'OUTPUT "Invalid"', N4 + "INPUT Mark", "ENDWHILE", 'OUTPUT "Saved"'], done: "INPUT before, test, message, INPUT again, ENDWHILE." });
Lib.order($("#o2"), { prompt: "Put the rogue value loop in order.", items: ["Total ← 0", "INPUT Number", "WHILE Number <> -1 DO", N4 + "Total ← Total + Number", N4 + "INPUT Number", "ENDWHILE", "OUTPUT Total"], done: "The INPUT inside the loop is the last line of the body." });

/* ---------- Explore ---------- */
(() => {
  const cp = Lib.codePanel($("#vcode"), { pseudo: ["INPUT Age", "WHILE Age < 0 OR Age > 120 DO", '    OUTPUT "Invalid"', "    INPUT Age", "ENDWHILE", 'OUTPUT "Accepted"'], py: ["age = int(input())", "while age < 0 or age > 120:", '    print("Invalid")', "    age = int(input())", 'print("Accepted")'] });
  let first, passes, done; const log = $("#vlog");
  const add = (h) => { log.innerHTML += h + "<br>"; log.scrollTop = log.scrollHeight; };
  const reset = () => { first = true; passes = 0; done = false; log.innerHTML = '<span class="dim">Line 1: INPUT Age is waiting for you.</span><br>'; $("#vn").textContent = 0; $("#vs").textContent = "waiting at line 1"; cp.hl([0], [0]); $("#vin").value = ""; };
  const go = () => {
    const v = $("#vin").value.trim(); if (done || v === "" || isNaN(+v)) return; const a = +v; $("#vin").value = "";
    if (!first) { passes++; $("#vn").textContent = passes; }
    add(`${first ? "Line 1" : "Line 4"}: INPUT Age ← <b>${a}</b>`); first = false;
    const bad = a < 0 || a > 120;
    add(`Line 2: ${a} < 0 OR ${a} > 120 is <b class="${bad ? "bad" : "good"}">${bad ? "TRUE" : "FALSE"}</b>`);
    if (bad) { add('<span class="bad">Line 3: OUTPUT "Invalid"</span>'); add('<span class="dim">Line 4: INPUT Age is waiting...</span>'); $("#vs").textContent = "waiting at line 4"; cp.hl([2, 3], [2, 3]); }
    else { add('<span class="good">Line 6: OUTPUT "Accepted". The loop is over.</span>'); $("#vs").textContent = passes ? `finished after ${passes} pass${passes > 1 ? "es" : ""}` : "finished: 0 passes"; done = true; cp.hl([5], [4]); }
  };
  $("#vgo").onclick = go; $("#vin").addEventListener("keydown", (e) => e.key === "Enter" && go()); $("#vre").onclick = reset; reset();
})();
(() => {
  const upd = () => {
    const q = $("#sin").value.trim().split(/[\s,]+/).filter(Boolean).map(Number).filter((x) => !isNaN(x)).slice(0, 15);
    let rows = [], t = 0, k = 0, n = q[k];
    rows.push(["", "0", n === undefined ? "?" : n, ""]);
    while (n !== undefined && n !== -1) { t += n; k++; n = q[k]; rows.push([`${t - q[k - 1]} + ${q[k - 1]}`, t, n === undefined ? "?" : n, ""]); }
    const ended = n === -1; if (ended) rows.push(["", "", "", t]);
    $("#stab").innerHTML = `<div class="tw"><table class="t"><tr><th>Working</th><th>Total</th><th>Number</th><th>OUTPUT</th></tr>${rows.map((r) => `<tr>${r.map((c) => `<td>${c}</td>`).join("")}</tr>`).join("")}</table></div>`;
    const ignored = ended ? q.length - k - 1 : 0;
    $("#svd").innerHTML = !ended ? "There is no -1, so the loop would wait for more input forever. Add -1 to the end." : k === 0 ? "-1 came first, so the condition was FALSE straight away: <b>0 passes</b>, output 0." : `<b>${k}</b> pass${k > 1 ? "es" : ""}. -1 was tested but never added.${ignored ? ` The ${ignored} value${ignored > 1 ? "s" : ""} after -1 ${ignored > 1 ? "were" : "was"} never read.` : ""}`;
  };
  $("#sin").addEventListener("input", upd); upd();
})();
(() => {
  let a, b, c;
  const upd = () => {
    if (!a || !b || !c) return; let m = a.get(), y = 0; const tg = b.get(), r = c.get(), rows = [];
    while (m < tg && y < 60) { const o = m; m = m * (1 + r / 100); y++; rows.push([y, o.toFixed(2), m.toFixed(2)]); }
    Lib.codePanel($("#mcode"), { pseudo: [`Money ← ${a.get()}`, "Years ← 0", `WHILE Money < ${tg} DO`, `    Money ← Money * ${(1 + r / 100).toFixed(2)}`, "    Years ← Years + 1", "ENDWHILE", "OUTPUT Years"], py: [`money = ${a.get()}`, "years = 0", `while money < ${tg}:`, `    money = money * ${(1 + r / 100).toFixed(2)}`, "    years = years + 1", "print(years)"] });
    $("#mtab").innerHTML = rows.length ? `<div class="tw"><table class="t"><tr><th>Pass (Years)</th><th>Money before</th><th>Money after</th></tr>${rows.slice(0, 12).map((x) => `<tr><td>${x[0]}</td><td>${x[1]}</td><td>${x[2]}</td></tr>`).join("")}${rows.length > 12 ? `<tr><td colspan="3">... ${rows.length - 12} more rows</td></tr>` : ""}</table></div>` : "";
    $("#mvd").innerHTML = rows.length ? `Money &lt; ${tg} was TRUE for <b>${y}</b> passes. Output: <b>${y}</b>.` : `${a.get()} &lt; ${tg} is FALSE at the start, so the body runs <b>0 times</b>. Output: 0.`;
  };
  a = Lib.slider($("#m1"), { id: "ms", label: "Starting money ", min: 50, max: 1000, step: 50, value: 100, onInput: upd });
  b = Lib.slider($("#m2"), { id: "mt", label: "Target ", min: 100, max: 1000, step: 50, value: 200, onInput: upd });
  c = Lib.slider($("#m3"), { id: "mr", label: "Interest % per year ", min: 5, max: 50, step: 5, value: 10, onInput: upd });
  upd();
})();
(() => {
  const C = [["Number <> 0", (n) => n !== 0], ["Number > 0", (n) => n > 0], ["Number <> 10", (n) => n !== 10], ["Number < 10", (n) => n < 10]];
  const U = [["Number ← Number - 1", (n) => n - 1], ["Number ← Number + 1", (n) => n + 1], ["Number ← Number - 2", (n) => n - 2], ["Number ← Number + 2", (n) => n + 2], ["(nothing changes Number)", (n) => n]];
  $("#icond").innerHTML = C.map((c, i) => `<option value="${i}">${c[0]}</option>`).join("");
  $("#iupd").innerHTML = U.map((c, i) => `<option value="${i}">${c[0]}</option>`).join("");
  let a;
  const upd = () => {
    if (!a) return; let n = a.get(); const c = C[+$("#icond").value], u = U[+$("#iupd").value], v = [];
    while (c[1](n) && v.length < 25) { v.push(n); n = u[1](n); }
    const inf = v.length >= 25 && c[1](n);
    $("#ichips").innerHTML = v.map((x) => `<span>${x}</span>`).join("") + (inf ? "<span>…</span>" : "");
    $("#ivd").innerHTML = !v.length ? `${c[0].replace("Number", a.get())} is FALSE at the start: <b>0 passes</b>.` : inf ? `<b>Infinite loop.</b> ${u[1](5) === 5 ? "Nothing in the body changes Number." : "Number keeps changing but the condition never becomes FALSE: either it moves the wrong way or it jumps past the stopping value."}` : `Stops after <b>${v.length}</b> pass${v.length > 1 ? "es" : ""}, when Number is ${n}.`;
    $("#ivd").style.borderColor = inf ? "var(--bad)" : "";
  };
  a = Lib.slider($("#i1"), { id: "is", label: "Number ← ", min: 0, max: 12, value: 5, onInput: upd });
  $("#icond").onchange = upd; $("#iupd").onchange = upd; upd();
})();

/* ---------- Practise ---------- */
gaps($("#g1"), { prompt: "a) Output 5, 4, 3, 2, 1.", lines: ["Number ← [[5]]", "[[WHILE]] Number > 0 [[DO]]", "    OUTPUT Number", "    Number ← Number [[-]] 1", "[[ENDWHILE]]"] });
gaps($("#g2"), { prompt: "b) Keep asking while the mark is outside 0 to 100.", lines: ["INPUT Mark", "WHILE Mark < 0 [[OR]] Mark > [[100]] DO", '    OUTPUT "Error"', "    [[INPUT]] [[Mark]]", "ENDWHILE"] });
gaps($("#g3"), { prompt: "c) Total numbers until -1 is entered.", lines: ["Total ← 0", "INPUT Num", "WHILE Num [[<>]] -1 DO", "    Total ← [[Total + Num|Total+Num|Num + Total]]", "    [[INPUT Num]]", "ENDWHILE", "OUTPUT Total"] });
gaps($("#g4"), { prompt: "d) How many times can 1 be doubled before it passes 1000?", lines: ["Value ← 1", "Times ← [[0]]", "WHILE Value [[<=|<]] 1000 DO", "    Value ← Value * [[2]]", "    Times ← [[Times + 1|Times+1]]", "ENDWHILE", "OUTPUT Times"] });
gaps($("#g5"), { prompt: "e) A WHILE loop that outputs 1 to 10.", lines: ["Count ← [[1]]", "WHILE Count [[<=]] 10 DO", "    OUTPUT Count", "    Count ← [[Count + 1|Count+1]]", "ENDWHILE"] });
gaps($("#g6"), { prompt: "f) A game that runs while the player has lives.", lines: ["Lives ← 3", "WHILE Lives [[>|<>]] 0 DO", "    INPUT Hit", '    IF Hit = "Y"', "      THEN", "        Lives ← [[Lives - 1|Lives-1]]", "    ENDIF", "[[ENDWHILE]]", 'OUTPUT "Game over"'] });
const cq = (l) => `<span class="cq">${l.map(Lib.esc).join("\n")}</span>`;
Lib.calc($("#c1"), { qs: [
  { q: cq(["N ← 10", "WHILE N > 0 DO", "    N ← N - 2", "ENDWHILE"]), a: 5, hint: "List N at each test.", sol: "Tests: 10, 8, 6, 4, 2 are TRUE; 0 is FALSE. 5 passes." },
  { q: cq(["N ← 0", "WHILE N > 0 DO", "    N ← N - 1", "ENDWHILE"]), a: 0, hint: "Test it once.", sol: "0 > 0 is FALSE straight away: 0 passes." },
  { q: cq(["N ← 1", "WHILE N < 100 DO", "    N ← N * 3", "ENDWHILE"]), a: 5, hint: "1, 3, 9 ...", sol: "1, 3, 9, 27, 81 pass the test; 243 does not. 5 passes." },
  { q: cq(["N ← 20", "WHILE N >= 5 DO", "    N ← N - 5", "ENDWHILE"]), a: 4, hint: ">= includes 5.", sol: "20, 15, 10, 5 pass; 0 does not. 4 passes." },
  { q: cq(["X ← 64", "WHILE X > 1 DO", "    X ← X DIV 2", "ENDWHILE"]), a: 6, hint: "Halve until 1.", sol: "64, 32, 16, 8, 4, 2 pass; 1 does not. 6 passes." },
  { q: "The rogue value loop from Learn gets the inputs 4, 7, -1. How many passes?", a: 2, hint: "-1 is not processed.", sol: "4 and 7 are processed: 2 passes." },
  { q: "The same loop gets -1 as the very first input. How many passes?", a: 0, hint: "Where is the test?", sol: "-1 <> -1 is FALSE at the first test: 0 passes." }] });
Lib.calc($("#c2"), { qs: [
  { q: cq(["N ← 1", "WHILE N < 20 DO", "    OUTPUT N", "    N ← N * 2", "ENDWHILE"]), t: ["124816", "1,2,4,8,16"], ph: "output", hint: "Double each time.", sol: "1 2 4 8 16. 32 fails the test." },
  { q: cq(["N ← 5", "WHILE N > 5 DO", "    OUTPUT N", "    N ← N - 1", "ENDWHILE", 'OUTPUT "Done"']), t: ["DONE"], ph: "output", hint: "Is 5 > 5?", sol: "Done. The body never runs." },
  { q: cq(["X ← 10", "Y ← 0", "WHILE X > Y DO", "    X ← X - 2", "    Y ← Y + 1", "ENDWHILE", "OUTPUT X, Y"]), t: ["24", "2,4"], ph: "output", hint: "Track both: (10,0), (8,1) ...", sol: "(8,1), (6,2), (4,3), (2,4). 2 > 4 is FALSE. Output 2 4." },
  { q: cq(["Total ← 0", "N ← 1", "WHILE Total < 10 DO", "    Total ← Total + N", "    N ← N + 1", "ENDWHILE", "OUTPUT N"]), a: 5, hint: "Total goes 1, 3, 6, 10.", sol: "Total 10 stops the loop. N was increased 4 times: 5." },
  { q: cq(["N ← 3", "WHILE N <> 0 DO", "    OUTPUT N", "    N ← N - 1", "ENDWHILE"]), t: ["321", "3,2,1"], ph: "output", hint: "0 is not output.", sol: "3 2 1" },
  { q: cq(["Count ← 0", "N ← 100", "WHILE N >= 10 DO", "    N ← N - 30", "    Count ← Count + 1", "ENDWHILE", "OUTPUT Count, N"]), t: ["4-20", "4,-20"], ph: "output", hint: "10 >= 10 is TRUE.", sol: "100 → 70 → 40 → 10 → -20. Output 4 -20." }] });
ttab($("#tt1"), { prompt: "a) Complete the trace table.", code: ["Number ← 1", "Count ← 0", "WHILE Number < 50 DO", "    Number ← Number * 3", "    Count ← Count + 1", "ENDWHILE", "OUTPUT Count, Number"], cols: ["Number", "Count", "OUTPUT"],
  rows: [["=1", "=0", ""], ["3", "1", ""], ["9", "2", ""], ["27", "3", ""], ["81", "4", ""], ["", "", "4, 81|4 81|4,81"]], done: "81 < 50 is FALSE, so the loop stops with Number at 81." });
ttab($("#tt2"), { prompt: "b) The inputs are 6, 3, 9, -1.", code: ["Total ← 0", "Count ← 0", "INPUT Num", "WHILE Num <> -1 DO", "    Total ← Total + Num", "    Count ← Count + 1", "    INPUT Num", "ENDWHILE", "OUTPUT Total / Count"], cols: ["Total", "Count", "Num", "OUTPUT"],
  rows: [["=0", "=0", "=6", ""], ["6", "1", "3", ""], ["9", "2", "9", ""], ["18", "3", "-1", ""], ["", "", "", "6"]], done: "18 / 3 = 6. The -1 is never counted." });
Lib.quiz($("#qz1"), { qs: [
  { q: "Why does this never stop?" + cq(["N ← 5", "WHILE N > 0 DO", "    OUTPUT N", "ENDWHILE"]), opts: ["Nothing in the body changes N", "The condition should be N >= 0", "OUTPUT cannot go in a loop", "N should start at 0"], a: 0, why: "N stays 5, so N > 0 is always TRUE." },
  { q: "What is missing?" + cq(["WHILE Count < 10", "    Count ← Count + 1", "ENDWHILE"]), opts: ["DO at the end of the WHILE line", "THEN after the condition", "NEXT Count", "UNTIL"], a: 0, why: "The first line is WHILE condition DO." },
  { q: "What is wrong?" + cq(["WHILE Age < 0 OR Age > 120 DO", '    OUTPUT "Invalid"', "    INPUT Age", "ENDWHILE"]), opts: ["Age has no value at the first test: INPUT Age is needed before WHILE", "OR should be AND", "The loop needs ENDIF", "Nothing"], a: 0, why: "The condition is tested before the body, so Age must be input first." },
  { q: "Why does this never stop?" + cq(["INPUT Num", "WHILE Num <> -1 DO", "    Total ← Total + Num", "ENDWHILE"]), opts: ["There is no INPUT Num inside the loop", "-1 cannot be a rogue value", "Total should be output inside", "<> should be ="], a: 0, why: "Num never changes after the first input." },
  { q: "This should count down from 5. What is wrong?" + cq(["N ← 5", "WHILE N > 0 DO", "    OUTPUT N", "    N ← N + 1", "ENDWHILE"]), opts: ["N goes up, away from 0: it should be N ← N - 1", "N should start at 0", "> should be <", "Nothing"], a: 0, why: "The change must move the condition towards FALSE." },
  { q: "Which line ends a WHILE loop?", opts: ["ENDWHILE", "NEXT", "UNTIL", "ENDIF"], a: 0, why: "NEXT ends FOR, UNTIL ends REPEAT, ENDIF ends IF." }] });
Lib.match($("#mt1"), { prompt: "Match each WHILE line to when the loop stops.", pairs: [["WHILE Num <> -1 DO", "when -1 is entered"], ["WHILE Lives > 0 DO", "when Lives reaches 0"], ["WHILE Total < 100 DO", "when Total reaches 100 or more"], ["WHILE Guess <> Secret DO", "when the guess is right"], ["WHILE Age < 0 OR Age > 120 DO", "when Age is from 0 to 120"]], done: "WHILE stops when its condition becomes FALSE." });
Lib.classify($("#cl1"), { prompt: "Which loop fits best?", buckets: [{ label: "WHILE (might run 0 times)" }, { label: "FOR (count known)" }, { label: "REPEAT (at least once)" }], items: [
  { text: "Serve customers while the queue is not empty", b: 0 }, { text: "Add numbers until -1, which might be typed first", b: 0 }, { text: "Heat the room while it is below 20°C", b: 0 }, { text: "Keep the game running while Lives > 0", b: 0 },
  { text: "Output 20 lines", b: 1 }, { text: "Read exactly 12 monthly totals", b: 1 },
  { text: "Show a menu, until the user picks Quit", b: 2 }, { text: "Roll a dice until it shows 6", b: 2 }],
  done: "Unknown count and possibly zero: WHILE." });
Lib.cards($("#fc1"), { cards: [
  ["Condition-controlled loop", "A loop that repeats depending on a condition, not a set count. WHILE and REPEAT are both condition-controlled."],
  ["Pre-condition loop", "A loop that tests its condition before the body: WHILE. It may run zero times."],
  ["WHILE ... DO", "Starts the loop. The condition between them is tested before every pass."],
  ["ENDWHILE", "Ends the body and sends the program back to the WHILE test."],
  ["Rogue value (sentinel)", "A special value, such as -1, that means \"no more data\" and stops the loop."],
  ["Validation loop", "Keeps asking for input while it is invalid."],
  ["Infinite loop", "A loop that never ends because its condition never becomes FALSE."],
  ["Zero passes", "What happens in a WHILE loop when the condition is FALSE at the first test."]] });

