"""A Level Economics unit 4 classroom posters. Run: python3 tools/posters/unit_4.py [4.3 ...]
Writes artifacts_src/ae-poster-4-n/ and local PDF/PNG copies in Media/Posters/."""
import sys

from diagrams import graphs
from poster_grid import *

AD, AS = (0.88, -0.8), (0.1, 0.8)
AD_LOW, AD_HIGH = (0.74, -0.8), (1.0, -0.8)
AS_LEFT, AS_RIGHT = (0.26, 0.8), (-0.06, 0.8)


def adas(ad=(AD, None), sras=(AS, None)):
    """AD/SRAS equilibrium; give a second curve to show a shift and the new equilibrium."""
    def fn(p):
        d0, d1 = ad
        s0, s1 = sras
        p.curve(d0, "AD1" if d1 else "AD", BLUE, 0.08, 0.84)
        p.curve(s0, "AS1" if s1 else "AS", GREEN, 0.08, 0.84)
        if d1:
            p.curve(d1, "AD2", RED, 0.08, 0.84)
        if s1:
            p.curve(s1, "AS2", RED, 0.08, 0.84)
        p.guide(*p.meet(d0, s0), "Y1", "P1")
        if d1 or s1:
            p.guide(*p.meet(d1 or d0, s1 or s0), "Y2", "P2")
    return fn


def lras_vertical(p):
    for u, name, colour in ((0.45, "LRAS1", GREEN), (0.68, "LRAS2", RED)):
        p.seg((u, 0), (u, 0.88), colour)
        p.label(u, 0.92, name, colour, 18, "middle")
    p.curve(AD, "AD", BLUE)
    for u, y, price in ((0.45, "Y1", "P1"), (0.68, "Y2", "P2")):
        p.guide(u, AD[0] + AD[1] * u, y, price)


def keynesian(p):
    x0, y0 = p.xy(0.04, 0.18)
    cx, cy = p.xy(0.7, 0.18)
    ex, ey = p.xy(0.74, 0.55)
    tx, ty = p.xy(0.74, 0.9)
    svg.append(f'<path d="M {x0} {y0} L {p.xy(0.34, 0.18)[0]} {y0} Q {cx} {cy} {ex} {ey} L {tx} {ty}" fill="none" stroke="{GREEN}" stroke-width="4"/>')
    p.label(0.78, 0.86, "LRAS", GREEN, 18)
    p.label(0.06, 0.07, "spare capacity", MUTED, 17)
    p.seg((0.74, 0), (0.74, 0.55), MUTED, 1.8, True)
    p.label(0.74, -0.1, "Yf", INK, 17, "middle")


def measures(x, y, w, k=1):
    steps = [("GDP", "output produced within the country", "500"),
             ("GNI", "add net primary income from abroad (+20)", "520"),
             ("NNI", "subtract depreciation (−40)", "480")]
    for i, (name, how, value) in enumerate(steps):
        top = y + 10 + i * 100
        rect(x, top, w, 76, PAPER, BLUE, 10)
        text(x + 22, top + 49, name, 32, BLUE, True)
        text(x + 130, top + 46, how, 23)
        text(x + w - 22, top + 49, value, 30, BLUE, True, "end")
        if i:
            arrow(x + 60, top - 22, x + 60, top - 2, BLUE, 5)
    return y + 310


def p41():
    return poster("ae-poster-4-1", "4.1", "National Income Statistics",
                  "GDP, GNI and NNI on one sheet, for A4 or A3.", [
        (3.4, [(1, "1  Meaning and the three measures", "4.1.1 · 4.1.2", BLUE, [
            para("National income: the total income, or value of output, of an economy over a period.", 21, INK, True),
            drawing(312, measures),
            para("Figures in billions, as a worked example.", 18, MUTED, False, True)])]),
        (2.9, [(1, "2  Market prices to basic prices", "4.1.3", PURPLE, [
            boxed("Basic = market − indirect taxes + subsidies", PURPLE, 21),
            para("Example: 500 − 60 + 10 = 450", 21, INK, True, True),
            para("Taxes raise the market price above what producers receive; subsidies lower it.", 19)]),
               (1, "3  Gross to net", "4.1.4", GREEN, [
            boxed("Net = gross − depreciation", GREEN, 21),
            para("Example: 520 − 40 = 480", 21, INK, True, True),
            para("Depreciation (capital consumption) is the capital worn out or made obsolete during the period.", 19)])]),
        (3, [(1, "4  Using the figures", "4.1.2", AMBER, [
            columns([("Compare fairly", AMBER, ["Use real figures to remove inflation.", "Use per head figures to allow for population.", "Use a common currency across countries."]),
                     ("What may be missed", RED, ["Unpaid work in the home.", "Informal and illegal activity.", "Self-provided output."]),
                     ("What it hides", PURPLE, ["How income is shared.", "Hours worked and leisure.", "Environmental damage."])], 20)])]),
    ], ["Show each step of a calculation and give units.",
        "A rise in national income does not necessarily mean everyone is better off."])


def circular(x, y, w, k=1):
    mid = x + w / 2
    left, right = mid - 280, mid + 100  # household and firm boxes
    for bx, name in ((left, "HOUSEHOLDS"), (right, "FIRMS")):
        rect(bx, y + 120, 180, 130, BLUE)
        text(bx + 90, y + 193, name, 23, "#fff", True, "middle")
    arrow(mid - 100, y + 150, mid + 100, y + 150, GREEN, 6)
    text(mid, y + 102, "Spending on goods", 20, GREEN, True, "middle")
    text(mid, y + 128, "and services", 20, GREEN, True, "middle")
    arrow(mid + 100, y + 222, mid - 100, y + 222, BLUE, 6)
    text(mid, y + 258, "Factor incomes", 20, BLUE, True, "middle")
    text(x + 4, y + 70, "LEAKAGES", 24, RED, True)
    text(x + w - 4, y + 70, "INJECTIONS", 24, GREEN, True, "end")
    for i, (out, into) in enumerate((("Saving (S)", "Investment (I)"), ("Taxes (T)", "Government (G)"), ("Imports (M)", "Exports (X)"))):
        text(x + 4, y + 142 + i * 52, out, 21, RED, True)
        arrow(left - 2, y + 160 + i * 25, x + 150, y + 136 + i * 52, RED, 4)
        text(x + w - 4, y + 142 + i * 52, into, 21, GREEN, True, "end")
        arrow(x + w - 185, y + 136 + i * 52, right + 182, y + 160 + i * 25, GREEN, 4)
    return y + 300


def p42():
    return poster("ae-poster-4-2", "4.2", "The Circular Flow of Income",
                  "Injections, leakages and equilibrium on one sheet, for A4 or A3.", [
        (3.5, [(1, "1  The open economy", "4.2.1", BLUE, [
            drawing(305, circular),
            para("Income flows between households and firms; government and the international economy add further flows.", 19, MUTED, False, True)])]),
        (2.5, [(1, "2  Building the model", "4.2.1", PURPLE, [
            columns([("Two sectors", BLUE, ["Households and firms only. All income is spent."]),
                     ("Closed economy", PURPLE, ["No foreign trade. Saving and investment, then government, may be included."]),
                     ("Open economy", GREEN, ["Adds the international economy: exports in, imports out."])], 20)])]),
        (3, [(1.2, "3  Injections and leakages", "4.2.2", GREEN, [
            table(["Pair", "Leakage", "Injection"], [
                ["Financial", "Saving", "Investment"], ["Government", "Taxation", "Government spending"],
                ["Foreign", "Imports", "Exports"]], GREEN, 0.3, 19),
            boxed("J = I + G + X   and   L = S + T + M", GREEN, 20)]),
             (1, "4  Equilibrium", "4.2.3", AMBER, [
            terms([("J = L", "Income is in equilibrium: no tendency to change."),
                   ("J > L", "Disequilibrium: income is likely to rise."),
                   ("J < L", "Disequilibrium: income is likely to fall.")], AMBER, 20),
            para("Each pair need not be equal, only the totals.", 19, MUTED)])]),
    ], ["Injections come from outside the household-firm flow; leakages are income not passed on within it.",
        "The multiplier and the propensities are not needed at AS."])


def p43():
    return poster("ae-poster-4-3", "4.3", "Aggregate Demand and Aggregate Supply",
                  "The AD/AS model on one sheet, for A4 or A3.", [
        (3.1, [(1, "1  Aggregate demand", "4.3.1 to 4.3.5", BLUE, [
            boxed("AD = C + I + G + (X − M)", BLUE, 22),
            para("Total planned spending on a country's output at each price level.", 18),
            para("Slopes down: a higher price level reduces real wealth, tends to raise interest rates and makes exports less competitive.", 18),
            para("Shifts: confidence, income tax, interest rates, government spending, incomes abroad, exchange rate.", 18, BLUE, True)]),
               (1, "2  Aggregate supply", "4.3.6 to 4.3.9", GREEN, [
            para("Total output firms are willing to supply at each price level.", 19),
            terms([("SRAS: upward sloping", "Shifts with wages, raw material costs, import prices and indirect taxes."),
                   ("LRAS: productive capacity", "Shifts with the quantity and quality of factors and with technology.")], GREEN, 19),
            para("A change in the price level moves along a curve; other changes shift it.", 18, MUTED)])]),
        (3.3, [(1, "3  Shifts and equilibrium", "4.3.10 to 4.3.12", PURPLE, [
            graphs(335, [("AD rises", "output up, price level up", adas((AD_LOW, AD_HIGH))),
                         ("AD falls", "output down, price level down", adas((AD_HIGH, AD_LOW))),
                         ("SRAS falls", "output down, price level up", adas(sras=(AS_RIGHT, AS_LEFT))),
                         ("SRAS rises", "output up, price level down", adas(sras=(AS_LEFT, AS_RIGHT)))],
                   "Y", "PL"),
            para("Higher output is likely to raise employment; lower output is likely to reduce it.", 18, MUTED, False, True)])]),
        (3, [(1, "4  Long run: vertical LRAS", "4.3.8", RED, [
            graphs(300, [("LRAS shifts right", "more output, lower price level", lras_vertical)], "Real output", "PL")]),
             (1, "5  Long run: three sections", "4.3.8", AMBER, [
            graphs(300, [("Keynesian shape", "elastic, then upward, then vertical", keynesian)], "Y", "PL")])]),
    ], ["Axes are price level (PL) and real output (Y), never price and quantity.",
        "The effect of a rise in AD depends on how much spare capacity there is."])


def p44():
    return poster("ae-poster-4-4", "4.4", "Economic Growth",
                  "Measuring, causing and judging growth on one sheet, for A4 or A3.", [
        (2.4, [(1, "1  Meaning and measurement", "4.4.1 to 4.4.3", BLUE, [
            boxed("Growth = percentage change in real GDP over time", BLUE, 23),
            columns([("Nominal GDP", AMBER, ["Measured at current prices, so includes the effect of inflation."]),
                     ("Real GDP", BLUE, ["Inflation removed. Example: nominal +7% with inflation 3% is about +4% real."])], 20)])]),
        (3.4, [(1, "2  Causes", "4.4.4", GREEN, [
            graphs(330, [("Short run: AD rises", "uses spare capacity", adas((AD_LOW, AD_HIGH))),
                         ("Long run: LRAS shifts right", "capacity rises", lras_vertical)], "Real output", "PL"),
            para("Short run: higher C, I, G or net exports. Long run: more or better labour and capital, and new technology.", 18, INK, True, True)])]),
        (3.4, [(1, "3  Possible benefits", "4.4.5", GREEN, [
            bullets(["Higher incomes and living standards", "More jobs", "More tax revenue for public services", "Higher business confidence and investment"], GREEN, 20)]),
               (1, "4  Possible costs", "4.4.5", RED, [
            bullets(["Inflation if AD outruns capacity", "Pollution and loss of resources", "Wider inequality", "More imports may worsen the current account", "Longer hours and stress"], RED, 20)]),
               (1, "5  It depends on", "Evaluate", PURPLE, [
            bullets(["How fast the economy grows", "Whether capacity grows too", "Who receives the gains", "The type of output produced", "The starting level of income"], PURPLE, 20)])]),
    ], ["Separate a rise in actual output from a rise in productive capacity.",
        "A fall in the growth rate is not a fall in GDP, as long as the rate stays above zero."])


def p45():
    return poster("ae-poster-4-5", "4.5", "Unemployment",
                  "Measures, types and effects of unemployment on one sheet, for A4 or A3.", [
        (2.8, [(1, "1  Meaning and measurement", "4.5.1 · 4.5.2", BLUE, [
            para("Unemployed: able, available and seeking work, but without a job.", 20, BLUE, True),
            boxed("Rate = unemployed ÷ labour force × 100", BLUE, 20),
            para("Example: 2m ÷ 40m × 100 = 5%", 20, INK, True, True),
            para("Labour force = employed + unemployed.", 18, MUTED, False, True)]),
               (1.2, "2  Two measures", "4.5.2", PURPLE, [
            table(["Measure", "What it counts", "Difficulty"], [
                ["Claimant count", "People claiming unemployment benefits", "Misses those not eligible or not claiming"],
                ["Labour force survey", "Sample asked about work and job search", "Sampling errors; costs more and takes longer"]], PURPLE, 0.26, 18),
            para("Both may miss hidden unemployment and informal work.", 18, MUTED)])]),
        (3.3, [(1.5, "3  Types and causes", "4.5.3", RED, [
            terms([("Frictional", "Time taken to move between jobs."),
                   ("Seasonal", "Demand varies with the time of year, e.g. tourism."),
                   ("Structural", "Skills or location no longer match the jobs available."),
                   ("Technological", "Workers replaced by machines or software."),
                   ("Cyclical", "A lack of aggregate demand, as in a recession.")], RED, 19)]),
               (1, "4  Cyclical unemployment", "4.5.3", AMBER, [
            graphs(340, [("AD falls", "output and jobs fall", adas((AD_HIGH, AD_LOW)))], "Real output", "PL")])]),
        (2.9, [(1, "5  Consequences", "4.5.4", GREEN, [
            columns([("Individuals", GREEN, ["Lower income.", "Skills may be lost.", "Stress and ill health."]),
                     ("Firms", BLUE, ["Weaker demand.", "A larger pool of applicants.", "Less pressure on wages."]),
                     ("Government", PURPLE, ["Less tax revenue.", "More benefit spending.", "Bigger budget deficit."]),
                     ("Economy", RED, ["Output lost for ever.", "Inside the PPC.", "Social costs."])], 19),
            para("Effects depend on the rate, the type and how long it lasts.", 19, MUTED, False, True)])]),
    ], ["Identify the type from the context before suggesting a remedy.",
        "People not seeking work are outside the labour force, not unemployed."])


def p46():
    return poster("ae-poster-4-6", "4.6", "Price Stability",
                  "Inflation, deflation and their effects on one sheet, for A4 or A3.", [
        (3, [(1, "1  Definitions", "4.6.1 · 4.6.3", BLUE, [
            terms([("Inflation", "A sustained rise in the general price level."),
                   ("Deflation", "A sustained fall in the general price level."),
                   ("Disinflation", "Prices still rising, but more slowly."),
                   ("Real value", "Money value adjusted for price changes. Pay +3% with inflation 5% is about −2% real.")], BLUE, 19)]),
             (1.15, "2  Consumer price index", "4.6.2", PURPLE, [
            table(["Item", "Weight", "Index", "Weighted"], [
                ["Food", "0.5", "110", "55"], ["Transport", "0.3", "120", "36"], ["Other", "0.2", "100", "20"],
                ["Total", "1.0", "", "111"]], PURPLE, 0.34, 18),
            para("Base year 100, so prices are 11% higher.", 19, INK, True),
            para("Difficulties: quality changes, new products, and households that spend differently.", 17, MUTED)])]),
        (3.2, [(1, "3  Causes", "4.6.4", RED, [
            graphs(320, [("Demand-pull", "AD rises faster than supply can respond", adas((AD_LOW, AD_HIGH))),
                         ("Cost-push", "higher costs shift SRAS left", adas(sras=(AS_RIGHT, AS_LEFT)))], "Real output", "PL"),
            para("Cost-push can bring higher prices and lower output together.", 18, MUTED, False, True)])]),
        (3, [(1, "4  Possible effects of inflation", "4.6.5", AMBER, [
            bullets(["Savers may lose if interest is below inflation", "Borrowers may gain as debt is worth less", "Fixed incomes buy less",
                     "Exports may become less competitive", "Uncertainty may delay investment", "Costs of changing prices and shopping around"], AMBER, 19)]),
             (1, "5  It depends on", "4.6.5", GREEN, [
            terms([("Rate", "Low and stable is easier to live with."),
                   ("Expected or not", "Expected inflation can be planned for."),
                   ("Cause", "Demand-pull may come with growth; cost-push may not."),
                   ("Deflation", "Cheaper goods, but spending may be delayed and debts grow in real terms.")], GREEN, 19)])]),
    ], ["Disinflation is not deflation.",
        "Compare the country's inflation with that of its trading partners when judging competitiveness."])


ALL = {"4.1": p41, "4.2": p42, "4.3": p43, "4.4": p44, "4.5": p45, "4.6": p46}

if __name__ == "__main__":
    problems = []
    for num in sys.argv[1:] or ALL:
        problems += ALL[num]()
        print(num, "done")
    sys.exit("\n".join(problems) if problems else None)
