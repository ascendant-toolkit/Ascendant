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

const PS1 = ["Tries ← 0", "REPEAT", "    INPUT Password", "    Tries ← Tries + 1", "UNTIL Password = \"open\"", "OUTPUT \"Welcome\""], PY1 = ["tries = 0", "while True:", "    password = input()", "    tries = tries + 1", "    if password == \"open\":", "        break", "print(\"Welcome\")"], PS2 = ["Rolls ← 0", "REPEAT", "    Roll ← ROUND(RANDOM() * 5, 0) + 1", "    Rolls ← Rolls + 1", "UNTIL Roll = 6", "OUTPUT Rolls"], PY2 = ["import random", "rolls = 0", "while True:", "    roll = random.randint(1, 6)", "    rolls = rolls + 1", "    if roll == 6:", "        break", "print(rolls)"], PS3 = ["REPEAT", "    INPUT Mark", "    IF Mark < 0 OR Mark > 100", "      THEN", "        OUTPUT \"Out of range\"", "    ENDIF", "UNTIL Mark >= 0 AND Mark <= 100", "OUTPUT \"Saved: \", Mark"], PY3 = ["while True:", "    mark = int(input())", "    if mark < 0 or mark > 100:", "        print(\"Out of range\")", "    else:", "        break", "print(\"Saved:\", mark)"];
flow($("#aR1"), { label: "REPEAT loop flowchart", pseudo: PS1, py: PY1, chart: {"nodes": [{"id": "a", "k": "proc", "x": 190, "y": 30, "w": 180, "h": 40, "t": "Tries ← 0"}, {"id": "b", "k": "io", "x": 190, "y": 105, "w": 190, "h": 40, "t": "INPUT Password"}, {"id": "c", "k": "proc", "x": 190, "y": 175, "w": 190, "h": 40, "t": "Tries ← Tries + 1"}, {"id": "d", "k": "dec", "x": 190, "y": 262, "w": 230, "h": 74, "t": "Password = \"open\" ?"}, {"id": "e", "k": "io", "x": 190, "y": 366, "w": 180, "h": 36, "t": "OUTPUT \"Welcome\""}], "lines": [[190, 50, 190, 85, "d"], [190, 125, 190, 155, "d"], [190, 195, 190, 225, "d"], [190, 299, 190, 348, "d"], [75.0, 262, 40, 262], [40, 262, 40, 105], [40, 105, 95, 105, "r"]], "labels": [[214, 326, "Yes"], [64, 252, "No"], [64, 95, "back"]]}, frames: [{"n": "a", "cap": "<b>Tries ← 0</b>. Then the word <b>REPEAT</b>: it marks the top of the loop but tests <b>nothing</b>.", "ps": [0, 1], "py": [0, 1], "vars": [["Password", null], ["Tries", 0]], "hl": ["Tries"], "out": [], "inp": ["cat", "1234", "open"]}, {"n": "b", "cap": "Straight into the body. <b>INPUT Password</b>: the user types \"cat\".", "ps": [2], "py": [2], "vars": [["Password", "cat"], ["Tries", 0]], "hl": ["Password"], "out": [], "pass": 1, "inp": ["1234", "open"]}, {"n": "c", "cap": "<b>Tries ← Tries + 1</b>. Tries is 1.", "ps": [3], "py": [3], "vars": [["Password", "cat"], ["Tries", 1]], "hl": ["Tries"], "out": [], "pass": 1, "inp": ["1234", "open"]}, {"n": "d", "cap": "Only now, at the <b>bottom</b>, is the condition tested. Is \"cat\" = \"open\"? <b>FALSE</b>, so go back up to REPEAT.", "ps": [4], "py": [1], "vars": [["Password", "cat"], ["Tries", 1]], "hl": [], "out": [], "pass": 1, "cond": ["\"cat\" = \"open\"", false], "inp": ["1234", "open"]}, {"n": "b", "cap": "Straight into the body. <b>INPUT Password</b>: the user types \"1234\".", "ps": [2], "py": [2], "vars": [["Password", "1234"], ["Tries", 1]], "hl": ["Password"], "out": [], "pass": 2, "inp": ["open"]}, {"n": "c", "cap": "<b>Tries ← Tries + 1</b>. Tries is 2.", "ps": [3], "py": [3], "vars": [["Password", "1234"], ["Tries", 2]], "hl": ["Tries"], "out": [], "pass": 2, "inp": ["open"]}, {"n": "d", "cap": "Only now, at the <b>bottom</b>, is the condition tested. Is \"1234\" = \"open\"? <b>FALSE</b>, so go back up to REPEAT.", "ps": [4], "py": [1], "vars": [["Password", "1234"], ["Tries", 2]], "hl": [], "out": [], "pass": 2, "cond": ["\"1234\" = \"open\"", false], "inp": ["open"]}, {"n": "b", "cap": "Straight into the body. <b>INPUT Password</b>: the user types \"open\".", "ps": [2], "py": [2], "vars": [["Password", "open"], ["Tries", 2]], "hl": ["Password"], "out": [], "pass": 3, "inp": []}, {"n": "c", "cap": "<b>Tries ← Tries + 1</b>. Tries is 3.", "ps": [3], "py": [3], "vars": [["Password", "open"], ["Tries", 3]], "hl": ["Tries"], "out": [], "pass": 3, "inp": []}, {"n": "d", "cap": "Only now, at the <b>bottom</b>, is the condition tested. Is \"open\" = \"open\"? <b>TRUE</b>, so the loop stops.", "ps": [4], "py": [4, 5], "vars": [["Password", "open"], ["Tries", 3]], "hl": [], "out": [], "pass": 3, "cond": ["\"open\" = \"open\"", true], "inp": []}, {"n": "e", "cap": "<b>OUTPUT \"Welcome\"</b>. The body ran 3 times.", "ps": [5], "py": [6], "vars": [["Password", "open"], ["Tries", 3]], "hl": [], "out": ["Welcome"], "note": "3 passes", "nc": "t3", "inp": []}] });
flow($("#aR2"), { label: "REPEAT loop, right first time", pseudo: PS1, py: PY1, chart: {"nodes": [{"id": "a", "k": "proc", "x": 190, "y": 30, "w": 180, "h": 40, "t": "Tries ← 0"}, {"id": "b", "k": "io", "x": 190, "y": 105, "w": 190, "h": 40, "t": "INPUT Password"}, {"id": "c", "k": "proc", "x": 190, "y": 175, "w": 190, "h": 40, "t": "Tries ← Tries + 1"}, {"id": "d", "k": "dec", "x": 190, "y": 262, "w": 230, "h": 74, "t": "Password = \"open\" ?"}, {"id": "e", "k": "io", "x": 190, "y": 366, "w": 180, "h": 36, "t": "OUTPUT \"Welcome\""}], "lines": [[190, 50, 190, 85, "d"], [190, 125, 190, 155, "d"], [190, 195, 190, 225, "d"], [190, 299, 190, 348, "d"], [75.0, 262, 40, 262], [40, 262, 40, 105], [40, 105, 95, 105, "r"]], "labels": [[214, 326, "Yes"], [64, 252, "No"], [64, 95, "back"]]}, frames: [{"n": "a", "cap": "<b>Tries ← 0</b>. Then the word <b>REPEAT</b>: it marks the top of the loop but tests <b>nothing</b>.", "ps": [0, 1], "py": [0, 1], "vars": [["Password", null], ["Tries", 0]], "hl": ["Tries"], "out": [], "inp": ["open"]}, {"n": "b", "cap": "Straight into the body. <b>INPUT Password</b>: the user types \"open\".", "ps": [2], "py": [2], "vars": [["Password", "open"], ["Tries", 0]], "hl": ["Password"], "out": [], "pass": 1, "inp": []}, {"n": "c", "cap": "<b>Tries ← Tries + 1</b>. Tries is 1.", "ps": [3], "py": [3], "vars": [["Password", "open"], ["Tries", 1]], "hl": ["Tries"], "out": [], "pass": 1, "inp": []}, {"n": "d", "cap": "Only now, at the <b>bottom</b>, is the condition tested. Is \"open\" = \"open\"? <b>TRUE</b>, so the loop stops.", "ps": [4], "py": [4, 5], "vars": [["Password", "open"], ["Tries", 1]], "hl": [], "out": [], "pass": 1, "cond": ["\"open\" = \"open\"", true], "inp": []}, {"n": "e", "cap": "<b>OUTPUT \"Welcome\"</b>. Right first time, and the body <b>still ran once</b>. A REPEAT loop always does.", "ps": [5], "py": [6], "vars": [["Password", "open"], ["Tries", 1]], "hl": [], "out": ["Welcome"], "note": "1 pass", "nc": "t3", "inp": []}] });
flow($("#aR3"), { label: "Roll until a six", pseudo: PS2, py: PY2, chart: {"nodes": [{"id": "a", "k": "proc", "x": 190, "y": 30, "w": 180, "h": 40, "t": "Rolls ← 0"}, {"id": "b", "k": "proc", "x": 190, "y": 105, "w": 190, "h": 40, "t": "Roll ← random 1-6"}, {"id": "c", "k": "proc", "x": 190, "y": 175, "w": 190, "h": 40, "t": "Rolls ← Rolls + 1"}, {"id": "d", "k": "dec", "x": 190, "y": 262, "w": 200, "h": 74, "t": "Roll = 6 ?"}, {"id": "e", "k": "io", "x": 190, "y": 366, "w": 180, "h": 36, "t": "OUTPUT Rolls"}], "lines": [[190, 50, 190, 85, "d"], [190, 125, 190, 155, "d"], [190, 195, 190, 225, "d"], [190, 299, 190, 348, "d"], [90.0, 262, 40, 262], [40, 262, 40, 105], [40, 105, 95, 105, "r"]], "labels": [[214, 326, "Yes"], [64, 252, "No"], [64, 95, "back"]]}, frames: [{"n": "a", "cap": "<b>Rolls ← 0</b>. We cannot test the dice before it has been rolled, so the test must go at the end.", "ps": [0, 1], "py": [1, 2], "vars": [["Roll", null], ["Rolls", 0]], "hl": ["Rolls"], "out": []}, {"n": "b", "cap": "Roll the dice: <b>4</b>.", "ps": [2], "py": [3], "vars": [["Roll", 4], ["Rolls", 0]], "hl": ["Roll"], "out": [], "pass": 1}, {"n": "c", "cap": "<b>Rolls ← Rolls + 1</b> = 1.", "ps": [3], "py": [4], "vars": [["Roll", 4], ["Rolls", 1]], "hl": ["Rolls"], "out": [], "pass": 1}, {"n": "d", "cap": "<b>UNTIL Roll = 6</b>. Is 4 = 6? FALSE: roll again.", "ps": [4], "py": [5], "vars": [["Roll", 4], ["Rolls", 1]], "hl": [], "out": [], "pass": 1, "cond": ["4 = 6", false]}, {"n": "b", "cap": "Roll the dice: <b>2</b>.", "ps": [2], "py": [3], "vars": [["Roll", 2], ["Rolls", 1]], "hl": ["Roll"], "out": [], "pass": 2}, {"n": "c", "cap": "<b>Rolls ← Rolls + 1</b> = 2.", "ps": [3], "py": [4], "vars": [["Roll", 2], ["Rolls", 2]], "hl": ["Rolls"], "out": [], "pass": 2}, {"n": "d", "cap": "<b>UNTIL Roll = 6</b>. Is 2 = 6? FALSE: roll again.", "ps": [4], "py": [5], "vars": [["Roll", 2], ["Rolls", 2]], "hl": [], "out": [], "pass": 2, "cond": ["2 = 6", false]}, {"n": "b", "cap": "Roll the dice: <b>6</b>.", "ps": [2], "py": [3], "vars": [["Roll", 6], ["Rolls", 2]], "hl": ["Roll"], "out": [], "pass": 3}, {"n": "c", "cap": "<b>Rolls ← Rolls + 1</b> = 3.", "ps": [3], "py": [4], "vars": [["Roll", 6], ["Rolls", 3]], "hl": ["Rolls"], "out": [], "pass": 3}, {"n": "d", "cap": "<b>UNTIL Roll = 6</b>. Is 6 = 6? TRUE: stop.", "ps": [4], "py": [5, 6], "vars": [["Roll", 6], ["Rolls", 3]], "hl": [], "out": [], "pass": 3, "cond": ["6 = 6", true]}, {"n": "e", "cap": "<b>OUTPUT Rolls</b>: 3. Run it again and the number of passes will be different. That is why this cannot be a FOR loop.", "ps": [5], "py": [7], "vars": [["Roll", 6], ["Rolls", 3]], "hl": [], "out": ["3"], "note": "3 passes", "nc": "t3"}] });
tr($("#aR4"), { label: "REPEAT validation", title: "Validation with a message", pseudo: PS3, py: PY3, frames: [{"cap": "<b>REPEAT</b>: no test yet, go straight into the body. There is only <b>one</b> INPUT, inside the loop.", "ps": [0], "py": [0], "vars": [["Mark", null]], "hl": [], "out": [], "inp": [105, -3, 72]}, {"cap": "<b>INPUT Mark</b>: 105.", "ps": [1], "py": [1], "vars": [["Mark", 105]], "hl": ["Mark"], "out": [], "inp": [-3, 72]}, {"cap": "105 is outside 0 to 100, so the IF outputs <b>Out of range</b>.", "ps": [2, 3, 4], "py": [2, 3], "vars": [["Mark", 105]], "hl": [], "out": ["Out of range"], "inp": [-3, 72]}, {"cap": "<b>UNTIL Mark &gt;= 0 AND Mark &lt;= 100</b>. FALSE: go back to REPEAT.", "ps": [6], "py": [0], "vars": [["Mark", 105]], "hl": [], "out": ["Out of range"], "cond": ["105 >= 0 AND 105 <= 100", false], "inp": [-3, 72]}, {"cap": "<b>INPUT Mark</b>: -3.", "ps": [1], "py": [1], "vars": [["Mark", -3]], "hl": ["Mark"], "out": ["Out of range"], "inp": [72]}, {"cap": "-3 is outside 0 to 100, so the IF outputs <b>Out of range</b>.", "ps": [2, 3, 4], "py": [2, 3], "vars": [["Mark", -3]], "hl": [], "out": ["Out of range", "Out of range"], "inp": [72]}, {"cap": "<b>UNTIL Mark &gt;= 0 AND Mark &lt;= 100</b>. FALSE: go back to REPEAT.", "ps": [6], "py": [0], "vars": [["Mark", -3]], "hl": [], "out": ["Out of range", "Out of range"], "cond": ["-3 >= 0 AND -3 <= 100", false], "inp": [72]}, {"cap": "<b>INPUT Mark</b>: 72.", "ps": [1], "py": [1], "vars": [["Mark", 72]], "hl": ["Mark"], "out": ["Out of range", "Out of range"], "inp": []}, {"cap": "<b>UNTIL Mark &gt;= 0 AND Mark &lt;= 100</b>. TRUE: the mark is valid, so stop.", "ps": [6], "py": [4, 5], "vars": [["Mark", 72]], "hl": [], "out": ["Out of range", "Out of range"], "cond": ["72 >= 0 AND 72 <= 100", true], "inp": []}, {"cap": "<b>OUTPUT \"Saved: \", Mark</b>. Notice the UNTIL condition is the <b>valid</b> condition: it says when to stop.", "ps": [7], "py": [6], "vars": [["Mark", 72]], "hl": [], "out": ["Out of range", "Out of range", "Saved: 72"], "note": "3 passes", "nc": "t3", "inp": []}] });
Lib.codePanel($("#cdA"), { pseudo: PS1, py: PY1 });
Lib.codePanel($("#cdB"), { pseudo: ["REPEAT", "    INPUT Mark", "UNTIL Mark >= 0 AND Mark <= 100"], py: ["while True:", "    mark = int(input())", "    if mark >= 0 and mark <= 100:", "        break"] });
Lib.codePanel($("#cdC"), { pseudo: PS3, py: PY3 });
Lib.codePanel($("#cdM"), { pseudo: ["REPEAT", '    OUTPUT "1 Play  2 Scores  3 Help  4 Quit"', "    INPUT Choice", "    IF Choice = 1", "      THEN", '        OUTPUT "Starting game"', "    ENDIF", "UNTIL Choice = 4", 'OUTPUT "Goodbye"'],
  py: ["while True:", '    print("1 Play  2 Scores  3 Help  4 Quit")', "    choice = int(input())", "    if choice == 1:", '        print("Starting game")', "    if choice == 4:", "        break", 'print("Goodbye")'] });
Lib.codePanel($("#cdP"), { pseudo: ["REPEAT", '    OUTPUT "Playing a round..."', '    OUTPUT "Play again? (Y/N)"', "    INPUT Answer", 'UNTIL Answer = "N"'], py: ["while True:", '    print("Playing a round...")', '    print("Play again? (Y/N)")', "    answer = input()", '    if answer == "N":', "        break"] });


/* ---------- Memorise ---------- */
recall($("#rc1"), { lines: ["[[1:REPEAT]]", "    [[2:INPUT]] [[3:Password]]", '[[1:UNTIL]] Password [[2:=]] [[3:"open"]]'] });
recall($("#rc2"), { lines: ["[[1:REPEAT]]", "    [[2:INPUT]] Mark", "[[1:UNTIL]] Mark [[3:>=]] 0 [[2:AND]] Mark [[3:<=]] 100"] });
recall($("#rc3"), { lines: ["Guesses ← [[2:0]]", "[[1:REPEAT]]", "    [[3:INPUT]] Guess", "    Guesses ← [[2:Guesses + 1]]", "[[1:UNTIL]] Guess [[2:=]] [[3:7]]", "[[3:OUTPUT]] Guesses"] });
const N4 = "    ";
Lib.order($("#o1"), { prompt: "Put the PIN loop in order.", items: ["Attempts ← 0", "REPEAT", N4 + "INPUT PIN", N4 + "Attempts ← Attempts + 1", "UNTIL PIN = 1234", "OUTPUT Attempts"], done: "Set up, REPEAT, body, UNTIL, then output." });
Lib.order($("#o2"), { prompt: "Put the validation with a message in order.", items: ["REPEAT", N4 + "INPUT Mark", N4 + "IF Mark < 0 OR Mark > 100", N4 + N4 + 'THEN OUTPUT "Out of range"', N4 + "ENDIF", "UNTIL Mark >= 0 AND Mark <= 100"], done: "The IF sits inside the loop, between REPEAT and UNTIL." });

/* ---------- Explore ---------- */
(() => {
  const once = () => { const r = []; let d; do { d = 1 + Math.floor(Math.random() * 6); r.push(d); } while (d !== 6 && r.length < 200); return r; };
  $("#d1").onclick = () => { const r = once(); $("#dchips").innerHTML = r.map((x) => `<span${x === 6 ? ' style="border-color:var(--good)"' : ""}>${x}</span>`).join("");
    $("#dvd").innerHTML = r.length === 1 ? "A six first time: <b>1 pass</b>. The body still had to run once to find out." : `<b>${r.length} passes</b>. The loop tested UNTIL Roll = 6 after every roll.`; };
  $("#d1000").onclick = () => { let s = 0, mx = 0, ones = 0; for (let i = 0; i < 1000; i++) { const n = once().length; s += n; mx = Math.max(mx, n); if (n === 1) ones++; }
    $("#dchips").innerHTML = ""; $("#dvd").innerHTML = `1000 runs: average <b>${(s / 1000).toFixed(1)}</b> passes, longest <b>${mx}</b>, and <b>${ones}</b> runs needed only 1 pass. No run had 0 passes: REPEAT always runs at least once.`; };
})();
(() => {
  const cp = Lib.codePanel($("#gcode"), { pseudo: ["Guesses ← 0", "REPEAT", "    INPUT Guess", "    Guesses ← Guesses + 1", "    IF Guess > Secret THEN OUTPUT \"Too high\" ENDIF", "    IF Guess < Secret THEN OUTPUT \"Too low\" ENDIF", "UNTIL Guess = Secret", 'OUTPUT "Got it in ", Guesses'],
    py: ["guesses = 0", "while True:", "    guess = int(input())", "    guesses = guesses + 1", '    if guess > secret: print("Too high")', '    if guess < secret: print("Too low")', "    if guess == secret: break", 'print("Got it in", guesses)'] });
  let secret, n, done; const log = $("#glog");
  const add = (h) => { log.innerHTML += h + "<br>"; log.scrollTop = log.scrollHeight; };
  const fresh = () => { secret = 1 + Math.floor(Math.random() * 50); n = 0; done = false; log.innerHTML = '<span class="dim">Guesses ← 0. REPEAT: into the body. INPUT Guess is waiting.</span><br>'; cp.hl([2], [2]); $("#gin").value = ""; };
  const go = () => { const v = $("#gin").value.trim(); if (done || v === "" || isNaN(+v)) return; const g = +v; $("#gin").value = ""; n++;
    const msg = g > secret ? '<span class="bad">Too high</span>' : g < secret ? '<span class="bad">Too low</span>' : "";
    add(`Pass ${n}: Guess ← <b>${g}</b>, Guesses ← ${n}${msg ? ". " + msg : ""}. UNTIL ${g} = Secret is <b class="${g === secret ? "good" : "bad"}">${g === secret ? "TRUE" : "FALSE"}</b>${g === secret ? "" : ": back to REPEAT"}.`);
    if (g === secret) { add(`<span class="good">OUTPUT "Got it in ${n}". The loop ran ${n} time${n > 1 ? "s" : ""}.</span>`); done = true; cp.hl([7], [7]); } else cp.hl([2], [2]); };
  $("#ggo").onclick = go; $("#gin").addEventListener("keydown", (e) => e.key === "Enter" && go()); $("#gnew").onclick = fresh; fresh();
})();
(() => {
  const cp = Lib.codePanel($("#ncode"), { pseudo: ["REPEAT", '    OUTPUT "1 Play  2 Scores  3 Help  4 Quit"', "    INPUT Choice", "UNTIL Choice = 4", 'OUTPUT "Goodbye"'], py: ["while True:", '    print("1 Play  2 Scores  3 Help  4 Quit")', "    choice = int(input())", "    if choice == 4:", "        break", 'print("Goodbye")'] });
  const N = { 1: "Play", 2: "Scores", 3: "Help", 4: "Quit" }; let p, done; const log = $("#nlog");
  const add = (h) => { log.innerHTML += h + "<br>"; log.scrollTop = log.scrollHeight; };
  const reset = () => { p = 1; done = false; log.innerHTML = '<span class="dim">Pass 1: OUTPUT the menu. INPUT Choice is waiting.</span><br>'; cp.hl([1, 2], [1, 2]); };
  $$("[data-c]").forEach((b) => (b.onclick = () => { if (done) return; const c = +b.dataset.c;
    add(`Pass ${p}: Choice ← <b>${c}</b> (${N[c]}). UNTIL ${c} = 4 is <b class="${c === 4 ? "good" : "bad"}">${c === 4 ? "TRUE" : "FALSE"}</b>.`);
    if (c === 4) { add(`<span class="good">OUTPUT "Goodbye". The menu was shown ${p} time${p > 1 ? "s" : ""}.</span>`); done = true; cp.hl([4], [5]); }
    else { p++; add(`<span class="dim">Pass ${p}: OUTPUT the menu again. INPUT Choice is waiting.</span>`); } }));
  $("#nre").onclick = reset; reset();
})();
Lib.slider($("#w1"), { id: "ws", label: "Starting value of Number ", min: 0, max: 6, value: 4, onInput: (n0) => {
  let w = [], r = [], n = n0; while (n < 3) { w.push(n); n++; }
  n = n0; do { r.push(n); n++; } while (!(n >= 3));
  $("#wn").textContent = w.length; $("#rn").textContent = r.length; $("#wo").textContent = w.join(" ") || "(nothing)"; $("#ro").textContent = r.join(" ");
  $("#wvd").innerHTML = n0 >= 3 ? `Start ${n0}: the WHILE test fails straight away, so <b>0 passes</b>. REPEAT runs the body <b>once</b> and outputs ${n0} before it tests.` : `Start ${n0}: both give ${w.length} pass${w.length > 1 ? "es" : ""}. They only differ when the stop condition is already met at the start.`; } });

/* ---------- Practise ---------- */
gaps($("#g1"), { prompt: "a) Keep asking for the password until it is \"open\".", lines: ["[[REPEAT]]", "    INPUT Password", '[[UNTIL]] Password [[=]] "open"'] });
gaps($("#g2"), { prompt: "b) Keep asking until the mark is from 0 to 100.", lines: ["REPEAT", "    INPUT Mark", "UNTIL Mark [[>=]] 0 [[AND]] Mark [[<=]] 100"] });
gaps($("#g3"), { prompt: "c) Count the rolls until a six.", lines: ["Rolls ← [[0]]", "REPEAT", "    Roll ← ROUND(RANDOM() * 5, 0) + 1", "    Rolls ← [[Rolls + 1|Rolls+1]]", "[[UNTIL]] Roll = [[6]]", "OUTPUT Rolls"] });
gaps($("#g4"), { prompt: "d) A menu that repeats until 3 (Quit) is chosen.", lines: ["REPEAT", '    OUTPUT "1 Play  2 Help  3 Quit"', "    INPUT [[Choice]]", "    IF Choice = 1", "      THEN", '        OUTPUT "Starting"', "    ENDIF", "UNTIL Choice [[=]] [[3]]"] });
gaps($("#g5"), { prompt: "e) Add numbers until the total is over 100.", lines: ["Total ← 0", "[[REPEAT]]", "    INPUT Num", "    Total ← [[Total + Num|Total+Num|Num + Total]]", "UNTIL Total [[>]] 100", "OUTPUT Total"] });
gaps($("#g6"), { prompt: "f) Keep asking until the answer is Y or N.", lines: ["REPEAT", '    OUTPUT "Play again? (Y/N)"', "    INPUT Answer", 'UNTIL Answer = "Y" [[OR]] Answer = [["N"|N]]'] });
const cq = (l) => `<span class="cq">${l.map(Lib.esc).join("\n")}</span>`;
Lib.calc($("#c1"), { qs: [
  { q: cq(["N ← 0", "REPEAT", "    N ← N + 3", "UNTIL N >= 10"]), a: 4, hint: "Test after each add.", sol: "3, 6, 9, 12. 12 >= 10 stops it: 4 passes." },
  { q: cq(["N ← 50", "REPEAT", "    N ← N + 1", "UNTIL N > 10"]), a: 1, hint: "The condition is already met. Does that matter?", sol: "The body runs once (N = 51), then 51 > 10 is TRUE: 1 pass." },
  { q: cq(["X ← 1", "REPEAT", "    X ← X * 2", "UNTIL X > 30"]), a: 5, hint: "2, 4, 8 ...", sol: "2, 4, 8, 16, 32: 5 passes." },
  { q: "REPEAT INPUT Num UNTIL Num > 4. The inputs are 3, 8, 5. How many passes?", a: 2, hint: "Stop at the first input above 4.", sol: "3 (FALSE), 8 (TRUE): 2 passes. 5 is never read." },
  { q: "The password loop gets \"open\" as the first input. How many passes?", a: 1, hint: "Where is the test?", sol: "1. The body runs, then the test is TRUE." },
  { q: cq(["N ← 100", "REPEAT", "    N ← N DIV 10", "UNTIL N = 0"]), a: 3, hint: "100 → 10 → ...", sol: "10, 1, 0: 3 passes." }] });
Lib.calc($("#c2"), { qs: [
  { q: cq(["N ← 1", "REPEAT", "    OUTPUT N", "    N ← N + 2", "UNTIL N > 7"]), t: ["1357", "1,3,5,7"], ph: "output", hint: "Output, add 2, test.", sol: "1 3 5 7. N becomes 9, then 9 > 7 stops it." },
  { q: cq(["N ← 10", "REPEAT", "    OUTPUT N", "    N ← N + 1", "UNTIL N > 5"]), t: ["10"], ph: "output", hint: "The body runs before the test.", sol: "10. Once, then 11 > 5 is TRUE." },
  { q: cq(["Total ← 0", "N ← 0", "REPEAT", "    N ← N + 1", "    Total ← Total + N", "UNTIL Total > 10", "OUTPUT N, Total"]), t: ["515", "5,15"], ph: "output", hint: "Total: 1, 3, 6, 10, ...", sol: "10 is not > 10, so one more: N 5, Total 15." },
  { q: cq(["X ← 2", "REPEAT", "    X ← X * X", "UNTIL X > 100", "OUTPUT X"]), a: 256, hint: "Square each time.", sol: "4, 16, 256." },
  { q: cq(["Count ← 5", "REPEAT", "    OUTPUT Count", "    Count ← Count - 2", "UNTIL Count < 0"]), t: ["531", "5,3,1"], ph: "output", hint: "Count goes 5, 3, 1, -1.", sol: "5 3 1" },
  { q: cq(["A ← 1", "B ← 1", "REPEAT", "    C ← A + B", "    A ← B", "    B ← C", "UNTIL C > 10", "OUTPUT C"]), a: 13, hint: "C: 2, 3, 5, 8 ...", sol: "2, 3, 5, 8, 13. 13 > 10 stops it." }] });
ttab($("#tt1"), { prompt: "a) The inputs are 4, 9, 6.", code: ["Total ← 0", "REPEAT", "    INPUT Num", "    Total ← Total + Num", "UNTIL Total >= 15", "OUTPUT Total"], cols: ["Num", "Total", "OUTPUT"],
  rows: [["", "=0", ""], ["4", "4", ""], ["9", "13", ""], ["6", "19", ""], ["", "", "19"]], done: "19 >= 15, so the loop stops after 3 passes." });
ttab($("#tt2"), { prompt: "b) Secret is 12. The inputs are 20, 5, 12.", code: ["Count ← 0", "REPEAT", "    INPUT Guess", "    Count ← Count + 1", "    IF Guess <> 12", "      THEN", '        OUTPUT "Wrong"', "    ENDIF", "UNTIL Guess = 12", "OUTPUT Count"], cols: ["Guess", "Count", "OUTPUT"],
  rows: [["", "=0", ""], ["20", "1", "Wrong"], ["5", "2", "Wrong"], ["12", "3", ""], ["", "", "3"]], done: "Count is the number of passes." });
Lib.quiz($("#qz1"), { qs: [
  { q: "What is wrong?" + cq(["REPEAT", "    INPUT Mark", "UNTIL Mark >= 0", "ENDREPEAT"]), opts: ["There is no ENDREPEAT: UNTIL ends the loop", "UNTIL should be WHILE", "It needs DO", "Nothing"], a: 0, why: "REPEAT ... UNTIL has only two keywords." },
  { q: "This should keep asking until the password is right. What is wrong?" + cq(["REPEAT", "    INPUT Password", 'UNTIL Password <> "open"']), opts: ["<> should be =", "It needs INPUT before REPEAT", "UNTIL should be at the top", "Nothing"], a: 0, why: "UNTIL is the stop condition: stop when it IS \"open\"." },
  { q: "Why does this accept any mark?" + cq(["REPEAT", "    INPUT Mark", "UNTIL Mark >= 0 OR Mark <= 100"]), opts: ["OR should be AND: every number is >= 0 or <= 100", ">= should be >", "It needs an IF", "REPEAT cannot validate"], a: 0, why: "A valid mark must meet both parts, so AND." },
  { q: "What is wrong?" + cq(["REPEAT", "    INPUT Guess", "    Count ← Count + 1", "UNTIL Guess = 7"]), opts: ["Count has no start value: add Count ← 0 before REPEAT", "Count should go after UNTIL", "Guess needs a start value", "Nothing"], a: 0, why: "A counter must be set to 0 before the loop." },
  { q: "Why does this never reach 50 for most inputs?" + cq(["REPEAT", "    Total ← 0", "    INPUT Num", "    Total ← Total + Num", "UNTIL Total > 50"]), opts: ["Total ← 0 is inside the loop, so it resets every pass", "UNTIL should be >= 50", "INPUT should be before REPEAT", "Nothing"], a: 0, why: "Set totals before the loop." },
  { q: "Why does this never stop?" + cq(["N ← 1", "REPEAT", "    OUTPUT N", "    N ← N + 2", "UNTIL N = 10"]), opts: ["N is always odd, so it is never equal to 10", "OUTPUT must come after N ← N + 2", "N should start at 0", "REPEAT loops cannot count"], a: 0, why: "Use UNTIL N >= 10 so jumping past still stops it." }] });
Lib.match($("#mt1"), { prompt: "Match each WHILE condition to the UNTIL condition that does the same job.", pairs: [["WHILE Num <> -1", "UNTIL Num = -1"], ["WHILE Lives > 0", "UNTIL Lives <= 0"], ["WHILE Total < 100", "UNTIL Total >= 100"], ["WHILE Guess <> Secret", "UNTIL Guess = Secret"], ["WHILE Age < 0 OR Age > 120", "UNTIL Age >= 0 AND Age <= 120"]], done: "Reverse each part, and swap OR for AND." });
Lib.classify($("#cl1"), { prompt: "WHILE or REPEAT?", buckets: [{ label: "REPEAT (at least once)" }, { label: "WHILE (maybe 0 times)" }], items: [
  { text: "Show a menu, until the user picks Quit", b: 0 }, { text: "Ask for a PIN until it is correct", b: 0 }, { text: "Roll a dice until you get a 6", b: 0 }, { text: "Ask \"Play again?\" until the answer is Y or N", b: 0 }, { text: "Keep guessing until the number is found", b: 0 },
  { text: "Serve customers while the queue is not empty", b: 1 }, { text: "Add numbers until -1, which could be the first value", b: 1 }, { text: "Heat the room while it is below 20°C", b: 1 }, { text: "Keep the game running while Lives > 0", b: 1 }, { text: "Re-ask for an age that was already input before the loop", b: 1 }],
  done: "Must happen at least once: REPEAT. Might not be needed at all: WHILE." });
Lib.cards($("#fc1"), { cards: [
  ["Post-condition loop", "A loop that tests its condition after the body: REPEAT ... UNTIL. It always runs at least once."],
  ["REPEAT", "Marks the start of the loop. No condition is tested here."],
  ["UNTIL", "Ends the loop and holds the stop condition. The loop ends when it is TRUE."],
  ["Stop condition", "The condition after UNTIL. FALSE means go round again; TRUE means stop."],
  ["At least once", "The body of a REPEAT loop always runs once before any test."],
  ["Reversing a condition", "Turning a WHILE (keep going) condition into an UNTIL (stop) condition: < becomes >=, = becomes <>, OR becomes AND."],
  ["Validation", "Checking that input is sensible, and asking again until it is."],
  ["while True / break", "How Python writes a loop that tests at the end, because it has no REPEAT."]] });

