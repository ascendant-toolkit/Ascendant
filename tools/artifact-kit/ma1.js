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
Lib.stepper($("#st0"), { w: 760, h: 380, label: "Full employment and stable prices", base: { n: 0 }, draw: mkChain(["The government cuts income tax to create jobs", "Households have more to spend: total demand rises", "Firms raise output and take on more workers", "Spare capacity runs short", "Prices and wages may rise faster: inflation"], "--warn"), steps: chainSteps(["The government cuts income tax to create jobs", "Households have more to spend: total demand rises", "Firms raise output and take on more workers", "Spare capacity runs short", "Prices and wages may rise faster: inflation"]) });
Lib.stepper($("#st1"), { w: 760, h: 380, label: "Economic growth and environmental sustainability", base: { n: 0 }, draw: mkChain(["The government encourages faster growth", "Firms produce more and households consume more", "More energy, land and raw materials are used", "Emissions and waste may increase", "Resources for future generations may be reduced"], "--bad"), steps: chainSteps(["The government encourages faster growth", "Firms produce more and households consume more", "More energy, land and raw materials are used", "Emissions and waste may increase", "Resources for future generations may be reduced"]) });
Lib.stepper($("#st2"), { w: 760, h: 380, label: "Full employment and balance of payments stability", base: { n: 0 }, draw: mkChain(["The government raises spending to create jobs", "More people are employed and incomes rise", "Households buy more, including imports", "Import spending may rise faster than export revenue", "The current account may move into deficit"], "--accent"), steps: chainSteps(["The government raises spending to create jobs", "More people are employed and incomes rise", "Households buy more, including imports", "Import spending may rise faster than export revenue", "The current account may move into deficit"]) });
function labA() {
  const ids = ["a0","a1"]; if (!ids.every((i) => $('#' + i))) return;
  const v = ids.map((i) => +$('#' + i).value);
  const R = (function(v) {const d = v[0], c = v[1], g = 3 + 0.7 * d, u = 6 - 0.5 * d, p = 3 + (d > 0 ? 0.9 * d : 0.4 * d), ca = -1 - 0.5 * d, e = 0.7 * g - 0.6 * c; const f = (x) => (x < 0 ? '−' : '') + Math.abs(x).toFixed(1); return { r: [u.toFixed(1) + '%', f(p) + '%', f(ca) + '%'], t: (d > 0 ? 'Higher demand helps growth and jobs, but inflation and the current account may worsen.' : d < 0 ? 'Lower demand may ease inflation and the current account, but growth falls and unemployment rises.' : 'Demand is unchanged.') + (c > 0 ? ' Cleaner technology lets the economy grow with a smaller rise in emissions.' : ''), bars: [['Growth %', g, '--good', f(g)], ['Unemployment %', u, '--warn', f(u)], ['Inflation %', p, '--bad', f(p)], ['Emissions change %', e, '--accent', f(e)]] };})(v);
  $('#ar0').textContent = R.r[0]; $('#ar1').textContent = R.r[1]; $('#ar2').textContent = R.r[2]; $('#avv').textContent = R.t;
  if (R.svg) { $('#labA').innerHTML = R.svg; return; }
  const base = 270; let o = SV.line(60, base, 700, base); const mx = Math.max(1, ...R.bars.map((b) => Math.abs(b[1]))), k = 190 / mx, w = Math.min(120, 560 / R.bars.length - 20);
  R.bars.forEach((b, i) => { const x = 90 + i * (w + 24), h = Math.abs(b[1]) * k, y = b[1] >= 0 ? base - h : base; o += SV.rect(x, y, w, Math.max(h, 2), '', { style: 'fill:var(' + b[2] + ')', opacity: 0.85 }) + SV.text(x + w / 2, b[1] >= 0 ? y - 8 : y + h + 16, b[3] || b[1], 'lbl bd', { 'text-anchor': 'middle' }) + SV.text(x + w / 2, base + 24, b[0], 'sm', { 'text-anchor': 'middle', style: 'font-size:11px' }); });
  $('#labA').innerHTML = o;
}
Lib.slider($("#ga0"), { id: "a0", label: "Change in total demand", min: -4, max: 4, step: 1, value: 0, fmt: (v) => (v > 0 ? '+' : '') + v, onInput: labA });
Lib.slider($("#ga1"), { id: "a1", label: "Spending on cleaner technology", min: 0, max: 5, step: 1, value: 0, fmt: (v) => v, onInput: labA });
const L2 = [{"n": "Economic growth", "a": "Percentage change in real GDP", "b": "Employment, as firms need more workers"}, {"n": "Full employment", "a": "Unemployment rate from a labour force survey", "b": "Redistribution, as fewer people rely on benefits"}, {"n": "Stable prices", "a": "Percentage change in the CPI", "b": "The balance of payments, as exports may stay competitive"}, {"n": "Balance of payments stability", "a": "Current account balance", "b": "Employment in exporting industries"}, {"n": "Redistribution of income", "a": "Share of households below a poverty line", "b": "Growth, if healthier and better educated people are more productive"}, {"n": "Environmental sustainability", "a": "Carbon emissions in total or per head", "b": "Future growth, by protecting resources"}];
button_table("lbBtns", "lbOut", L2, 0, (p) => `<div class="tw"><table class="t"><tr><th>A measure</th><th>It may also help</th></tr><tr><td><b>${p.a}</b></td><td>${p.b}</td></tr></table></div>`);
Lib.classify($("#cl1"), { prompt: "Which <b>macroeconomic aim</b> does each target belong to?", buckets: [{"label": "Growth"}, {"label": "Employment"}, {"label": "Prices"}, {"label": "Balance of payments"}, {"label": "Redistribution"}, {"label": "Environment"}], items: [{"text": "Raise real GDP by 3% a year", "b": 0}, {"text": "Bring unemployment below 4%", "b": 1}, {"text": "Keep CPI inflation near 2%", "b": 2}, {"text": "Reduce the current account deficit", "b": 3}, {"text": "Cut the share of households in poverty", "b": 4}, {"text": "Halve carbon emissions", "b": 5}, {"text": "Narrow the gap between rich and poor", "b": 4}, {"text": "Recycle more household waste", "b": 5}], done: "Each aim has its own way of judging success." });
Lib.classify($("#cl2"), { prompt: "Which <b>conflict</b> does each situation show?", buckets: [{"label": "Jobs v prices"}, {"label": "Growth v environment"}, {"label": "Jobs v payments"}], items: [{"text": "Hiring rises and firms bid up wages and prices", "b": 0}, {"text": "A new coal mine raises output and emissions", "b": 1}, {"text": "Newly employed workers buy more imported cars", "b": 2}, {"text": "A boom near full capacity lifts the inflation rate", "b": 0}, {"text": "Forest is cleared to expand commercial farming", "b": 1}, {"text": "A job-creating tax cut widens the trade deficit", "b": 2}], done: "Name both aims and show the chain between them." });
Lib.match($("#m1"), { prompt: "Match the term to its meaning.", pairs: [["Economic growth", "A rise in real GDP"], ["Full employment", "Everyone willing and able to work can find a job, apart from short-term movement"], ["Stable prices", "A low and steady rate of inflation"], ["Balance of payments stability", "Avoiding large, lasting current account imbalances"], ["Redistribution of income", "Moving income from some groups to others, often from rich to poor"], ["Environmental sustainability", "Meeting present needs without reducing what future generations can meet"]], done: "Learn these terms." });
Lib.order($("#o1"), { prompt: "Put the chain in order: <b>why more jobs could conflict with balance of payments stability</b>.", items: ["The government cuts taxes to raise total demand", "Firms take on more workers", "Household incomes rise", "Spending on imports rises", "The current account deficit may widen"], done: "A chain like this earns analysis marks." });
Lib.calc($("#c1"), { qs: [
  { q: "Real GDP rises from $500bn to $515bn. What is the growth rate (%)?", a: 3, hint: "(new − old) ÷ old × 100.", sol: "15 ÷ 500 × 100 = <b>3%</b>." },
  { q: "A labour force of 25 million includes 1.5 million unemployed. What is the unemployment rate (%)?", a: 6, sol: "1.5 ÷ 25 × 100 = <b>6%</b>." },
  { q: "The CPI rises from 120 to 123. What is the inflation rate (%)?", a: 2.5, tol: 0.05, sol: "3 ÷ 120 × 100 = <b>2.5%</b>." },
  { q: "A current account deficit is $12bn and GDP is $400bn. What is the deficit as a percentage of GDP?", a: 3, sol: "12 ÷ 400 × 100 = <b>3%</b>." },
  { q: "Carbon emissions fall from 200 million tonnes to 170 million tonnes. What is the percentage fall?", a: 15, sol: "30 ÷ 200 × 100 = <b>15%</b>." },
] });
Lib.quiz($("#qz1"), { qs: [
  { q: "Which is a macroeconomic aim?", opts: ["A higher price for one good", "Environmental sustainability", "More profit for one firm", "A larger budget deficit"], a: 1, why: "It is one of the six aims in the syllabus." },
  { q: "Which pair is a conflict named in the syllabus?", opts: ["Economic growth and environmental sustainability", "Stable prices and redistribution of income", "Full employment and economic growth", "Free trade and population growth"], a: 0, why: "More output may use more resources and create more pollution." },
  { q: "Which could be a criterion for stable prices?", opts: ["A 2% CPI inflation target", "A 3% real GDP target", "A recycling target", "A poverty target"], a: 0, why: "Inflation is measured by the CPI." },
  { q: "Why may full employment conflict with stable prices?", opts: ["Higher demand and wage pressure may raise prices", "Imports become illegal", "Output is certain to fall", "Taxes disappear"], a: 0, why: "Near full capacity, extra demand may raise prices." },
  { q: "Which would show progress towards redistribution of income?", opts: ["A smaller share of households in poverty", "A rise in carbon emissions", "A higher CPI", "A larger current account deficit"], a: 0, why: "Poverty and inequality measures fit this aim." },
  { q: "A conflict between full employment and the balance of payments is most likely when:", opts: ["Extra income is spent mainly on imports", "Exports rise quickly", "Households save all extra income", "Firms stop hiring"], a: 0, why: "Imports rise relative to exports." },
] });

Lib.cards($("#fc1"), { cards: [
  ["Macroeconomic aim", "A goal a government sets for the whole economy."],
  ["Economic growth", "A rise in real GDP over time."],
  ["Full employment", "A situation where those willing and able to work can find jobs, allowing for some short-term unemployment."],
  ["Stable prices", "A low and steady rate of inflation."],
  ["Balance of payments stability", "Avoiding large and lasting current account deficits or surpluses."],
  ["Redistribution of income", "Transferring income between groups, for example through taxes and benefits."],
  ["Environmental sustainability", "Using resources and limiting damage so that future generations can also meet their needs."],
  ["Criterion", "A measure or target used to judge whether an aim has been met."],
  ["Policy conflict", "When action to meet one aim may move the economy away from another."],
] });
labA(); 
