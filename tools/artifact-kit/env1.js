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
Lib.stepper($("#st0"), { w: 760, h: (400), label: "A carbon tax in the market for petrol", base: { t: 0 }, draw: (s) => {
  const t = s.t || 0, q0 = 50, p0 = 60, q1 = (100 - t) / 2, p1 = 110 - q1;
  let o = SV.line(QX(0), PY(120), QX(0), PY(0)) + SV.line(QX(0), PY(0), QX(104), PY(0)) + SV.text(QX(0) + 6, PY(120) + 6, "Price of petrol", "sm") + SV.text(QX(104), PY(0) + 22, "Quantity", "sm", { "text-anchor": "end" });
  o += curve(-1, 110, "c1", "D", { t: "t1" }) + curve(1, 10, "c3", "S", { t: "t3", attrs: { opacity: t ? 0.4 : 1 } });
  if (t) o += curve(1, 10 + t, "c4", "S₁", { t: "t4", dx: 4, dy: 10 });
  o += SV.line(QX(0), PY(p0), QX(q0), PY(p0), "gr") + SV.line(QX(q0), PY(p0), QX(q0), PY(0), "gr") + SV.circle(QX(q0), PY(p0), 6, "dot1", { opacity: t ? 0.45 : 1 }) + ylab(p0, "P") + xlab(q0, "Q");
  if (t) o += SV.line(QX(0), PY(p1), QX(q1), PY(p1), "gr") + SV.line(QX(q1), PY(p1), QX(q1), PY(0), "gr") + SV.circle(QX(q1), PY(p1), 6, "dot2") + ylab(p1, "P₁", "sm bd") + xlab(q1, "Q₁", "sm bd");
  return o;
}, steps: [
  { cap: "Without a tax, demand and supply meet at price <b>P</b> and quantity <b>Q</b>. Drivers do not pay for the pollution they cause.", s: { t: 0 } },
  { cap: "A <b>carbon tax</b> raises producers' costs, so supply shifts left to <b>S₁</b>.", s: { t: 24 } },
  { cap: "Price rises to <b>P₁</b> and quantity falls to <b>Q₁</b>: less fuel is burned, so emissions may fall. The government also gains tax revenue.", s: { t: 24 } },
  { cap: "<b>Evaluate:</b> if demand for petrol is price inelastic, quantity may fall only a little, and poorer households may pay a larger share of income.", s: { t: 24 } },
]  });
Lib.stepper($("#st1"), { w: 760, h: 380, label: "Why growth may harm sustainability", base: { n: 0 }, draw: mkChain(["Real GDP rises", "More factories, power and transport are needed", "More fossil fuels and raw materials are used", "Emissions, waste and depletion may increase", "Health and future output may suffer"], "--bad"), steps: chainSteps(["Real GDP rises", "More factories, power and transport are needed", "More fossil fuels and raw materials are used", "Emissions, waste and depletion may increase", "Health and future output may suffer"]) });
Lib.stepper($("#st2"), { w: 760, h: 380, label: "How growth could support sustainability", base: { n: 0 }, draw: mkChain(["Growth raises incomes and tax revenue", "Government and firms can fund research and investment", "Cleaner technology replaces older methods", "Less pollution is created per unit of output", "Output may rise while environmental damage falls"], "--good"), steps: chainSteps(["Growth raises incomes and tax revenue", "Government and firms can fund research and investment", "Cleaner technology replaces older methods", "Less pollution is created per unit of output", "Output may rise while environmental damage falls"]) });
function labA() {
  const ids = ["a0","a1"]; if (!ids.every((i) => $('#' + i))) return;
  const v = ids.map((i) => +$('#' + i).value);
  const R = (function(v) {const t = v[0], e = v[1], rise = t * (1 - e / 8), fall = Math.min(60, rise * e * 0.4), rev = t * (100 - fall) / 100; return { r: [fall.toFixed(1) + '%', '$' + rev.toFixed(1) + 'bn', '$' + rise.toFixed(1)], t: t === 0 ? 'No tax: emissions are unchanged and no revenue is raised.' : e <= 2 ? 'Demand responds weakly: the tax raises a lot of revenue but emissions fall by relatively little.' : 'Demand responds more strongly: emissions fall further, so each unit of tax raises less revenue.', bars: [['Emissions index', 100 - fall, '--bad', (100 - fall).toFixed(0)], ['Revenue ($bn)', rev, '--good', rev.toFixed(1)], ['Price rise ($)', rise, '--warn', rise.toFixed(1)]] };})(v);
  $('#ar0').textContent = R.r[0]; $('#ar1').textContent = R.r[1]; $('#ar2').textContent = R.r[2]; $('#avv').textContent = R.t;
  if (R.svg) { $('#labA').innerHTML = R.svg; return; }
  const base = 270; let o = SV.line(60, base, 700, base); const mx = Math.max(1, ...R.bars.map((b) => Math.abs(b[1]))), k = 190 / mx, w = Math.min(120, 560 / R.bars.length - 20);
  R.bars.forEach((b, i) => { const x = 90 + i * (w + 24), h = Math.abs(b[1]) * k, y = b[1] >= 0 ? base - h : base; o += SV.rect(x, y, w, Math.max(h, 2), '', { style: 'fill:var(' + b[2] + ')', opacity: 0.85 }) + SV.text(x + w / 2, b[1] >= 0 ? y - 8 : y + h + 16, b[3] || b[1], 'lbl bd', { 'text-anchor': 'middle' }) + SV.text(x + w / 2, base + 24, b[0], 'sm', { 'text-anchor': 'middle', style: 'font-size:11px' }); });
  $('#labA').innerHTML = o;
}
Lib.slider($("#ga0"), { id: "a0", label: "Carbon tax per unit ($)", min: 0, max: 30, step: 2, value: 10, fmt: (v) => '$' + v, onInput: labA });
Lib.slider($("#ga1"), { id: "a1", label: "Responsiveness of demand (1 very low, 5 high)", min: 1, max: 5, step: 1, value: 2, fmt: (v) => v, onInput: labA });
const L2 = [{"n": "Carbon tax", "a": "Firms and consumers have cleaner alternatives to switch to", "b": "Regressive; may harm competitiveness if other countries have no similar tax"}, {"n": "Subsidy", "a": "A cleaner product is close to being affordable", "b": "Costs the government money that has other uses"}, {"n": "Regulation", "a": "The harm is serious and easy to detect", "b": "Needs inspection and penalties large enough to deter"}, {"n": "Quota", "a": "A resource is being used faster than it can recover", "b": "Illegal extraction; lost income for workers"}, {"n": "Public transport", "a": "Many people travel along the same routes", "b": "High cost and long building time"}, {"n": "Education", "a": "Behaviour causes much of the damage", "b": "Slow and uncertain"}];
button_table("lbBtns", "lbOut", L2, 0, (p) => `<div class="tw"><table class="t"><tr><th>May work well when</th><th>Limits</th></tr><tr><td><b>${p.a}</b></td><td>${p.b}</td></tr></table></div>`);
Lib.classify($("#cl1"), { prompt: "Which <b>type of policy</b> is each?", buckets: [{"label": "Tax"}, {"label": "Subsidy"}, {"label": "Regulation"}, {"label": "Quota"}, {"label": "Direct provision"}], items: [{"text": "A charge on each tonne of carbon dioxide emitted", "b": 0}, {"text": "A payment to buyers of electric motorbikes", "b": 1}, {"text": "A ban on single-use plastic bags", "b": 2}, {"text": "A limit on the tonnes of fish each boat may catch", "b": 3}, {"text": "The government builds a city metro", "b": 4}, {"text": "A charge on waste sent to landfill", "b": 0}, {"text": "A grant to households fitting solar panels", "b": 1}, {"text": "A legal limit on factory smoke", "b": 2}], done: "Name the policy, then explain the chain." });
Lib.classify($("#cl2"), { prompt: "Is each likely to <b>help</b> or <b>harm</b> environmental sustainability?", buckets: [{"label": "Helps"}, {"label": "Harms"}], items: [{"text": "Investment in wind power", "b": 0}, {"text": "Clearing forest for new roads", "b": 1}, {"text": "Recycling more metals", "b": 0}, {"text": "Cutting a tax on coal", "b": 1}, {"text": "Fishing faster than stocks recover", "b": 1}, {"text": "Training installers of solar panels", "b": 0}], done: "Think about resources, pollution and future generations." });
Lib.match($("#m1"), { prompt: "Match the term to its meaning.", pairs: [["Environmental sustainability", "Meeting present needs without reducing what future generations can meet"], ["Renewable resource", "A resource that can replace itself if not over-used"], ["Non-renewable resource", "A resource with a limited stock that is used up"], ["External cost", "A cost to a third party from production or consumption"], ["Carbon tax", "A tax on carbon dioxide emissions"], ["Quota", "A limit on the quantity that may be produced or extracted"]], done: "Learn these terms." });
Lib.order($("#o1"), { prompt: "Put the chain in order: <b>how a carbon tax could improve environmental sustainability</b>.", items: ["The government taxes carbon emissions", "Costs of using fossil fuels rise", "Prices of carbon-intensive goods rise", "Firms and consumers switch to cleaner options", "Emissions may fall"], done: "Link each step to the next." });
Lib.calc($("#c1"), { qs: [
  { q: "Emissions fall from 80 million tonnes to 68 million tonnes. What is the percentage fall?", a: 15, sol: "12 ÷ 80 × 100 = <b>15%</b>." },
  { q: "A country generates 240 units of electricity, of which 60 are from renewables. What is the renewable share (%)?", a: 25, sol: "60 ÷ 240 × 100 = <b>25%</b>." },
  { q: "Emissions are 90 million tonnes and the population is 30 million. What are emissions per head (tonnes)?", a: 3, sol: "90 ÷ 30 = <b>3 tonnes</b>." },
  { q: "A carbon tax of $20 a tonne is paid on 5 million tonnes. What is the revenue ($ million)?", a: 100, sol: "20 × 5 = <b>$100 million</b>." },
] });
Lib.quiz($("#qz1"), { qs: [
  { q: "Environmental sustainability means:", opts: ["Producing as much as possible now", "Meeting present needs without reducing what future generations can meet", "Banning all production", "Keeping prices fixed"], a: 1, why: "It balances present and future needs." },
  { q: "Which could be a criterion for this aim?", opts: ["Carbon emissions per head", "The CPI", "The current account balance", "The interest rate"], a: 0, why: "It measures environmental damage." },
  { q: "A carbon tax is likely to shift the supply curve of petrol:", opts: ["Left", "Right", "It becomes vertical for certain", "Not at all, it shifts demand right"], a: 0, why: "It raises costs of supply." },
  { q: "A carbon tax may be regressive because:", opts: ["Poorer households may pay a larger share of their income", "Only the rich buy energy", "It is a direct tax on profits", "It cuts prices"], a: 0, why: "Energy takes a larger share of low incomes." },
  { q: "Which policy directly limits the amount of fish caught?", opts: ["A subsidy", "A quota", "A lower interest rate", "Privatisation"], a: 1, why: "A quota sets a maximum quantity." },
  { q: "Which shows growth and sustainability working together?", opts: ["Output rises through renewable energy and emissions fall", "Output rises by burning more coal", "Forests are cleared to raise exports", "Waste grows with spending"], a: 0, why: "Output and environmental quality both improve." },
] });

Lib.cards($("#fc1"), { cards: [
  ["Environmental sustainability", "Using resources and limiting damage so that future generations can also meet their needs."],
  ["Renewable resource", "A resource that can be replaced naturally if it is not over-used."],
  ["Non-renewable resource", "A resource that exists in a fixed stock and can run out."],
  ["External cost", "A cost to third parties who are not involved in the activity."],
  ["Carbon tax", "A tax on emissions of carbon dioxide."],
  ["Subsidy", "A payment to producers or consumers that lowers cost or price."],
  ["Regulation", "Rules or laws that control behaviour."],
  ["Quota", "A limit on the quantity that may be produced, imported or extracted."],
  ["Net zero", "Where emissions added are balanced by emissions removed."],
  ["Regressive tax", "A tax that takes a larger share of income from poorer people."],
] });
labA(); 
