const op = (v) => ({ opacity: Math.max(0, Math.min(1, v)) });
const g = (v, inner) => `<g style="opacity:${Math.max(0, Math.min(1, v))}">${inner}</g>`;
const mid = { "text-anchor": "middle" };

/* feedback loop */
const NODES = [
  [390, 50, "Injections rise", "G, I or X", "c1"],
  [640, 160, "Multiplier", "income rises by more", "c3"],
  [540, 310, "Demand grows faster", "capacity is used up", "c1"],
  [240, 310, "Accelerator", "induced investment rises", "c2"],
  [140, 160, "Investment is an injection", "the loop starts again", "c1"],
];
const LINKS = [[490, 70, 590, 120, "d"], [630, 198, 575, 272, "d"], [435, 310, 345, 310, "l"], [205, 272, 150, 198, "u"], [190, 120, 290, 70, "r"]];
function loopDraw(s) {
  let o = "";
  NODES.forEach(([x, y, a, b, cls], i) => {
    const v = s["n" + i];
    if (v > 0) o += g(v, SV.rect(x - 105, y - 32, 210, 64, "gr", { rx: 10 }) + SV.text(x, y - 6, a, "lbl bd t" + cls[1], mid) + SV.text(x, y + 16, b, "sm", mid));
  });
  LINKS.forEach(([x1, y1, x2, y2], i) => {
    const v = s["l" + i];
    if (v <= 0) return;
    const ang = Math.atan2(y2 - y1, x2 - x1), p = (d) => `${x2 - 11 * Math.cos(ang + d)},${y2 - 11 * Math.sin(ang + d)}`;
    o += g(v, SV.line(x1, y1, x2, y2, "c1", { "stroke-width": 2.5 }) + `<polyline points="${p(0.45)} ${x2},${y2} ${p(-0.45)}" class="c1" fill="none"/>`);
  });
  return o;
}
const loopBase = {};
for (let i = 0; i < 5; i++) { loopBase["n" + i] = 0; loopBase["l" + i] = 0; }
const upto = (n) => { const s = {}; for (let i = 0; i < 5; i++) { s["n" + i] = i <= n ? 1 : 0; s["l" + i] = i < n ? 1 : 0; } return s; };
Lib.stepper($("#stL"), { w: 780, h: 360, label: "A loop from injections to the multiplier, faster demand growth, the accelerator and back to injections", base: loopBase, draw: loopDraw, tween: 700, dwell: 5200, steps: [
  { cap: "<b>An injection rises</b>, for example more government spending.", s: upto(0) },
  { cap: "<b>Multiplier.</b> The money is spent and re-spent, so national income rises by more than the injection.", s: upto(1) },
  { cap: "Demand for goods and services grows faster and firms begin to run short of capacity.", s: upto(2) },
  { cap: "<b>Accelerator.</b> Firms that expect the demand to last buy more capital.", s: upto(3) },
  { cap: "That investment is a new injection.", s: upto(4) },
  { cap: "The multiplier works again. The loop can widen a boom, or run in reverse when growth slows.", s: { ...upto(4), l4: 1 } },
] });

/* income against induced investment */
const INC = [100, 110, 125, 135, 138], INV = [0, 20, 30, 20, 6];
function barDraw(s) {
  let o = SV.line(60, 160, 740, 160) + SV.line(60, 160, 60, 20) + SV.line(60, 340, 740, 340) + SV.line(60, 340, 60, 200) +
    SV.text(66, 24, "National income ($bn)", "sm") + SV.text(66, 194, "Induced investment ($bn)", "sm");
  INC.forEach((y, i) => {
    const v = s["y" + i], x = 110 + i * 130;
    o += SV.text(x + 30, 360, "Year " + (i + 1), "sm", mid);
    if (v <= 0) return;
    o += g(v, SV.rect(x, 160 - y * 0.85, 60, y * 0.85, "dot1") + SV.text(x + 30, 154 - y * 0.85, y, "sm bd", mid) +
      (i ? SV.rect(x, 340 - INV[i] * 3.6, 60, INV[i] * 3.6, "dot2") + SV.text(x + 30, 334 - INV[i] * 3.6, INV[i], "sm bd", mid) : ""));
  });
  return o;
}
const barBase = { y0: 0, y1: 0, y2: 0, y3: 0, y4: 0 };
const bars = (n) => { const s = {}; for (let i = 0; i < 5; i++) s["y" + i] = i <= n ? 1 : 0; return s; };
Lib.stepper($("#stI"), { w: 780, h: 375, label: "National income rising every year while induced investment rises then falls", base: barBase, draw: barDraw, tween: 700, dwell: 5200, steps: [
  { cap: "<b>Year 1.</b> Income is $100bn.", s: bars(0) },
  { cap: "<b>Year 2.</b> Income rises by $10bn, so induced investment is 2 × 10 = $20bn.", s: bars(1) },
  { cap: "<b>Year 3.</b> Growth speeds up to $15bn. Investment rises to $30bn.", s: bars(2) },
  { cap: "<b>Year 4.</b> Income still rises, but by only $10bn. Investment <b>falls</b> to $20bn.", s: bars(3) },
  { cap: "<b>Year 5.</b> Growth almost stops at $3bn. Investment drops to $6bn, a smaller injection for the multiplier.", s: bars(4) },
] });

/* lab: income follows c of last year's income plus v of last year's change */
function lab1() {
  if (!$("#mc") || !$("#av")) return;
  const c = +$("#mc").value, v = +$("#av").value, A = 100, start = A / (1 - c), end = (A + 20) / (1 - c);
  const ys = [start];
  for (let t = 1; t < 25; t++) {
    const prev = ys[t - 1], before = ys[t - 2] ?? prev;
    ys.push(A + 20 + c * prev + v * (prev - before));
  }
  const peak = Math.max(...ys), lo = start - 10, hi = Math.max(peak, end) + 10;
  const x = (t) => 50 + t * 15, y = (n) => 240 - (n - lo) / (hi - lo) * 210;
  $("#r1").textContent = Lib.fmtN(1 / (1 - c), 2); $("#r2").textContent = "$" + Lib.fmtN(peak, 0) + "bn"; $("#r3").textContent = "$" + Lib.fmtN(end, 0) + "bn";
  $("#rv").textContent = v === 0 ? "Multiplier only: income climbs steadily towards its new level, in smaller and smaller steps." :
    peak > end + 1 ? "The accelerator pushes income past its new level, then investment falls back and income swings before settling: a simple cycle." :
      "The accelerator speeds up the rise in income, but is too weak here to push it past the new level.";
  $("#labA").innerHTML = SV.line(50, 240, 415, 240) + SV.line(50, 240, 50, 20) + SV.text(412, 268, "Years", "sm", { "text-anchor": "end" }) + SV.text(56, 16, "National income ($bn)", "sm") +
    SV.line(50, y(end), 415, y(end), "gr", { "stroke-dasharray": "6 4" }) + SV.text(44, y(end) + 4, Lib.fmtN(end, 0), "sm bd", { "text-anchor": "end" }) + SV.text(44, y(start) + 4, Lib.fmtN(start, 0), "sm bd", { "text-anchor": "end" }) +
    ys.map((n, t) => (t ? SV.line(x(t - 1), y(ys[t - 1]), x(t), y(n), "c2") : "") + SV.circle(x(t), y(n), 3, "dot2")).join("") +
    [0, 6, 12, 18, 24].map((t) => SV.text(x(t), 256, t + 1, "sm", mid)).join("");
}
Lib.slider($("#g1"), { id: "mc", label: "Share of extra income spent at home: ", min: 0.4, max: 0.8, step: 0.05, value: 0.6, fmt: (v) => (+v).toFixed(2), onInput: lab1 });
Lib.slider($("#g2"), { id: "av", label: "Accelerator (v): ", min: 0, max: 0.9, step: 0.1, value: 0.8, fmt: (v) => (+v).toFixed(1), onInput: lab1 });
lab1();

/* chains, evaluation, practise */
Lib.order($("#o1"), { prompt: "Put the combined chain in order, starting with the cut in interest rates.", items: [
  "The central bank cuts interest rates", "Borrowing is cheaper, so spending on consumption and investment rises", "The multiplier raises national income by more than the first rise in spending",
  "Faster growth in demand leaves firms short of capacity", "The accelerator induces further investment", "The extra investment is multiplied into more output and jobs",
], done: "Each link explains the next one." });
Lib.match($("#m1"), { prompt: "Match each context to the most useful evaluation point.", pairs: [
  ["Deep recession", "Idle capital means little need for new investment"],
  ["Full employment", "Extra demand may mainly raise prices"],
  ["Very open economy", "Much extra spending leaks into imports"],
  ["Borrowing to spend more", "Private investment may be crowded out"],
  ["One-off export order", "Firms may not expect demand to last"],
] });
Lib.classify($("#cl1"), { prompt: "Which does each describe?", buckets: [{ label: "Multiplier" }, { label: "Accelerator" }], items: [
  { text: "Builders spend their new wages in local shops", b: 0 }, { text: "A rise in exports raises income by more than the rise itself", b: 0 }, { text: "A high import propensity weakens the effect", b: 0 },
  { text: "A bus firm buys new buses as passenger growth speeds up", b: 1 }, { text: "Machine orders fall although sales are still rising", b: 1 }, { text: "The size depends on the capital-output ratio", b: 1 },
], done: "Injections to income is the multiplier; change in income to investment is the accelerator." });
Lib.calc($("#c1"), { qs: [
  { q: "MPS = 0.2, MRT = 0.1 and MPM = 0.2. What is the multiplier?", a: 2, sol: "1 ÷ 0.5 = <b>2</b>." },
  { q: "Using that multiplier, investment rises by $30m. By how much does national income rise ($m)?", a: 60, sol: "2 × 30 = <b>$60m</b>." },
  { q: "That $60m rise in income has an accelerator of 3. What is induced investment ($m)?", a: 180, sol: "3 × 60 = <b>$180m</b>, in theory and usually spread over time." },
  { q: "Income rises by $40m this year and by $25m next year. With v = 2, by how much does induced investment change ($m, include the sign)?", a: -30, sol: "It goes from 2 × 40 = 80 to 2 × 25 = 50, a change of <b>−$30m</b>." },
] });
Lib.quiz($("#qz1"), { qs: [
  { q: "The accelerator links investment to:", opts: ["the level of saving", "the change in national income", "the level of imports", "the rate of tax"], a: 1, why: "Induced investment = v × ΔY." },
  { q: "Income is rising, but more slowly than last year. The accelerator predicts that induced investment will:", opts: ["rise", "fall", "stay the same", "equal the multiplier"], a: 1, why: "A smaller change in income needs less new capital." },
  { q: "Which is most likely to weaken the accelerator?", opts: ["Firms working at full capacity", "Large amounts of spare capacity", "Confident expectations", "Easy access to finance"], a: 1, why: "Idle capital can meet the extra demand." },
  { q: "Which raises the multiplier and so strengthens the interaction?", opts: ["A higher MPM", "A lower MPW", "A higher marginal rate of tax", "A higher MPS"], a: 1, why: "Fewer leakages mean more is re-spent." },
] });
Lib.cards($("#fc1"), { cards: [
  ["Multiplier", "The change in national income divided by the initial change in injections."],
  ["Accelerator", "The principle that induced investment depends on the change in national income."],
  ["Capital-output ratio", "The value of capital needed to produce one unit of output a year."],
  ["Induced investment", "Investment caused by a change in income or demand."],
  ["Autonomous investment", "Investment that does not depend on changes in income."],
  ["Trade cycle", "The fluctuation of output around its long-run trend."],
] });
