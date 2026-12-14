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
Lib.codePanel($("#ex1"), { pseudo: ["Highest ← 0", "FOR Student ← 1 TO 5", "    INPUT Mark", "    IF Mark > Highest", "      THEN", "        Highest ← Mark", "    ENDIF", "NEXT Student", "OUTPUT Highest"], py: ["highest = 0", "for student in range(5):", "    mark = int(input())", "    if mark > highest:", "        highest = mark", "print(highest)"] });
Lib.codePanel($("#ex2"), { pseudo: ["Best ← 0", "FOR Turn ← 1 TO 4", "    INPUT Jump", "    IF Jump > Best", "      THEN", "        Best ← Jump", "    ENDIF", "NEXT Turn", "OUTPUT Best"], py: ["best = 0", "for turn in range(4):", "    jump = float(input())", "    if jump > best:", "        best = jump", "print(best)"] });
Lib.codePanel($("#ex3"), { pseudo: ["Lowest ← 100", "FOR Student ← 1 TO 5", "    INPUT Mark", "    IF Mark < Lowest", "      THEN", "        Lowest ← Mark", "    ENDIF", "NEXT Student", "OUTPUT Lowest"], py: ["lowest = 100", "for student in range(5):", "    mark = int(input())", "    if mark < lowest:", "        lowest = mark", "print(lowest)"] });
Lib.codePanel($("#ex4"), { pseudo: ["Cheapest ← 1000000", "FOR Shop ← 1 TO 4", "    INPUT Price", "    IF Price < Cheapest", "      THEN", "        Cheapest ← Price", "    ENDIF", "NEXT Shop", "OUTPUT Cheapest"], py: ["cheapest = 1000000", "for shop in range(4):", "    price = int(input())", "    if price < cheapest:", "        cheapest = price", "print(cheapest)"] });
Lib.codePanel($("#ex5"), { pseudo: ["INPUT Temp", "Coldest ← Temp", "FOR Day ← 2 TO 5", "    INPUT Temp", "    IF Temp < Coldest", "      THEN", "        Coldest ← Temp", "    ENDIF", "NEXT Day", "OUTPUT Coldest"], py: ["temp = int(input())", "coldest = temp", "for day in range(2, 6):", "    temp = int(input())", "    if temp < coldest:", "        coldest = temp", "print(coldest)"] });
Lib.codePanel($("#ex6"), { pseudo: ["Total ← 0", "FOR Student ← 1 TO 5", "    INPUT Mark", "    Total ← Total + Mark", "NEXT Student", "Average ← Total / 5", "OUTPUT Average"], py: ["total = 0", "for student in range(5):", "    mark = int(input())", "    total = total + mark", "average = total / 5", "print(average)"] });
Lib.codePanel($("#ex7"), { pseudo: ["Total ← 0", "Count ← 0", "INPUT Time", "WHILE Time <> -1 DO", "    Total ← Total + Time", "    Count ← Count + 1", "    INPUT Time", "ENDWHILE", "OUTPUT Total / Count"], py: ["total = 0", "count = 0", "time = int(input())", "while time != -1:", "    total = total + time", "    count = count + 1", "    time = int(input())", "print(total / count)"] });
Lib.codePanel($("#ex8"), { pseudo: ["Highest ← 0", "Lowest ← 100", "Total ← 0", "FOR Student ← 1 TO 4", "    INPUT Mark", "    Total ← Total + Mark", "    IF Mark > Highest", "      THEN", "        Highest ← Mark", "    ENDIF", "    IF Mark < Lowest", "      THEN", "        Lowest ← Mark", "    ENDIF", "NEXT Student", "OUTPUT Highest, Lowest, Total / 4"], py: ["highest = 0", "lowest = 100", "total = 0", "for student in range(4):", "    mark = int(input())", "    total = total + mark", "    if mark > highest:", "        highest = mark", "    if mark < lowest:", "        lowest = mark", "print(highest, lowest, total / 4)"] });
Lib.codePanel($("#ex9"), { pseudo: ["Name ← [\"Ana\", \"Bo\", \"Cy\", \"Dee\"]", "Score ← [12, 31, 27, 8]", "Best ← Score[1]", "Winner ← Name[1]", "FOR Index ← 2 TO 4", "    IF Score[Index] > Best", "      THEN", "        Best ← Score[Index]", "        Winner ← Name[Index]", "    ENDIF", "NEXT Index", "OUTPUT Winner, Best"], py: ["name = [\"Ana\", \"Bo\", \"Cy\", \"Dee\"]", "score = [12, 31, 27, 8]", "best = score[0]", "winner = name[0]", "for index in range(1, 4):", "    if score[index] > best:", "        best = score[index]", "        winner = name[index]", "print(winner, best)"] });
tr($("#a1"), { label: "Maximum animation", title: "Finding the highest", pseudo: ["Highest ← 0", "FOR Student ← 1 TO 5", "    INPUT Mark", "    IF Mark > Highest", "      THEN", "        Highest ← Mark", "    ENDIF", "NEXT Student", "OUTPUT Highest"], py: ["highest = 0", "for student in range(5):", "    mark = int(input())", "    if mark > highest:", "        highest = mark", "print(highest)"], frames: [{"cap": "<b>Highest starts at 0</b>.", "ps": [0], "py": [0], "vars": [["Highest", 0], ["Mark", null]], "hl": ["Highest"], "out": [], "inp": [62, 48, 90, 33, 75]}, {"cap": "<b>INPUT Mark</b> reads 62.", "ps": [2], "py": [2], "vars": [["Highest", 0], ["Mark", 62]], "hl": ["Mark"], "out": [], "inp": [48, 90, 33, 75]}, {"cap": "Is 62 > 0?", "ps": [3], "py": [3], "vars": [["Highest", 0], ["Mark", 62]], "hl": [], "out": [], "inp": [48, 90, 33, 75], "cond": ["62 > 0", true]}, {"cap": "Yes: <b>Highest ← 62</b>.", "ps": [5], "py": [4], "vars": [["Highest", 62], ["Mark", 62]], "hl": ["Highest"], "out": [], "inp": [48, 90, 33, 75]}, {"cap": "<b>INPUT Mark</b> reads 48.", "ps": [2], "py": [2], "vars": [["Highest", 62], ["Mark", 48]], "hl": ["Mark"], "out": [], "inp": [90, 33, 75]}, {"cap": "Is 48 > 62?", "ps": [3], "py": [3], "vars": [["Highest", 62], ["Mark", 48]], "hl": [], "out": [], "inp": [90, 33, 75], "cond": ["48 > 62", false]}, {"cap": "<b>INPUT Mark</b> reads 90.", "ps": [2], "py": [2], "vars": [["Highest", 62], ["Mark", 90]], "hl": ["Mark"], "out": [], "inp": [33, 75]}, {"cap": "Is 90 > 62?", "ps": [3], "py": [3], "vars": [["Highest", 62], ["Mark", 90]], "hl": [], "out": [], "inp": [33, 75], "cond": ["90 > 62", true]}, {"cap": "Yes: <b>Highest ← 90</b>.", "ps": [5], "py": [4], "vars": [["Highest", 90], ["Mark", 90]], "hl": ["Highest"], "out": [], "inp": [33, 75]}, {"cap": "<b>INPUT Mark</b> reads 33.", "ps": [2], "py": [2], "vars": [["Highest", 90], ["Mark", 33]], "hl": ["Mark"], "out": [], "inp": [75]}, {"cap": "Is 33 > 90?", "ps": [3], "py": [3], "vars": [["Highest", 90], ["Mark", 33]], "hl": [], "out": [], "inp": [75], "cond": ["33 > 90", false]}, {"cap": "<b>INPUT Mark</b> reads 75.", "ps": [2], "py": [2], "vars": [["Highest", 90], ["Mark", 75]], "hl": ["Mark"], "out": [], "inp": []}, {"cap": "Is 75 > 90?", "ps": [3], "py": [3], "vars": [["Highest", 90], ["Mark", 75]], "hl": [], "out": [], "inp": [], "cond": ["75 > 90", false]}, {"cap": "<b>OUTPUT Highest</b> shows 90.", "ps": [8], "py": [5], "vars": [["Highest", 90], ["Mark", 75]], "hl": [], "out": ["90"], "inp": []}] });
tr($("#a2"), { label: "Minimum animation", title: "Finding the lowest", pseudo: ["Lowest ← 100", "FOR Student ← 1 TO 5", "    INPUT Mark", "    IF Mark < Lowest", "      THEN", "        Lowest ← Mark", "    ENDIF", "NEXT Student", "OUTPUT Lowest"], py: ["lowest = 100", "for student in range(5):", "    mark = int(input())", "    if mark < lowest:", "        lowest = mark", "print(lowest)"], frames: [{"cap": "<b>Lowest starts at 100</b>.", "ps": [0], "py": [0], "vars": [["Lowest", 100], ["Mark", null]], "hl": ["Lowest"], "out": [], "inp": [62, 48, 90, 33, 75]}, {"cap": "<b>INPUT Mark</b> reads 62.", "ps": [2], "py": [2], "vars": [["Lowest", 100], ["Mark", 62]], "hl": ["Mark"], "out": [], "inp": [48, 90, 33, 75]}, {"cap": "Is 62 < 100?", "ps": [3], "py": [3], "vars": [["Lowest", 100], ["Mark", 62]], "hl": [], "out": [], "inp": [48, 90, 33, 75], "cond": ["62 < 100", true]}, {"cap": "Yes: <b>Lowest ← 62</b>.", "ps": [5], "py": [4], "vars": [["Lowest", 62], ["Mark", 62]], "hl": ["Lowest"], "out": [], "inp": [48, 90, 33, 75]}, {"cap": "<b>INPUT Mark</b> reads 48.", "ps": [2], "py": [2], "vars": [["Lowest", 62], ["Mark", 48]], "hl": ["Mark"], "out": [], "inp": [90, 33, 75]}, {"cap": "Is 48 < 62?", "ps": [3], "py": [3], "vars": [["Lowest", 62], ["Mark", 48]], "hl": [], "out": [], "inp": [90, 33, 75], "cond": ["48 < 62", true]}, {"cap": "Yes: <b>Lowest ← 48</b>.", "ps": [5], "py": [4], "vars": [["Lowest", 48], ["Mark", 48]], "hl": ["Lowest"], "out": [], "inp": [90, 33, 75]}, {"cap": "<b>INPUT Mark</b> reads 90.", "ps": [2], "py": [2], "vars": [["Lowest", 48], ["Mark", 90]], "hl": ["Mark"], "out": [], "inp": [33, 75]}, {"cap": "Is 90 < 48?", "ps": [3], "py": [3], "vars": [["Lowest", 48], ["Mark", 90]], "hl": [], "out": [], "inp": [33, 75], "cond": ["90 < 48", false]}, {"cap": "<b>INPUT Mark</b> reads 33.", "ps": [2], "py": [2], "vars": [["Lowest", 48], ["Mark", 33]], "hl": ["Mark"], "out": [], "inp": [75]}, {"cap": "Is 33 < 48?", "ps": [3], "py": [3], "vars": [["Lowest", 48], ["Mark", 33]], "hl": [], "out": [], "inp": [75], "cond": ["33 < 48", true]}, {"cap": "Yes: <b>Lowest ← 33</b>.", "ps": [5], "py": [4], "vars": [["Lowest", 33], ["Mark", 33]], "hl": ["Lowest"], "out": [], "inp": [75]}, {"cap": "<b>INPUT Mark</b> reads 75.", "ps": [2], "py": [2], "vars": [["Lowest", 33], ["Mark", 75]], "hl": ["Mark"], "out": [], "inp": []}, {"cap": "Is 75 < 33?", "ps": [3], "py": [3], "vars": [["Lowest", 33], ["Mark", 75]], "hl": [], "out": [], "inp": [], "cond": ["75 < 33", false]}, {"cap": "<b>OUTPUT Lowest</b> shows 33.", "ps": [8], "py": [5], "vars": [["Lowest", 33], ["Mark", 75]], "hl": [], "out": ["33"], "inp": []}] });
tr($("#a3"), { label: "Average animation", title: "Average of 4 marks", pseudo: ["Total ← 0", "FOR Student ← 1 TO 4", "    INPUT Mark", "    Total ← Total + Mark", "NEXT Student", "Average ← Total / 4", "OUTPUT Average"], py: ["total = 0", "for student in range(4):", "    mark = int(input())", "    total = total + mark", "average = total / 4", "print(average)"], frames: [{"cap": "<b>Total starts at 0</b>.", "ps": [0], "py": [0], "vars": [["Total", 0], ["Mark", null], ["Average", null]], "hl": ["Total"], "out": [], "inp": [6, 9, 3, 10]}, {"cap": "Read 6 and add it. Total = <b>6</b>.", "ps": [2, 3], "py": [2, 3], "vars": [["Total", 6], ["Mark", 6], ["Average", null]], "hl": ["Total"], "out": [], "inp": [9, 3, 10]}, {"cap": "Read 9 and add it. Total = <b>15</b>.", "ps": [2, 3], "py": [2, 3], "vars": [["Total", 15], ["Mark", 9], ["Average", null]], "hl": ["Total"], "out": [], "inp": [3, 10]}, {"cap": "Read 3 and add it. Total = <b>18</b>.", "ps": [2, 3], "py": [2, 3], "vars": [["Total", 18], ["Mark", 3], ["Average", null]], "hl": ["Total"], "out": [], "inp": [10]}, {"cap": "Read 10 and add it. Total = <b>28</b>.", "ps": [2, 3], "py": [2, 3], "vars": [["Total", 28], ["Mark", 10], ["Average", null]], "hl": ["Total"], "out": [], "inp": []}, {"cap": "After the loop: <b>28 / 4 = 7.0</b>.", "ps": [5], "py": [4], "vars": [["Total", 28], ["Mark", 10], ["Average", 7.0]], "hl": ["Average"], "out": [], "inp": []}, {"cap": "Output the average.", "ps": [6], "py": [5], "vars": [["Total", 28], ["Mark", 10], ["Average", 7.0]], "hl": [], "out": ["7.0"], "inp": []}] });

recall($("#rc1"), { prompt: "Maximum", lines: ["[[2:Highest]] ← [[1:0]]", "[[3:FOR]] Count ← 1 [[3:TO]] 10", "    INPUT Value", "    [[2:IF]] Value [[1:>]] Highest", "      THEN", "        [[2:Highest]] ← [[2:Value]]", "    [[3:ENDIF]]", "NEXT Count", "[[3:OUTPUT]] Highest"] });
recall($("#rc2"), { prompt: "Minimum (values 0 to 100)", lines: ["[[2:Lowest]] ← [[1:100]]", "FOR Count ← 1 TO 10", "    INPUT Value", "    [[2:IF]] Value [[1:<]] Lowest", "      THEN", "        [[2:Lowest]] ← [[2:Value]]", "    [[3:ENDIF]]", "NEXT Count", "OUTPUT Lowest"] });
recall($("#rc3"), { prompt: "Average", lines: ["[[2:Total]] ← [[1:0]]", "FOR Count ← 1 TO 10", "    INPUT Value", "    Total ← [[2:Total]] + [[2:Value]]", "NEXT Count", "OUTPUT [[1:Total]] [[1:/]] [[2:10]]"] });
(() => { const go = () => { const a = nums($("#li").value); if (!a.length) { $("#lt").innerHTML = ""; return; } let h = a[0], l = a[0], t = 0; $("#lt").innerHTML = `<div class="tw"><table class="t"><tr><th>Value</th><th>Highest</th><th>Lowest</th><th>Total</th></tr>${a.map((n) => { const nh = n > h, nl = n < l; if (nh) h = n; if (nl) l = n; t += n; return `<tr><td>${n}</td><td>${h}${nh ? " ↑ new" : ""}</td><td>${l}${nl ? " ↓ new" : ""}</td><td>${t}</td></tr>`; }).join("")}</table></div><p><b>Average</b> = ${t} / ${a.length} = <b>${Lib.fmtN(t / a.length, 2)}</b></p>`; }; $("#li").oninput = go; go(); })();
gaps($("#g1"), { prompt: "a) Fastest race time (the smallest number).", lines: ["Fastest ← [[1000]]", "FOR Runner ← 1 TO 8", "    INPUT Time", "    IF Time [[<]] Fastest", "      THEN", "        Fastest ← [[Time]]", "    ENDIF", "NEXT Runner", "OUTPUT [[Fastest]]"] });
gaps($("#g2"), { prompt: "b) Average of 20 ages.", lines: ["Total ← [[0]]", "FOR Person ← 1 TO [[20]]", "    INPUT Age", "    Total ← [[Total]] + [[Age]]", "NEXT Person", "Average ← Total / [[20]]", "OUTPUT Average"] });
Lib.calc($("#c1"), { qs: [
  { q: "Maximum of 4, 19, 7, 12", a: 19, sol: "19." },
  { q: "Minimum of 4, 19, 7, 12", a: 4, sol: "4." },
  { q: "Average of 4, 19, 7, 10", a: 10, sol: "40 ÷ 4 = 10." },
  { q: "Lowest ← 0 is used by mistake for the marks 45, 60, 72. What is output?", a: 0, sol: "No mark is below 0." },
  { q: "Highest ← 0 is used for the temperatures -8, -3, -5. What is output?", a: 0, sol: "No value beats 0. Start with the first value instead." }] });
ttab($("#tt1"), { prompt: "Inputs: 7, 3, 11, 9. Only fill a cell when the value changes.", code: ["Highest ← 0", "Lowest ← 100", "FOR Count ← 1 TO 4", "    INPUT Num", "    IF Num > Highest", "      THEN", "        Highest ← Num", "    ENDIF", "    IF Num < Lowest", "      THEN", "        Lowest ← Num", "    ENDIF", "NEXT Count", "OUTPUT Highest, Lowest"], cols: ["Num", "Highest", "Lowest", "OUTPUT"],
  rows: [["", "=0", "=100", ""], ["7", "7", "7", ""], ["3", "", "3", ""], ["11", "11", "", ""], ["9", "", "", ""], ["", "", "", "11 3|11, 3"]], done: "9 changes neither." });
Lib.quiz($("#qz1"), { qs: [
  { q: "IF Mark < Highest THEN Highest ← Mark. What is wrong?", opts: ["< should be >", "Highest ← Mark is backwards", "Nothing", "It needs ELSE"], a: 0, why: "A maximum needs a bigger value to replace it." },
  { q: "IF Price < Cheapest THEN Price ← Cheapest. What is wrong?", opts: ["It should be Cheapest ← Price", "< should be >", "Nothing", "Cheapest should be 0"], a: 0, why: "Store the new price in Cheapest." },
  { q: "Average ← Total / 10 is inside the loop. The result is…", opts: ["Worked out again every pass, and only needed once at the end", "Impossible", "Always 0", "The maximum"], a: 0, why: "Put it after NEXT." }] });
Lib.cards($("#fc1"), { cards: [["Maximum", "The largest value."], ["Minimum", "The smallest value."], ["Average", "The total divided by the number of values."], ["Initial value", "The value a variable has before the loop starts."]] });

