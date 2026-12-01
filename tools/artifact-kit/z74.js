const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
const QX = (q) => 80 + 6 * q, PY = (p) => 360 - 2.7 * p;
function seg(m, c) { // clip P = mQ + c to 0<=Q<=100, 0<=P<=120
  let lo = 0, hi = 100;
  if (m !== 0) { const a = (0 - c) / m, z = (120 - c) / m; lo = Math.max(lo, Math.min(a, z)); hi = Math.min(hi, Math.max(a, z)); }
  return [lo, m * lo + c, hi, m * hi + c];
}
function curve(m, c, cls, label, o = {}) {
  const [q1, p1, q2, p2] = seg(m, c);
  if (q2 <= q1) return "";
  let s = SV.line(QX(q1), PY(p1), QX(q2), PY(p2), cls, o.attrs);
  if (label) { const a = { "text-anchor": "start" }; if (o.attrs && o.attrs.opacity !== undefined) a.opacity = o.attrs.opacity; s += SV.text(QX(q2) + (o.dx ?? 6), PY(p2) + (o.dy ?? 4), label, "lbl bd " + (o.t || "t1"), a); }
  return s;
}
function axes(yl = "Price", xl = "Quantity") {
  return SV.line(QX(0), PY(120), QX(0), PY(0)) + SV.line(QX(0), PY(0), QX(104), PY(0)) +
    SV.text(QX(0) + 6, PY(120) + 6, yl, "sm") + SV.text(QX(104), PY(0) + 22, xl, "sm", { "text-anchor": "end" });
}
const hline = (p, c = "gr", x2 = 100) => SV.line(QX(0), PY(p), QX(x2), PY(p), c);
const vline = (q, p, c = "gr") => SV.line(QX(q), PY(p), QX(q), PY(0), c);
const ylab = (p, t, c = "sm") => SV.text(QX(0) - 8, PY(p) + 4, t, c, { "text-anchor": "end" });
const xlab = (q, t, c = "sm") => SV.text(QX(q), PY(0) + 18, t, c, { "text-anchor": "middle" });
const money = (v, d = 1) => Lib.fmtN(v, d);
const halo = "paint-order:stroke;stroke:var(--surface);stroke-width:4px";
const asP = (y) => (y <= 60 ? 30 + 0.4 * y : 54 + 2.2 * (y - 60));
function solveAD(sh) {
  const c = 90 + 0.8 * sh; let y = (c - 30) / 1.2;
  if (y > 60) y = (c + 78) / 3;
  return [y, asP(y), c];
}
function adLine(c, cls, label, o = {}) {
  const lo = Math.max(0, (c - 108) / 0.8), hi = Math.min(100, (c - 8) / 0.8);
  let r = SV.line(QX(lo), PY(c - 0.8 * lo), QX(hi), PY(c - 0.8 * hi), cls, o.attrs);
  if (label) r += SV.text(QX(hi) + 6, PY(c - 0.8 * hi) + (o.dy ?? 4), label, "lbl bd " + (o.t || "t1"), o.attrs && o.attrs.opacity !== undefined ? { opacity: o.attrs.opacity } : {});
  return r;
}
function adChart(s) {
  const sh = s.sh, [y1, p1, c] = solveAD(sh), moved = Math.abs(sh) >= 1;
  let o = axes("Price level", "Real GDP");
  o += SV.path(ptsPath([[QX(0), PY(30)], [QX(60), PY(54)], [QX(87.7), PY(115)]]), "c3") + SV.text(QX(87.7) + 6, PY(115) + 4, "AS", "lbl bd t3");
  o += adLine(90, "c1", "AD", { t: "t1", attrs: { opacity: moved ? 0.4 : 1 } });
  if (moved) o += adLine(c, sh > 0 ? "c2" : "c4", sh > 0 ? "AD₁" : "AD₂", { t: sh > 0 ? "t2" : "t4" });
  o += hline(50) + vline(50, 50) + ylab(50, "P") + xlab(50, "Y") + SV.circle(QX(50), PY(50), 6, "dot1", { opacity: moved ? 0.45 : 1 });
  if (moved) o += hline(p1, "gr", y1) + vline(y1, p1) + SV.circle(QX(y1), PY(p1), 6, sh > 0 ? "dot2" : "dot4") + ylab(p1, "P₁", "sm bd") + xlab(y1, "Y₁", "sm bd");
  return o;
}

function solve2(sh, a) {
  const c = 90 + 0.8 * sh; let y = (c - 30 + 0.4 * a) / 1.2;
  if (y - a > 60) y = (c + 78 + 2.2 * a) / 3;
  return [y, c - 0.8 * y, c];
}
function adasChart(s) {
  const sh = s.sh, a = s.a, [y1, p1, c] = solve2(sh, a), movedAD = Math.abs(sh) >= 1, movedAS = Math.abs(a) >= 1;
  const pts = (x) => [[QX(Math.max(0, x)), PY(x < 0 ? 30 - 0.4 * x : 30)], [QX(60 + x), PY(54)], [QX(87.7 + x), PY(115)]];
  let o = axes("Price level", "Real GDP");
  if (movedAS) o += SV.path(ptsPath(pts(0)), "c3", { opacity: 0.4 });
  o += SV.path(ptsPath(pts(a)), "c3") + SV.text(QX(87.7 + a) + 6, PY(115) + 4, movedAS ? "AS₁" : "AS", "lbl bd t3");
  o += adLine(90, "c1", "AD", { t: "t1", attrs: { opacity: movedAD ? 0.4 : 1 } });
  if (movedAD) o += adLine(c, "c2", "AD₁", { t: "t2" });
  o += hline(50) + vline(50, 50) + ylab(50, "P") + xlab(50, "Y") + SV.circle(QX(50), PY(50), 6, "dot1", { opacity: movedAD || movedAS ? 0.45 : 1 });
  if (movedAD || movedAS) o += hline(p1, "gr", y1) + vline(y1, p1) + SV.circle(QX(y1), PY(p1), 6, "dot2") + ylab(p1, "P₁", "sm bd") + xlab(y1, "Y₁", "sm bd");
  return o;
}
const mkChain = (list, col) => (s) => {
  const bh = 46, gap = 14, x = 110, w = 540; let o = "";
  list.forEach((t, i) => {
    const v = clamp(s.n - i, 0, 1); if (v <= 0) return;
    const y = 14 + i * (bh + gap);
    let g = SV.rect(x, y, w, bh, "", { rx: 8, style: `fill:var(${col});fill-opacity:0.16;stroke:var(${col});stroke-width:2` });
    g += SV.circle(x - 28, y + bh / 2, 15, "dot1", { style: `fill:var(${col})` }) + SV.text(x - 28, y + bh / 2 + 5, i + 1, "lbl bd", { "text-anchor": "middle", style: "fill:var(--surface);font-size:14px" });
    g += SV.text(x + w / 2, y + bh / 2 + 5, t, "lbl bd", { "text-anchor": "middle", style: "font-size:14px" });
    if (i < list.length - 1) g += SV.line(x + w / 2, y + bh + 1, x + w / 2, y + bh + gap - 3, "ax", { style: "stroke-width:2" }) + SV.arrowHead(x + w / 2, y + bh + gap, "d", "dot1");
    o += `<g opacity="${v}">${g}</g>`;
  });
  return o;
};
const chainSteps = (caps) => caps.map((c, i) => ({ cap: c, s: { n: i + 1 } }));
function button_table(btnId, outId, data, cols, fn) {
  const show = (i) => {
    $("#" + btnId).innerHTML = data.map((q, j) => `<button class="b${j === i ? " pri" : ""}" data-j="${j}">${q.n}</button>`).join("");
    $$("#" + btnId + " .b").forEach((b) => (b.onclick = () => show(+b.dataset.j)));
    $("#" + outId).innerHTML = fn(data[i]);
  };
  show(0);
}
Lib.stepper($("#st0"), { w: 760, h: 380, label: "Choosing your three Section B questions", base: { n: 0 }, draw: mkChain(["Read all four questions, every part", "Start by looking at parts (c) and (d): 14 marks", "Rule out the one with your weakest topic", "Pick your strongest to answer first", "Note the time to finish each"], "--accent"), steps: chainSteps(["Read all four questions, every part", "Start by looking at parts (c) and (d): 14 marks", "Rule out the one with your weakest topic", "Pick your strongest to answer first", "Note the time to finish each"]) });
Lib.stepper($("#st1"), { w: 760, h: 380, label: "A level 3 part (d)", base: { n: 0 }, draw: mkChain(["Define or set up the issue briefly", "Why it may: a developed chain using the context", "A second point on the same side", "Why it may not: developed chains", "Judge: what the outcome depends on"], "--good"), steps: chainSteps(["Define or set up the issue briefly", "Why it may: a developed chain using the context", "A second point on the same side", "Why it may not: developed chains", "Judge: what the outcome depends on"]) });
Lib.stepper($("#st2"), { w: 760, h: 380, label: "A 4-mark diagram", base: { n: 0 }, draw: mkChain(["Label price and quantity axes", "Draw and label D1 and S1", "Shift the correct curve and label it", "Show P1, Q1 and P2, Q2", "Do not spend time writing an explanation"], "--warn"), steps: chainSteps(["Label price and quantity axes", "Draw and label D1 and S1", "Shift the correct curve and label it", "Show P1, Q1 and P2, Q2", "Do not spend time writing an explanation"]) });
function labA() {
  const ids = ["a0","a1"]; if (!ids.every((i) => $('#' + i))) return;
  const v = ids.map((i) => +$('#' + i).value);
  const R = (function(v) {const w = 120 - v[1], per = w / 80, t = per * v[0]; return { r: [t.toFixed(1) + ' min', per.toFixed(2), w + ' min'], t: 'A ' + v[0] + '-mark part deserves about ' + t.toFixed(1) + ' minutes. A whole 20-mark question gets about ' + (per * 20).toFixed(0) + ' minutes.', bars: [['This part', t, '--accent', t.toFixed(1)], ['One question', per * 20, '--good', (per * 20).toFixed(0)], ['Reading and checking', v[1], '--warn']] };})(v);
  $('#ar0').textContent = R.r[0]; $('#ar1').textContent = R.r[1]; $('#ar2').textContent = R.r[2]; $('#avv').textContent = R.t;
  if (R.svg) { $('#labA').innerHTML = R.svg; return; }
  const base = 270; let o = SV.line(60, base, 700, base); const mx = Math.max(1, ...R.bars.map((b) => Math.abs(b[1]))), k = 190 / mx, w = Math.min(120, 560 / R.bars.length - 20);
  R.bars.forEach((b, i) => { const x = 90 + i * (w + 24), h = Math.abs(b[1]) * k, y = b[1] >= 0 ? base - h : base; o += SV.rect(x, y, w, Math.max(h, 2), '', { style: 'fill:var(' + b[2] + ')', opacity: 0.85 }) + SV.text(x + w / 2, b[1] >= 0 ? y - 8 : y + h + 16, b[3] || b[1], 'lbl bd', { 'text-anchor': 'middle' }) + SV.text(x + w / 2, base + 24, b[0], 'sm', { 'text-anchor': 'middle', style: 'font-size:11px' }); });
  $('#labA').innerHTML = o;
}
Lib.slider($("#ga0"), { id: "a0", label: "Marks for the part", min: 1, max: 20, step: 1, value: 8, fmt: (v) => v, onInput: labA });
Lib.slider($("#ga1"), { id: "a1", label: "Minutes for reading and checking", min: 0, max: 20, step: 5, value: 10, fmt: (v) => v + ' min', onInput: labA });
const L2 = [{"n": "Identify two (2)", "a": "A long paragraph about one item", "b": "Two items, one line each, in the first answers you give"}, {"n": "Explain two (4)", "a": "Two reasons with nothing added", "b": "Reason, then 'so' or 'because' and its effect, twice"}, {"n": "Draw (4)", "a": "Curves with no labels", "b": "Labelled axes, curves, shift and both equilibria"}, {"n": "Relationship (4)", "a": "Copies the table figures", "b": "States the expected link, quotes evidence, explains it and notes an exception"}, {"n": "Analyse (6)", "a": "A list of effects", "b": "A chain of linked steps for each point"}, {"n": "Discuss (8)", "a": "Only one side, ending in an opinion", "b": "Two developed sides and what the answer depends on"}];
button_table("lbBtns", "lbOut", L2, 0, (p) => `<div class="tw"><table class="t"><tr><th>Weak</th><th>Stronger</th></tr><tr><td><b>${p.a}</b></td><td>${p.b}</td></tr></table></div>`);
Lib.classify($("#cl1"), { prompt: "Which <b>level</b> would each part (d) answer most likely reach?", buckets: [{"label": "Level 1"}, {"label": "Level 2"}, {"label": "Level 3"}], items: [{"text": "A definition and two unlinked statements", "b": 0}, {"text": "One side developed in clear chains, nothing against", "b": 1}, {"text": "Both sides developed using the context, with what it depends on", "b": 2}, {"text": "A list of points with no explanation", "b": 0}, {"text": "Two sides, but with little development", "b": 1}, {"text": "Developed arguments for and against with accurate terms", "b": 2}], done: "Two developed sides are needed for level 3." });
Lib.match($("#m1"), { prompt: "Match the term to its meaning.", pairs: [["Define", "Give the precise meaning"], ["Identify", "Name or select"], ["Calculate", "Work out from figures"], ["Explain", "Say why or how, with support"], ["Analyse", "Examine in detail how parts are linked"], ["Discuss", "Write in depth, considering both sides"]], done: "Learn these terms." });
Lib.order($("#o1"), { prompt: "Put the stages of a <b>2-hour Paper 2</b> in a sensible order.", items: ["Read the information for Question 1", "Answer Question 1 parts (a) to (f)", "Read all four Section B questions", "Answer your three chosen questions", "Check calculations, diagrams and question numbers"], done: "Question 1 first suits most candidates." });
Lib.calc($("#c1"), { qs: [
  { q: "A country's GDP is $300bn and agriculture's share is 12%. What is the value of agricultural output ($bn)?", a: 36, sol: "300 × 12 ÷ 100 = <b>$36bn</b>." },
  { q: "How many marks are there for part (b), (c) and (d) of one Section B question together?", a: 18, sol: "4 + 6 + 8 = <b>18</b>." },
  { q: "At 1.5 minutes a mark, how many minutes suit an 8-mark part?", a: 12, sol: "8 × 1.5 = <b>12 minutes</b>." },
] });
Lib.quiz($("#qz1"), { qs: [
  { q: "How many questions do you answer in Paper 2?", opts: ["Three", "Four", "Five", "Two"], a: 1, why: "Question 1 and three from Section B." },
  { q: "Question 1 is worth:", opts: ["30 marks", "20 marks", "10 marks", "40 marks"], a: 1, why: "20 marks from 2027." },
  { q: "In Section A you:", opts: ["Must use the information provided", "Should ignore the data", "Choose one of two extracts", "Write one essay"], a: 0, why: "Answers are based on it." },
  { q: "A one-sided part (d) answer can score at most:", opts: ["8", "7", "5", "2"], a: 2, why: "Level 2 tops out at 5." },
  { q: "In a 'draw' part, written analysis:", opts: ["Earns no marks", "Earns half the marks", "Replaces labels", "Is compulsory"], a: 0, why: "The marks are for the diagram." },
  { q: "If a question asks for two reasons and you give five, the examiner:", opts: ["Picks your best two", "Considers only the first three", "Marks all five", "Gives zero"], a: 1, why: "Put your best answers first." },
] });

Lib.cards($("#fc1"), { cards: [
  ["Paper 2", "2 hours, 80 marks, four questions answered."],
  ["Section A", "Question 1, compulsory, 20 marks, based on unseen information."],
  ["Section B", "Three questions from four, 20 marks each."],
  ["Part (d)", "8-mark Discuss, marked by levels."],
  ["Question 1(f)", "In the specimen: a 6-mark Discuss marked point by point."],
  ["AO3", "Evaluation: 15% of Paper 2."],
  ["List rule", "Only the first three suggestions are considered when two are asked for."],
] });
labA(); 
