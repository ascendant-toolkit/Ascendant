"""Adds modern-format (Paper 4, 20 mark) multiplier questions with diagrams to the 9.1.1 multiplier page.
Run: python3 tools/artifact-kit/mk_mult_exam.py   (idempotent; edits artifacts_src/the-multiplier and cf2.body.html)."""
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
FILES = [ROOT / "artifacts_src/the-multiplier/index.html", ROOT / "tools/artifact-kit/cf2.body.html"]
MARK = "<!-- p4 multiplier essays -->"
OX, OY, S = 58, 282, 2.6


def P(x, y):
    return OX + S * x, OY - S * y


def svg_open(label):
    return (f'<svg viewBox="0 0 410 330" role="img" aria-label="{label}" style="max-width:480px;width:100%;height:auto;'
            'font:11px var(--sans);color:var(--ink)">')


def axes(xl, yl):
    x1, y1 = P(105, 0)
    x0, y0 = P(0, 105)
    return (f'<line x1="{OX}" y1="{OY}" x2="{x1}" y2="{OY}" stroke="var(--ink)" stroke-width="1.6"/>'
            f'<line x1="{OX}" y1="{OY}" x2="{OX}" y2="{y0}" stroke="var(--ink)" stroke-width="1.6"/>'
            f'<text x="{(OX + x1) / 2}" y="{OY + 36}" text-anchor="middle" fill="currentColor">{xl}</text>'
            f'<text transform="translate(14,{(OY + y0) / 2}) rotate(-90)" text-anchor="middle" fill="currentColor">{yl}</text>')


def line(a, b, x0, x1, col, dash="", w=2.4):
    p, q = P(x0, a + b * x0), P(x1, a + b * x1)
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<line x1="{p[0]:.1f}" y1="{p[1]:.1f}" x2="{q[0]:.1f}" y2="{q[1]:.1f}" stroke="{col}" stroke-width="{w}"{d}/>'


def txt(x, y, s, col="currentColor", anchor="start", bold=False):
    wt = ' font-weight="700"' if bold else ""
    return (f'<text x="{x:.1f}" y="{y:.1f}" fill="{col}" text-anchor="{anchor}"{wt} '
            f'style="paint-order:stroke;stroke:var(--surface);stroke-width:4px">{s}</text>')


def guide(x, ytop, label, y_label_off=14):
    a, b = P(x, 0), P(x, ytop)
    return (f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="var(--muted)" stroke-dasharray="4 4"/>'
            + txt(a[0], a[1] + y_label_off, label, anchor="middle"))


def hguide(y, xr, label):
    a, b = P(0, y), P(xr, y)
    return (f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="var(--muted)" stroke-dasharray="4 4"/>'
            + txt(a[0] - 5, a[1] + 4, label, anchor="end"))


def varrow(x, y1, y2, col, label, left=True):
    a, b = P(x, y1), P(x, y2)
    s = (f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="{col}" stroke-width="2.4"/>'
         f'<path d="M{a[0]-4:.1f} {a[1]-(7 if y2>y1 else -7):.1f} L{a[0]:.1f} {a[1]:.1f} L{a[0]+4:.1f} {a[1]-(7 if y2>y1 else -7):.1f}" fill="none" stroke="{col}" stroke-width="2"/>'
         f'<path d="M{b[0]-4:.1f} {b[1]+(7 if y2>y1 else -7):.1f} L{b[0]:.1f} {b[1]:.1f} L{b[0]+4:.1f} {b[1]+(7 if y2>y1 else -7):.1f}" fill="none" stroke="{col}" stroke-width="2"/>')
    mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
    return s + txt(mx - 8 if left else mx + 8, my + 4, label, col, "end" if left else "start", True)


def harrow(x1, x2, y, col, label):
    a, b = P(x1, y), P(x2, y)
    d = 1 if x2 > x1 else -1
    return (f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="{col}" stroke-width="2.2"/>'
            f'<path d="M{b[0]-7*d:.1f} {b[1]-4:.1f} L{b[0]:.1f} {b[1]:.1f} L{b[0]-7*d:.1f} {b[1]+4:.1f}" fill="none" stroke="{col}" stroke-width="2"/>'
            + txt((a[0] + b[0]) / 2, a[1] - 7, label, col, "middle", True))


ACC, RED, GRN = "var(--accent)", "var(--bad)", "var(--good)"


def cross_deflationary():
    # AE0 = 20 + 0.6Y (equilibrium 50), full employment 70, AE1 = 28 + 0.6Y (equilibrium 70)
    s = svg_open("Keynesian cross showing a deflationary gap: AE0 is below the 45 degree line at full employment income, and a rise in injections shifts AE up to AE1")
    s += axes("National income / output (Y)", "Planned aggregate expenditure (AE)")
    s += line(0, 1, 0, 100, "var(--ink)", w=1.8) + txt(*P(77, 99), "45° line (AE = Y)")
    s += line(20, 0.6, 0, 100, ACC) + txt(*P(2, 20 + 0.6 * 2 - 7), "AE₀", ACC, bold=True)
    s += line(28, 0.6, 0, 100, GRN, "6 4") + txt(*P(2, 28 + 0.6 * 2 + 3), "AE₁", GRN, bold=True)
    s += guide(50, 50, "Y<tspan dy='3' font-size='8'>e</tspan>") + guide(70, 70, "Y<tspan dy='3' font-size='8'>fe</tspan>")
    s += varrow(70, 62, 70, RED, "Deflationary gap", left=False)
    s += harrow(50, 70, 8, "var(--ink)", "ΔY = gap × k")
    return s + "</svg>"


def cross_inflationary():
    # AE1 = 32 + 0.6Y (equilibrium 80), full employment 60, AE2 = 24 + 0.6Y (equilibrium 60)
    s = svg_open("Keynesian cross showing an inflationary gap: AE1 is above the 45 degree line at full employment income, and a fall in injections shifts AE down to AE2")
    s += axes("National income / output (Y)", "Planned aggregate expenditure (AE)")
    s += line(0, 1, 0, 100, "var(--ink)", w=1.8) + txt(*P(77, 99), "45° line (AE = Y)")
    s += line(32, 0.6, 0, 100, RED) + txt(*P(2, 32 + 0.6 * 2 + 3), "AE₁", RED, bold=True)
    s += line(24, 0.6, 0, 100, GRN, "6 4") + txt(*P(2, 24 + 0.6 * 2 - 7), "AE₂", GRN, bold=True)
    s += guide(60, 68, "Y<tspan dy='3' font-size='8'>fe</tspan>") + guide(80, 80, "Y<tspan dy='3' font-size='8'>1</tspan>")
    s += varrow(60, 60, 68, RED, "Inflationary gap", left=True)
    s += harrow(80, 60, 8, "var(--ink)", "ΔY = gap × k")
    return s + "</svg>"


def cross_slopes():
    # same rise in injections (5): steep AE (MPW 0.2, k = 5) and flat AE (MPW 0.5, k = 2)
    s = svg_open("Keynesian cross comparing a steep AE line, with a large multiplier, and a flatter AE line, with a small multiplier, after the same rise in injections")
    s += axes("National income / output (Y)", "Planned aggregate expenditure (AE)")
    s += line(0, 1, 0, 100, "var(--ink)", w=1.8) + txt(*P(77, 99), "45° line (AE = Y)")
    s += line(10, 0.8, 0, 100, ACC, w=1.8) + line(15, 0.8, 0, 100, ACC, "6 4")
    s += line(10, 0.5, 0, 100, RED, w=1.8) + line(15, 0.5, 0, 100, RED, "6 4")
    s += txt(*P(3, 10 + 0.8 * 3 + 15), "Steep AE (k = 5)", ACC, bold=True) + txt(*P(40, 10 + 0.5 * 40 - 12), "Flatter AE (k = 2)", RED, bold=True)
    s += guide(50, 50, "Y<tspan dy='3' font-size='8'>a</tspan>") + guide(75, 75, "Y<tspan dy='3' font-size='8'>a'</tspan>")
    s += guide(20, 20, "Y<tspan dy='3' font-size='8'>b</tspan>") + guide(30, 30, "Y<tspan dy='3' font-size='8'>b'</tspan>")
    return s + "</svg>"


def jw_graph():
    # W = 0.4Y; J0 = 20 (equilibrium 50), J1 = 28 after lower interest rates (equilibrium 70), full employment 85
    s = svg_open("Injections and withdrawals graph: a fall in interest rates shifts injections up from J0 to J1, so equilibrium income rises from Y0 to Y1")
    s += axes("National income / output (Y)", "Injections (J) and withdrawals (W)")
    s += line(0, 0.4, 0, 100, "var(--ink)", w=2.2) + txt(*P(92, 0.4 * 92 + 6), "W", bold=True)
    s += line(20, 0, 0, 100, ACC) + txt(*P(94, 20 + 5), "J", ACC, bold=True)
    s += line(28, 0, 0, 100, GRN, "6 4") + txt(*P(94, 28 + 5), "J", GRN, bold=True)
    s += txt(*P(4, 20 + 5), "J₀", ACC, bold=True) + txt(*P(4, 28 + 5), "J₁", GRN, bold=True)
    s += guide(50, 20, "Y₀") + guide(70, 28, "Y₁") + guide(85, 34, "Y<tspan dy='3' font-size='8'>fe</tspan>")
    s += hguide(20, 50, "") + hguide(28, 70, "")
    s += harrow(50, 70, 8, "var(--ink)", "ΔY = ΔJ × k")
    return s + "</svg>"


def adas():
    # AD/AS with a deflationary gap, for the 2026 mark scheme which accepts an AD/AS diagram
    import math
    ox, oy, w, h = 58, 282, 270, 250
    def f(x, y):
        return ox + w * x / 100, oy - h * y / 100
    def sras(Y):
        return 20 if Y < 40 else 20 + 60 * ((min(Y, 99) - 40) / 60) ** 3
    s = svg_open("AD and AS diagram showing a deflationary gap: AD0 meets SRAS at income Ye, below full employment income Yfe, and an increase in AD to AD1 closes the gap")
    s += f'<line x1="{ox}" y1="{oy}" x2="{ox+w+10}" y2="{oy}" stroke="var(--ink)" stroke-width="1.6"/><line x1="{ox}" y1="{oy}" x2="{ox}" y2="{oy-h-10}" stroke="var(--ink)" stroke-width="1.6"/>'
    s += txt(ox + w / 2, oy + 36, "Real national output (real GDP)", anchor="middle") + f'<text transform="translate(14,{oy-h/2}) rotate(-90)" text-anchor="middle" fill="currentColor">Price level</text>'
    pts = " ".join("%.1f,%.1f" % f(Y, sras(Y)) for Y in range(2, 99, 2))
    s += f'<polyline points="{pts}" fill="none" stroke="var(--ink)" stroke-width="2.4"/>' + txt(*f(88, sras(88) - 6), "SRAS", bold=True)
    for c, col, lab in ((68 + 0.6 * 50, ACC, "AD₀"), (68 + 0.6 * 50 + 14, GRN, "AD₁")):
        # AD: P = c - 0.6Y, passes through (50, sras(50)) for AD0
        pass
    p50 = sras(50)
    c0 = p50 + 0.6 * 50
    p70 = sras(70)
    c1 = p70 + 0.6 * 70
    for c, col, lab in ((c0, ACC, "AD₀"), (c1, GRN, "AD₁")):
        a, b = f(8, c - 0.6 * 8), f(96, c - 0.6 * 96)
        d = ' stroke-dasharray="6 4"' if lab == "AD₁" else ""
        s += f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="{col}" stroke-width="2.4"{d}/>' + txt(a[0] - 4, a[1] - 5, lab, col, bold=True)
    for Y, lab in ((50, "Y<tspan dy='3' font-size='8'>e</tspan>"), (70, "Y<tspan dy='3' font-size='8'>fe</tspan>")):
        a, b = f(Y, 0), f(Y, sras(Y))
        s += f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="var(--muted)" stroke-dasharray="4 4"/>' + txt(a[0], a[1] + 14, lab, anchor="middle")
    a, b = f(50, 8), f(70, 8)
    s += f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="{RED}" stroke-width="2.2"/>' + txt((a[0] + b[0]) / 2, a[1] - 6, "Deflationary gap", RED, "middle", True)
    return s + "</svg>"


def figure(svg, cap):
    return f'<figure style="margin:10px 0;text-align:center">{svg}<figcaption class="note">{cap}</figcaption></figure>'


def mk(cls, t, text):
    return f'<span class="mk {cls}" data-t="{t}">{text}</span>'


def p(*spans):
    return "<p>" + " ".join(spans) + "</p>"


def ul(items):
    return "<ul>" + "".join(f"<li>{i}</li>" for i in items) + "</ul>"


def eq(src, marks, q, wants, plan, answer, scores, past=True):
    head = f"{src} " if past else "Practice (not a past paper question) "
    return (f'<details class="eq"><summary>{head}<span class="mark">{marks}</span> {q}</summary><div class="body">\n'
            f'<div class="tip"><b class="h">What the mark scheme wants</b>{ul(wants)}</div>\n'
            f'<div class="tip"><b class="h">Plan</b>{plan}</div>\n'
            '<div class="key"><span class="k"><i></i>K</span><span class="a"><i></i>A</span><span class="n"><i></i>N</span><span class="e"><i></i>E</span></div>\n'
            f'<div class="ans">{answer}</div>\n'
            f'<div class="tip"><b class="h">How this scores</b>{scores}</div>\n</div></details>\n')


def build(letter="B"):
    d_def = figure(cross_deflationary(), "Diagram A: the Keynesian 45° diagram with a deflationary gap. The vertical distance at Yfe is the gap; the rise in income is the gap multiplied by the multiplier.")
    d_adas = figure(adas(), "Diagram B: the same gap on an AD and AS diagram. The mark scheme also credits this diagram.")
    d_inf = figure(cross_inflationary(), "Diagram C: the Keynesian 45° diagram with an inflationary gap. A fall in injections equal to the vertical gap moves equilibrium back to Yfe.")
    d_slope = figure(cross_slopes(), "Diagram D: the same rise in injections raises income by more when the AE line is steeper (low MPW) than when it is flatter (high MPW).")
    d_jw = figure(jw_graph(), "Diagram E: the injections and withdrawals graph. A fall in interest rates raises injections (J₀ to J₁), so income rises by the multiplier from Y₀ to Y₁.")

    q1 = eq("May/June 2026 · 9708/44 · Q4", "20 marks",
        "Knowledge of both the multiplier and the accelerator enable a government to implement effective fiscal policies to close a deflationary gap. Evaluate this statement.",
        ["Explain a deflationary gap using full employment income and equilibrium income, and use a diagram (a 45° diagram or an AD and AS diagram).",
         "Explain the multiplier and the accelerator, with the formulae, and how each works after a rise in government spending or a cut in taxes.",
         "Analyse the effect on national income, output, prices and employment.",
         "Evaluation: the policy depends on accurate estimates of the MPC, potential income and actual income; government failure and forecasting errors; time lags; confidence and interest rates; supply shocks; borrowing to fund the deficit; a changing MPC."],
        "Define the gap with Diagram A. Use the multiplier to size the injection. Add the accelerator as induced investment. Show Diagram B for prices and employment. Then four evaluation points, and a judgement on whether knowledge is enough.",
        p(mk("k", "K", "A deflationary gap exists when equilibrium national income is below the full employment level of income, because planned aggregate expenditure is too low to use all resources. In Diagram A equilibrium is at Y<sub>e</sub>, where AE<sub>0</sub> crosses the 45° line, but full employment income is Y<sub>fe</sub>. At Y<sub>fe</sub>, AE<sub>0</sub> is below the 45° line, and this vertical distance is the deflationary gap: the extra injection needed to raise AE so that equilibrium reaches Y<sub>fe</sub>."))
        + d_def
        + p(mk("n", "N", "The multiplier tells the government how large the injection must be. The multiplier is 1 ÷ MPW, where MPW = MPS + MRT + MPM. If income must rise by $20bn and the multiplier is 2.5, the government needs to inject only $20bn ÷ 2.5 = $8bn, which is the vertical gap. A rise in government spending of $8bn shifts AE up to AE<sub>1</sub>, and repeated rounds of spending raise income by 2.5 × $8bn = $20bn, so equilibrium moves to Y<sub>fe</sub>. A tax cut works too, but part of it is saved, so the first-round effect is smaller and a larger tax cut is needed."))
        + p(mk("n", "N", "The accelerator links investment to the rate of change of income: when income rises, firms need more capital, so induced investment rises by more than the rise in income, by the capital-output ratio times the change in income. This extra investment is a further injection, so AE may rise by more than the multiplier alone suggests, and a smaller fiscal injection could be enough. Diagram B shows the effect on prices and employment: AD shifts from AD<sub>0</sub> to AD<sub>1</sub>, output rises towards Y<sub>fe</sub> and unemployment falls, and because there is spare capacity the price level rises only slightly."))
        + d_adas
        + p(mk("e", "E", "However, knowing the formulae is not enough. The injection is only right if the MPC, Y<sub>e</sub> and Y<sub>fe</sub> are estimated accurately, and potential output is hard to measure. If the multiplier is overestimated, the injection is too small and part of the gap remains; if it is underestimated, the economy may overshoot Y<sub>fe</sub> and create an inflationary gap. The accelerator is less reliable than the multiplier: investment depends on confidence and interest rates, and when income growth slows, induced investment can fall sharply, so the extra investment may be temporary."))
        + p(mk("e", "E", "Time lags in decisions and spending mean conditions may have changed by the time the policy works, and a supply shock could change Y<sub>fe</sub>. If the government borrows to fund the deficit, higher interest rates may crowd out private investment and reduce the effect. Overall, knowledge of the multiplier and accelerator is necessary to size the policy and anticipate the effect, but it is not sufficient, so it enables effective policy only to a limited extent: it works best when there is clear spare capacity, forecasts are reliable and confidence is stable.")),
        "<b>AO1 and AO2 (Table A, 14):</b> the gap, both formulae, the injection calculation and the accelerator mechanism, with two correct labelled diagrams, would reach Level 3. <b>AO3 (Table B, 6):</b> four conditions, each explained, and a judgement that answers the statement, would reach E2.")

    q2 = eq("May/June 2026 · 9708/41 and 43 · Q4", "20 marks",
        "Due to the multiplier process, governments conducting an expansionary fiscal policy do not need to increase spending by the full amount of the negative output gap to bring output to its full employment level. Evaluate this statement.",
        ["Define a negative output gap (actual output below potential), full employment and expansionary fiscal policy; government spending is an injection and a component of AD.",
         "The multiplier formula and the rounds of spending, so that income rises by more than the injection; examples of what the government might spend on.",
         "A diagram: an AD and AS diagram with more than one shift in AD, or one shift with an explanation that the rise is more than the spending (the 45° diagram shows this directly).",
         "Evaluation: the multiplier may not be reliable, so spending may be too small or overshoot and cause inflation; government spending is a small part of AD."],
        "Use Diagram A: the gap in income is 20, the multiplier is 2.5, so the spending needed is 20 ÷ 2.5 = 8. Then evaluate the size of the multiplier, leakages, spare capacity, lags and borrowing. See the full worked answer on the 9.1 worked essays page.",
        p(mk("k", "K", "A negative output gap exists when actual output is below potential output, so the economy is below full employment and has cyclical unemployment. Expansionary fiscal policy raises government spending (an injection and a component of AD) or cuts taxes. In Diagram A, equilibrium income Y<sub>e</sub> is $20bn below Y<sub>fe</sub>."))
        + p(mk("n", "N", "Because of the multiplier, the spending needed is not the full $20bn. Government spending becomes income for firms and workers, who spend a share of it (the MPC), which becomes more income for others. With MPW = 0.4 the multiplier is 1 ÷ 0.4 = 2.5, so a rise in G of $8bn shifts AE up by $8bn (the vertical gap in Diagram A) and raises income by 2.5 × $8bn = $20bn. The government needs to spend only the vertical gap, not the full gap in income. An AD and AS diagram shows the same idea with more than one shift in AD, but the shifts add up to more than the original spending."))
        + p(mk("e", "E", "However, the statement is true only if the multiplier is at least as large as estimated. Leakages into saving, taxes and imports reduce it, and it could be smaller in an open economy with a high MPM or if households save much of the extra income. If the government assumes 2.5 but the real multiplier is 1.5, the gap remains; if it is much higher, the economy overshoots and inflation rises. Government spending is also a small part of AD, so a small injection may have little effect. Borrowing to fund the spending may crowd out private investment, and time lags may mean the gap has changed."))
        + p(mk("e", "E", "Overall, the statement is largely true in principle when there is spare capacity, because the multiplier means that the injection needed is a fraction of the gap, but how much smaller depends on an uncertain estimate, so governments need to monitor the effect and adjust.")),
        "Mark scheme points were summarised in our own words. A full model answer with diagrams and a line-by-line score is on the <b>Two Paper 4 Essays on 9.1</b> page.")

    q3 = eq("May/June 2025 · 9708/42 · Q4", "20 marks",
        "With the help of an injections and withdrawals graph, assess the impact of a decrease in interest rates on the level of employment in an economy.",
        ["Explain injections, withdrawals and the level of employment; describe the circular flow between sectors.",
         "A correctly labelled injections and withdrawals graph is needed. Without one the answer is capped at Level 2 (8 marks), and so is a general monetary policy answer with no link to the graph.",
         "Analysis through the components of AD, then the link from higher expenditure to income, output and employment, with credit for the multiplier and accelerator. No credit for other policies, such as fiscal or supply-side policy.",
         "Evaluation: inflation near full employment, depreciation raising import costs, house price inflation, the cause of unemployment (structural unemployment responds less), the MPC and MPS, time lags, and the size of the multiplier and accelerator."],
        "Define J and W. Show Diagram E with J shifting up. Explain C, I and X minus M. Use the multiplier, then employment. Evaluate with inflation, structural unemployment, MPC and lags.",
        p(mk("k", "K", "Injections (J = I + G + X) are additions to the circular flow of income; withdrawals (W = S + T + M) are leakages. Equilibrium income is where J = W. Employment depends on output: when firms produce more, they need more workers, so cyclical unemployment falls as income rises."))
        + p(mk("n", "N", "A decrease in interest rates reduces the cost of borrowing and the reward for saving. Firms find that more investment projects are profitable, so investment (I) rises, which raises injections. Households save less and borrow more, so consumption rises (a fall in the savings withdrawal), and a lower rate may reduce the value of the currency, raising exports and lowering imports (a higher X minus M). In Diagram E, J shifts up from J<sub>0</sub> to J<sub>1</sub>, so J is greater than W at Y<sub>0</sub>, and income rises until J = W again at Y<sub>1</sub>."))
        + d_jw
        + p(mk("n", "N", "The rise in income is a multiple of the rise in injections: with W = 0.4Y the multiplier is 2.5, so an increase in J of $8bn raises income by $20bn. Higher income and output mean firms need more labour, so employment rises, and induced investment from the accelerator may add to the effect."))
        + p(mk("e", "E", "However, the effect depends on several factors. If the economy is already close to full employment, extra demand may cause inflation more than jobs. A fall in the exchange rate raises import prices, which may cause cost-push inflation, and cheap borrowing could raise house prices. If unemployment is structural, lower rates do little, because the unemployed do not have the skills that are needed. The size of the multiplier depends on the MPS and MPM, and confidence matters: if firms expect weak demand, they may not invest even at lower rates. There are also time lags of 18 to 24 months."))
        + p(mk("e", "E", "Overall, lower interest rates are likely to raise employment when unemployment is cyclical and there is spare capacity, mainly through the multiplier, but the effect could be small or inflationary in other conditions.")),
        "<b>Cap:</b> no injections and withdrawals graph means Level 2 at most. With Diagram E, three components of J, the multiplier and four explained evaluation points, this reaches Level 3 and E2.")

    q4 = eq("", "20 marks",
        "A high multiplier makes it easier for a government to close an inflationary gap. Evaluate this statement.",
        ["Use the 45° diagram: the inflationary gap is the vertical distance between AE and the 45° line at full employment income.",
         "Link the multiplier to the size of the fall in injections needed, and say what a high multiplier means for errors and shocks.",
         "Evaluation: accurate estimates, time lags, the political cost of cuts, price changes (AD and AS), alternative policies, and the open economy."],
        "Define the gap. Show Diagram C. Size the fall in injections with the multiplier. Then both sides of 'easier': a smaller cut, but larger errors and swings. Conclude.",
        p(mk("k", "K", "An inflationary gap exists when equilibrium income is above the full employment level of income because aggregate expenditure is too high. In Diagram C, AE<sub>1</sub> crosses the 45° line at Y<sub>1</sub>, beyond Y<sub>fe</sub>. At Y<sub>fe</sub>, AE<sub>1</sub> is above the 45° line, and this vertical distance is the inflationary gap: the amount by which injections need to fall (or withdrawals rise) to bring equilibrium back to Y<sub>fe</sub>."))
        + d_inf
        + p(mk("n", "N", "The multiplier links the gap to the change in income. If the vertical gap is $8bn and the multiplier is 2.5, a cut in government spending of $8bn shifts AE down to AE<sub>2</sub> and reduces income by $20bn, from Y<sub>1</sub> back to Y<sub>fe</sub>. With a higher multiplier, say 5, income would fall by $40bn for the same cut, so a smaller cut is enough to remove a given excess in income. This is why a high multiplier could make it easier to close the gap: the government needs a smaller contractionary policy."))
        + p(mk("e", "E", "However, a high multiplier also makes the outcome more sensitive to errors. If the government misjudges the multiplier or the gap, a cut that is slightly too large could push income below Y<sub>fe</sub> and create a deflationary gap with unemployment, and the same high multiplier also magnifies shocks from private investment or exports, so the economy is less stable. The multiplier is hard to measure and changes over time, so the sizing of the policy is uncertain."))
        + p(mk("e", "E", "In practice, excess demand in an economy near full employment shows up as higher prices more than output (on an AD and AS diagram), time lags delay the effect, and cuts in spending or higher taxes are politically unpopular and may fall on groups that need services. The alternative of raising interest rates is faster and needs no vote. An open economy with a high MPM has a smaller multiplier, so a larger cut would be needed. Overall, a high multiplier makes it easier in terms of the size of the cut, but not easier in terms of accuracy and stability, so the statement is only partly true.")),
        "<b>Our own practice question.</b> Estimated Level 3 and E2: the 45° diagram with the vertical gap, the multiplier calculation, and a balanced argument that a high multiplier helps on size but hurts on accuracy.", past=False)

    q5 = eq("", "20 marks",
        "Assess the importance of the size of the multiplier for the effectiveness of an expansionary fiscal policy in a small open economy.",
        ["Explain the multiplier and its determinants: MPS, MRT and MPM, with the formula 1 ÷ MPW.",
         "Use a 45° diagram to compare a steeper and a flatter AE line after the same rise in government spending.",
         "Assess why a small open economy has a high MPM and a small multiplier, and the effect on the policy.",
         "Evaluation: spare capacity, crowding out, the exchange rate, import content of spending, confidence, lags."],
        "Define k = 1 ÷ MPW. Show Diagram D. Explain why a high MPM flattens AE. Then evaluate with spare capacity, import content, the exchange rate and lags. Conclude on how important size is.",
        p(mk("k", "K", "The multiplier is the change in national income divided by the change in injections, k = 1 ÷ MPW, where MPW = MPS + MRT + MPM. A small open economy imports a large share of what it buys, so its MPM is high, and the multiplier tends to be small."))
        + d_slope
        + p(mk("n", "N", "Diagram D shows two economies with the same rise in government spending of 5. In the economy with a low MPW (0.2), the AE line is steep and the multiplier is 5, so income rises by 25, from Y<sub>a</sub> to Y<sub>a</sub>'. In the economy with a high MPW (0.5), because of imports, the AE line is flatter and the multiplier is 2, so income rises by only 10, from Y<sub>b</sub> to Y<sub>b</sub>'. A small open economy is more like the second case, because much of each round of spending leaks abroad to buy imports, so the same fiscal injection raises income and employment by less, and more spending is needed to close a gap."))
        + p(mk("e", "E", "However, the size of the multiplier is not the only thing that matters. If there is a lot of spare capacity, output rises in line with the multiplier, but near full employment the extra spending mostly raises prices, so a high multiplier is less valuable. The government can raise the effect by spending on domestic goods and services with a low import content, such as construction, so the effective MPM is lower. Borrowing may crowd out private investment, and a rise in the exchange rate from higher demand may reduce exports. Lags and confidence also matter."))
        + p(mk("e", "E", "Overall, the size of the multiplier is important because it decides how big the injection must be and how much leaks abroad, but it is one of several conditions: it matters most when there is spare capacity and when spending goes to domestic producers, and less when the economy is near full employment.")),
        "<b>Our own practice question.</b> Estimated Level 3 and E2: the formula and determinants, a correct comparison of two AE slopes in Diagram D, and conditions on spare capacity and import content.", past=False)

    return ('\n' + MARK + '\n  <h2>{letter} · Paper 4 essays on the multiplier and the gaps (20 marks)</h2>\n'
            '  <p>Paper 4 essays are 20 marks: 14 for knowledge, application and analysis (Table A) and 6 for evaluation (Table B). The first three questions are real, reworded from June 2025 and June 2026, and the last two are our own practice questions in the same style. Every answer includes the diagram the mark scheme looks for: the Keynesian 45° diagram for inflationary and deflationary gaps, an AD and AS diagram where it is credited, and the injections and withdrawals graph where it is required.</p>\n'
            + q1 + q2 + q3 + q4 + q5).replace("{letter}", letter)


GAPS = [ROOT / "artifacts_src/equilibrium-full-employment-gaps/index.html", ROOT / "tools/artifact-kit/sy913.body.html"]


def gaps():
    block = build("A")
    for f in GAPS:
        t = f.read_text(encoding="utf-8")
        if MARK in t:
            print("already present:", f.name)
            continue
        a, b = "  <h2>A · Written questions (reworded)</h2>", "  <h2>B · Multiple choice questions</h2>"
        assert t.count(a) == 1 and t.count(b) == 1, f
        t = t.replace(a, block + "  <h2>B · Earlier-format questions (May/June 2020, reworded)</h2>")
        t = t.replace(b, "  <h2>C · Multiple choice questions</h2>")
        t = t.replace("tested as a short written explanation on Paper 4 (with a diagram)", "tested in Paper 4 essays (20 marks, with a diagram)")
        t = t.replace("One Paper 4 essay and one multiple choice question are below, with practice questions of our own.",
                      "Five Paper 4 essays in the current 20 mark format come first, then the May/June 2020 questions (earlier format), multiple choice questions and practice questions of our own.")
        row = "    <tr><td>Essay parts, 12 and 13 marks</td>"
        assert row in t
        t = t.replace(row, "    <tr><td>Essay, 20 marks (Paper 4)</td><td>3 questions, plus 2 practice</td><td>May/June 2025 (42); May/June 2026 (41, 43, 44)</td></tr>\n" + row)
        f.write_text(t, encoding="utf-8")
        print("updated", f.name)


def main():
    gaps()
    block = build()
    for f in FILES:
        t = f.read_text(encoding="utf-8")
        if MARK in t:
            print("already present:", f.name)
            continue
        old_h = "  <h2>B · Practice question with a model answer</h2>"
        assert t.count(old_h) == 1, f
        t = t.replace(old_h, block + "  <h2>C · Practice question with a model answer</h2>")
        t = t.replace("<h2>C · Multiple choice questions (Paper 3)</h2>", "<h2>D · Multiple choice questions (Paper 3)</h2>")
        t = t.replace("(2020 to 2025)", "(2020 to June 2026)")
        row = "    <tr><td>Data response part, 4 marks</td><td>1</td><td>Oct/Nov 2024 (41)</td></tr>"
        if row in t:
            t = t.replace(row, row + "\n    <tr><td>Essay, 20 marks (Paper 4)</td><td>3 questions, plus 2 practice</td><td>May/June 2025 (42); May/June 2026 (41, 43, 44)</td></tr>")
        f.write_text(t, encoding="utf-8")
        print("updated", f.name)


if __name__ == "__main__":
    main()
