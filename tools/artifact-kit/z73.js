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
Lib.stepper($("#st0"), { w: 760, h: 380, label: "Working through one question", base: { n: 0 }, draw: mkChain(["Read what is being asked", "Underline words such as not or most likely", "Predict the answer before the options", "Cross out options that are wrong", "Compare what remains and shade one letter"], "--accent"), steps: chainSteps(["Read what is being asked", "Underline words such as not or most likely", "Predict the answer before the options", "Cross out options that are wrong", "Compare what remains and shade one letter"]) });
Lib.stepper($("#st1"), { w: 760, h: 380, label: "A calculation question", base: { n: 0 }, draw: mkChain(["Price falls 10% and quantity demanded rises 50%", "Write PED = % change in Qd ÷ % change in P", "Substitute: +50 ÷ −10", "PED = −5, so demand is price elastic", "Match the sign and size to an option"], "--good"), steps: chainSteps(["Price falls 10% and quantity demanded rises 50%", "Write PED = % change in Qd ÷ % change in P", "Substitute: +50 ÷ −10", "PED = −5, so demand is price elastic", "Match the sign and size to an option"]) });
Lib.stepper($("#st2"), { w: 760, h: 380, label: "Two passes in one hour", base: { n: 0 }, draw: mkChain(["First pass: answer what you can, about 1 minute each", "Circle hard questions in the question paper", "Check your answer sheet row numbers", "Second pass: return to the circled questions", "Guess any left over: leave no blanks"], "--warn"), steps: chainSteps(["First pass: answer what you can, about 1 minute each", "Circle hard questions in the question paper", "Check your answer sheet row numbers", "Second pass: return to the circled questions", "Guess any left over: leave no blanks"]) });
function labA() {
  const ids = ["a0","a1"]; if (!ids.every((i) => $('#' + i))) return;
  const v = ids.map((i) => +$('#' + i).value);
  const R = (function(v) {const q = 40 - v[0], m = 60 - v[1], per = q ? m / q : 0, due = Math.min(40, v[1] * 40 / 55); return { r: [q, m, q ? per.toFixed(2) : '0'], t: q === 0 ? 'All answered. Use the time left to check your sheet and calculations.' : v[0] >= due ? 'On pace. Keep going and leave hard questions for the second pass.' : 'Behind pace. Move on from any question that takes more than 2 minutes.', bars: [['Done', v[0], '--good'], ['Target by now', Math.round(due), '--accent'], ['Left', q, '--warn']] };})(v);
  $('#ar0').textContent = R.r[0]; $('#ar1').textContent = R.r[1]; $('#ar2').textContent = R.r[2]; $('#avv').textContent = R.t;
  if (R.svg) { $('#labA').innerHTML = R.svg; return; }
  const base = 270; let o = SV.line(60, base, 700, base); const mx = Math.max(1, ...R.bars.map((b) => Math.abs(b[1]))), k = 190 / mx, w = Math.min(120, 560 / R.bars.length - 20);
  R.bars.forEach((b, i) => { const x = 90 + i * (w + 24), h = Math.abs(b[1]) * k, y = b[1] >= 0 ? base - h : base; o += SV.rect(x, y, w, Math.max(h, 2), '', { style: 'fill:var(' + b[2] + ')', opacity: 0.85 }) + SV.text(x + w / 2, b[1] >= 0 ? y - 8 : y + h + 16, b[3] || b[1], 'lbl bd', { 'text-anchor': 'middle' }) + SV.text(x + w / 2, base + 24, b[0], 'sm', { 'text-anchor': 'middle', style: 'font-size:11px' }); });
  $('#labA').innerHTML = o;
}
Lib.slider($("#ga0"), { id: "a0", label: "Questions completed", min: 0, max: 40, step: 1, value: 20, fmt: (v) => v, onInput: labA });
Lib.slider($("#ga1"), { id: "a1", label: "Minutes used", min: 0, max: 60, step: 1, value: 30, fmt: (v) => v, onInput: labA });
const L2 = [{"n": "Definition", "a": "Say the definition in your head, then find the option that matches it", "b": "Options that are examples, not definitions"}, {"n": "Calculation", "a": "Write the formula, work it out, then look at the options", "b": "Inverted formulas and wrong units"}, {"n": "Diagram", "a": "Name the axes and curves, then trace the change", "b": "Shift or movement; left or right"}, {"n": "Table of data", "a": "Read headings and units before the figures", "b": "Percentage change against change in amount"}, {"n": "Which is not", "a": "Tick the three that fit; the one left is the answer", "b": "Answering the opposite question"}, {"n": "Most likely", "a": "Rank the options by the strongest direct link", "b": "Possible but indirect effects"}];
button_table("lbBtns", "lbOut", L2, 0, (p) => `<div class="tw"><table class="t"><tr><th>Do this</th><th>Watch for</th></tr><tr><td><b>${p.a}</b></td><td>${p.b}</td></tr></table></div>`);
Lib.classify($("#cl1"), { prompt: "Is each habit <b>helpful</b> or <b>risky</b> in Paper 1?", buckets: [{"label": "Helpful"}, {"label": "Risky"}], items: [{"text": "Crossing out wrong options", "b": 0}, {"text": "Spending 6 minutes on one question", "b": 1}, {"text": "Writing the formula before calculating", "b": 0}, {"text": "Leaving blanks to avoid losing marks", "b": 1}, {"text": "Checking row numbers on the answer sheet", "b": 0}, {"text": "Choosing the first option that sounds true", "b": 1}], done: "Method beats speed." });
Lib.match($("#m1"), { prompt: "Match the term to its meaning.", pairs: [["AO1", "Knowledge and understanding"], ["AO2", "Analysis"], ["Stem", "The part of the question before the options"], ["Distractor", "A wrong option written to look possible"], ["Elimination", "Removing options that cannot be correct"], ["Second pass", "Returning to questions you left"]], done: "Learn these terms." });
Lib.order($("#o1"), { prompt: "Put the steps in order for a <b>diagram question</b>.", items: ["Read the question and the axis labels", "Identify what has changed", "Decide which curve is affected", "Trace the new equilibrium", "Match it to an option"], done: "Work from the diagram to the option." });
Lib.calc($("#c1"), { qs: [
  { q: "Price rises by 20% and quantity demanded falls by 10%. What is PED? Include the sign.", a: -0.5, tol: 0.01, sol: "−10 ÷ 20 = <b>−0.5</b>." },
  { q: "Fixed cost is $200, variable cost is $600 and output is 100 units. What is average total cost ($)?", a: 8, sol: "(200 + 600) ÷ 100 = <b>$8</b>." },
  { q: "A government spends $90bn and receives $82bn. What is the budget deficit ($bn)?", a: 8, sol: "90 − 82 = <b>$8bn</b>." },
  { q: "Exports of goods are $60bn and imports of goods are $75bn. What is the balance of trade in goods ($bn)?", a: -15, sol: "60 − 75 = <b>−$15bn</b>." },
] });
Lib.quiz($("#qz1"), { qs: [
  { q: "Which is a macroeconomic aim added to the syllabus from 2027?", opts: ["Environmental sustainability", "Profit maximisation", "Division of labour", "Higher advertising"], a: 0, why: "It is one of the six aims." },
  { q: "A firm cannot increase output when price rises. Its price elasticity of supply is:", opts: ["0", "0.5", "1", "infinite"], a: 0, why: "Quantity supplied does not change: perfectly inelastic." },
  { q: "Which would most likely shift the demand curve for tea to the right?", opts: ["A fall in the price of tea", "A rise in the price of coffee", "A fall in incomes when tea is a normal good", "A tax on tea"], a: 1, why: "Coffee is a substitute." },
  { q: "Which is a cause of cost-push inflation?", opts: ["Higher energy costs", "A consumer spending boom", "A cut in income tax", "Higher government spending"], a: 0, why: "Costs of production rise." },
  { q: "A currency appreciates. What is most likely?", opts: ["Imports become cheaper", "Exports become cheaper abroad", "Imports become dearer", "No prices can change"], a: 0, why: "Each unit buys more foreign currency." },
  { q: "Which is a supply-side policy measure?", opts: ["Spending on infrastructure", "A higher interest rate", "A cut in the money supply", "A rise in the exchange rate"], a: 0, why: "It raises productive capacity." },
  { q: "Which would be counted in the labour force survey as unemployed?", opts: ["A jobless person looking and available for work", "A retired worker", "A full-time student not seeking work", "A part-time shop assistant"], a: 0, why: "No job, looking and available." },
  { q: "A monopoly differs from a competitive market because it has:", opts: ["One firm supplying the market", "Many small firms", "No barriers to entry", "Many close rivals"], a: 0, why: "A single supplier." },
] });

Lib.cards($("#fc1"), { cards: [
  ["Paper 1", "Multiple choice: 40 questions, 1 hour, 40 marks."],
  ["Pace", "1.5 minutes a question on average."],
  ["Distractor", "A wrong option that looks possible."],
  ["PED formula", "% change in quantity demanded ÷ % change in price."],
  ["PES formula", "% change in quantity supplied ÷ % change in price."],
  ["ATC formula", "Total cost ÷ output."],
  ["Unemployment rate", "Unemployed ÷ labour force × 100."],
  ["Budget balance", "Government revenue minus government spending."],
] });
labA(); 
