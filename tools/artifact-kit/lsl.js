const op = (v) => ({ opacity: Math.max(0, Math.min(1, v)) });
const HALO = "paint-order:stroke;stroke:var(--surface);stroke-width:4px";
const X = (l) => 80 + l * 3.2, Y = (w) => 330 - w * 8.5;
const dash = { "stroke-dasharray": "7 5" };
const lab = (x, y, v, cls, o, a) => SV.text(x, y, v, cls, { "text-anchor": a || "start", style: HALO, ...op(o) });
const seg = (a, b, l0, l1, cls, o, extra) => SV.line(X(l0), Y(a + b * l0), X(l1), Y(a + b * l1), cls, { ...op(o), ...(extra || {}) });
const axes = () => SV.line(80, 330, 740, 330) + SV.line(80, 330, 80, 25) + SV.text(740, 368, "Quantity of labour", "sm", { "text-anchor": "end" }) + SV.text(86, 28, "Wage ($ per hour)", "sm");
const mark = (l, w, name, o, wl) => o > 0 ? SV.line(80, Y(w), X(l), Y(w), "gr", op(o)) + SV.line(X(l), Y(w), X(l), 330, "gr", op(o)) + SV.circle(X(l), Y(w), 6, "dot3", op(o)) + lab(72, Y(w) + 4, wl, "sm bd", o, "end") + lab(X(l), 348, name, "sm bd", o, "middle") : "";

/* a wage rise: short-run then long-run demand */
function demDraw(s) {
  let o = axes();
  if (s.m > 0) o += seg(40, -0.2, 45, 170, "c1", s.m) + lab(X(170) + 6, Y(6) + 4, "MRP1 (short run)", "lbl bd t1", s.m);
  o += mark(100, 20, "L1", s.a, "W1") + mark(80, 24, "L2", s.b, "W2");
  if (s.m2 > 0) o += seg(34, -0.2, 15, 140, "c1", s.m2, dash) + lab(X(140) + 6, Y(6) + 4, "MRP2", "lbl bd t1", s.m2) + mark(50, 24, "L3", s.m2, "W2");
  if (s.lr > 0) o += seg(28, -0.08, 15, 150, "c2", s.lr) + lab(X(150) + 6, Y(16) + 4, "long-run demand", "lbl bd t2", s.lr);
  return o;
}
Lib.stepper($("#stD"), { w: 780, h: 375, label: "A wage rise reducing employment by a little in the short run and by more in the long run", base: { m: 0, a: 0, b: 0, m2: 0, lr: 0 }, draw: demDraw, tween: 900, dwell: 5600, steps: [
  { cap: "<b>Start.</b> The firm has a fixed amount of capital. It hires <b>L1</b> workers, where the wage W1 equals MRP.", s: { m: 1, a: 1 } },
  { cap: "<b>Short run.</b> The wage rises to W2. The firm moves <b>up its MRP curve</b> and cuts employment to <b>L2</b>.", s: { m: 1, a: 0.5, b: 1 } },
  { cap: "<b>Long run.</b> The firm installs machines that replace some workers and reorganises production. Its demand for labour at each wage changes (MRP2), and employment falls further to <b>L3</b>.", s: { m: 1, a: 0.5, b: 0.5, m2: 1 } },
  { cap: "<b>Long-run demand</b> joins the starting position to the final one. It is <b>flatter</b> than either MRP curve: demand for labour is more elastic when there is time to adjust.", s: { m: 0.5, a: 1, m2: 0.5, lr: 1 } },
] });

/* a rise in demand: short-run then long-run supply */
function mktDraw(s) {
  let o = axes();
  if (s.d > 0) o += seg(30, -0.1, 20, 200, "c1", s.d) + lab(X(200) + 4, Y(10) + 4, "D1", "lbl bd t1", s.d);
  if (s.sr > 0) o += seg(-20, 0.4, 75, 132, "c2", s.sr) + lab(X(132), Y(32.8) - 6, "SRS1", "lbl bd t2", s.sr, "middle");
  o += mark(100, 20, "L1", s.a, "W1");
  if (s.d2 > 0) o += seg(39, -0.1, 70, 200, "c1", s.d2, dash) + lab(X(200) + 4, Y(19) + 4, "D2", "lbl bd t1", s.d2);
  o += mark(118, 27.2, "L2", s.b, "W2");
  if (s.lr > 0) o += seg(15, 0.05, 40, 200, "c3", s.lr) + lab(X(40), Y(17) + 22, "long-run supply", "lbl bd t3", s.lr) + seg(-41, 0.4, 130, 185, "c2", s.lr, dash) + lab(X(185), Y(33) - 6, "SRS2", "lbl bd t2", s.lr, "middle") + mark(160, 23, "L3", s.lr, "W3");
  return o;
}
Lib.stepper($("#stM"), { w: 780, h: 375, label: "A rise in demand raising the wage sharply in the short run and by less once supply has adjusted", base: { d: 0, sr: 0, a: 0, d2: 0, b: 0, lr: 0 }, draw: mktDraw, tween: 900, dwell: 5600, steps: [
  { cap: "<b>Start.</b> Demand D1 meets short-run supply SRS1 at wage <b>W1</b> and employment <b>L1</b>. Supply is steep because training takes time.", s: { d: 1, sr: 1, a: 1 } },
  { cap: "<b>Demand rises</b> to D2. In the short run the wage jumps to <b>W2</b> but employment rises only a little, to <b>L2</b>.", s: { d: 0.5, sr: 1, a: 0.5, d2: 1, b: 1 } },
  { cap: "<b>Long run.</b> The high wage attracts trainees and migrants, so short-run supply shifts right to SRS2. The wage falls back to <b>W3</b> and employment reaches <b>L3</b>. Joining the two stable positions gives the <b>flatter long-run supply curve</b>.", s: { d: 0.5, sr: 0.5, a: 1, d2: 1, b: 0.4, lr: 1 } },
] });

/* lab */
function lab1() {
  if (!$("#dd") || !$("#tm")) return;
  const up = +$("#dd").value, long = +$("#tm").value === 1, k = long ? 0.05 : 0.4;
  const l = 100 + up / (0.1 + k), w = 20 + k * (l - 100), es = ((l - 100) / 100) / ((w - 20) / 20);
  $("#r1").textContent = "$" + Lib.fmtN(w, 1); $("#r2").textContent = Lib.fmtN(l, 0) + "k"; $("#r3").textContent = up === 0 ? "–" : Lib.fmtN(es, 2);
  $("#rv").textContent = up === 0 ? "Raise demand to see the wage respond." : long ? `With time to train and move, supply is elastic: most of the rise in demand shows up as more jobs, and the wage is $${Lib.fmtN(w, 1)}.` : `With little time to respond, supply is inelastic: much of the rise in demand shows up as higher pay, and the wage is $${Lib.fmtN(w, 1)}.`;
  const x = (v) => 40 + v * 1.75, y = (v) => 240 - v * 6;
  const ln = (a, b, l0, l1, cls, extra) => SV.line(x(l0), y(a + b * l0), x(l1), y(a + b * l1), cls, extra);
  $("#labA").innerHTML = SV.line(40, 240, 405, 240) + SV.line(40, 240, 40, 20) + SV.text(402, 262, "Workers (thousand)", "sm", { "text-anchor": "end" }) + SV.text(46, 16, "Wage ($/hr)", "sm") +
    ln(30, -0.1, 20, 200, "c1") + (up > 0 ? ln(30 + up, -0.1, 40, 200, "c1", dash) : "") + (long ? ln(15, 0.05, 20, 200, "c3") : ln(-20, 0.4, 60, 145, "c2")) +
    SV.line(40, y(w), x(l), y(w), "gr") + SV.line(x(l), y(w), x(l), 240, "gr") + SV.circle(x(l), y(w), 6, "dot3") + SV.text(x(l), 256, Lib.fmtN(l, 0), "sm bd", { "text-anchor": "middle" });
}
Lib.slider($("#g1"), { id: "dd", label: "Rise in demand: ", min: 0, max: 9, step: 1, value: 9, fmt: (v) => v, onInput: lab1 });
Lib.slider($("#g2"), { id: "tm", label: "Time to adjust: ", min: 0, max: 1, step: 1, value: 0, fmt: (v) => (+v ? "long run" : "short run"), onInput: lab1 });
lab1();

/* practise */
Lib.classify($("#cl1"), { prompt: "Which time period does each describe?", buckets: [{ label: "Short run" }, { label: "Long run" }], items: [
  { text: "The firm's stock of machinery is fixed", b: 0 }, { text: "Existing staff are offered overtime", b: 0 }, { text: "Diminishing returns to extra workers", b: 0 },
  { text: "Robots replace part of the workforce", b: 1 }, { text: "More students qualify as engineers", b: 1 }, { text: "Production moves to another country", b: 1 },
], done: "Fixed capital and fixed skills belong to the short run." });
Lib.order($("#o1"), { prompt: "Put the adjustment to a rise in demand in order.", items: [
  "Demand for the occupation rises", "Short-run supply is inelastic, so the wage rises sharply", "The higher wage signals that the job is worth training for",
  "More workers train, move or return", "Supply increases and the wage falls back part of the way", "Employment ends well above its starting level",
], done: "This chain suits any short run against long run question." });
Lib.calc($("#c1"), { qs: [
  { q: "The wage rises from $20 to $24 and employment falls from 100 to 80 in the short run. What is the wage elasticity of demand (include the sign)?", a: -1, sol: "−20% ÷ 20% = <b>−1.0</b>." },
  { q: "In the long run employment falls from 100 to 50 for the same wage rise. What is the elasticity now?", a: -2.5, sol: "−50% ÷ 20% = <b>−2.5</b>, more elastic." },
  { q: "A fourth worker raises output from 60 to 72 units a day. Each unit sells for $5. What is the MRP of that worker ($)?", a: 60, sol: "12 × 5 = <b>$60</b>." },
  { q: "The wage rises from $20 to $23 and the number of workers supplied rises from 100 to 160. What is the elasticity of supply?", a: 4, sol: "60% ÷ 15% = <b>4.0</b>." },
] });
Lib.quiz($("#qz1"), { qs: [
  { q: "Why is demand for labour likely to be more elastic in the long run?", opts: ["Wages are fixed", "Capital can be substituted for labour", "Diminishing returns disappear in the short run", "Supply cannot change"], a: 1, why: "Firms have time to change their capital and methods." },
  { q: "A rise in demand for pilots is likely at first to cause:", opts: ["a large rise in employment and no change in wage", "a large rise in wage and a small rise in employment", "a fall in wage", "no change at all"], a: 1, why: "Training takes time, so short-run supply is inelastic." },
  { q: "Which makes the long run shorter for the supply of labour?", opts: ["Longer qualifications", "Cheap, quick training", "Higher house prices in the area", "Strict entry limits"], a: 1, why: "People can respond to a higher wage sooner." },
  { q: "In the short run, a firm's MRP curve slopes down mainly because of:", opts: ["economies of scale", "diminishing returns", "a backward-bending supply curve", "rising wages"], a: 1, why: "With capital fixed, extra workers add less and less." },
] });
Lib.cards($("#fc1"), { cards: [
  ["Short run", "The period in which at least one factor of production is fixed."],
  ["Long run", "The period in which all factors of production can be varied."],
  ["Marginal revenue product", "The extra revenue from employing one more worker."],
  ["Capital substitution", "Replacing workers with machines or other capital."],
  ["Wage elasticity of demand for labour", "%Δ quantity of labour demanded ÷ %Δ wage."],
  ["Wage elasticity of supply of labour", "%Δ quantity of labour supplied ÷ %Δ wage."],
] });
