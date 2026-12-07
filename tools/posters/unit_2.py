"""A Level Economics unit 2 classroom posters. Run: python3 tools/posters/unit_2.py [2.4 ...]
Writes artifacts_src/ae-poster-2-n/ and local PDF/PNG copies in Media/Posters/."""
import sys

from diagrams import graphs
from poster_grid import *

D, S = (0.88, -0.8), (0.1, 0.8)          # the usual demand and supply lines
D_LOW, D_HIGH = (0.74, -0.8), (1.0, -0.8)
S_LEFT, S_RIGHT = (0.26, 0.8), (-0.06, 0.8)


def shift(d0, d1, s0, s1):
    """Equilibrium before and after one curve moves."""
    def fn(p):
        moved_d = d0 != d1
        p.curve(d0, "D1" if moved_d else "D", BLUE)
        p.curve(s0, "S1" if not moved_d else "S", GREEN)
        if moved_d:
            p.curve(d1, "D2", RED)
        else:
            p.curve(s1, "S2", RED)
        p.guide(*p.meet(d0, s0), "Q1", "P1")
        p.guide(*p.meet(d1, s1), "Q2", "P2")
    return fn


# 2.1
def along(p):
    p.curve(D, "D", BLUE)
    for u, q, price in ((0.3, "Q1", "P1"), (0.6, "Q2", "P2")):
        p.guide(u, D[0] + D[1] * u, q, price)
    p.arrow((0.36, 0.68), (0.58, 0.5), RED)


def move(a, b, names, start, end):
    def fn(p):
        p.curve(a, names[0], BLUE)
        p.curve(b, names[1], RED)
        p.arrow(start, end, RED)
    return fn


def p21():
    return poster("ae-poster-2-1", "2.1", "Demand and Supply Curves",
                  "Demand, supply, shifts and movements on one sheet, for A4 or A3.", [
        (2.7, [(1, "1  Demand", "2.1.1 to 2.1.3", BLUE, [
            para("Effective demand: willingness to buy backed by the ability to pay.", 19, BLUE, True),
            para("Market demand adds all individual quantities at each price.", 18),
            para("Determinants", 19, BLUE, True),
            bullets(["Price of the good", "Income", "Prices of substitutes and complements", "Tastes and advertising", "Population and expectations"], BLUE, 18)]),
               (1, "2  Supply", "2.1.2 · 2.1.4", GREEN, [
            para("Supply: the quantity producers are willing and able to sell at each price.", 19, GREEN, True),
            para("Market supply adds all firms' quantities at each price.", 18),
            para("Determinants", 19, GREEN, True),
            bullets(["Price of the good", "Costs of production", "Technology", "Indirect taxes and subsidies", "Number of firms, weather and expectations"], GREEN, 18)])]),
        (3, [(1, "3  Movement along a curve", "2.1.7", PURPLE, [
            graphs(290, [("Extension of demand", "price falls, quantity rises", along)]),
            para("Only a change in the good's own price causes a movement along its curve.", 18, PURPLE, True, True)]),
             (1.9, "4  Shifts in demand", "2.1.5", RED, [
            graphs(350, [("Increase in demand", "higher income (normal good), dearer substitute", move(D_LOW, D_HIGH, ("D1", "D2"), (0.34, 0.47), (0.56, 0.55))),
                         ("Decrease in demand", "cheaper substitute, dearer complement", move(D_HIGH, D_LOW, ("D1", "D2"), (0.5, 0.6), (0.3, 0.5)))])])]),
        (3, [(2, "5  Shifts in supply", "2.1.6", GREEN, [
            graphs(335, [("Increase in supply", "lower costs, better technology, subsidy", move(S_LEFT, S_RIGHT, ("S1", "S2"), (0.36, 0.55), (0.58, 0.4))),
                         ("Decrease in supply", "higher costs, indirect tax, poor harvest", move(S_RIGHT, S_LEFT, ("S1", "S2"), (0.58, 0.4), (0.36, 0.55)))])]),
             (1, "6  Why the slopes?", "2.1.7", AMBER, [
            terms([("Demand slopes down", "A lower price makes the good cheaper than substitutes and raises real income."),
                   ("Supply slopes up", "A higher price makes extra output more profitable and can cover rising costs.")], AMBER, 19)])]),
    ], ["\"Demand\" means the whole curve; \"quantity demanded\" is a point on it.",
        "Label axes, curves and equilibrium points, and show the direction of each shift."])


# 2.2
def vertical(p):
    p.seg((0.5, 0), (0.5, 0.9), BLUE)
    p.label(0.54, 0.84, "D", BLUE)


def horizontal(p):
    p.seg((0, 0.5), (0.9, 0.5), BLUE)
    p.label(0.9, 0.56, "D", BLUE)


def unitary(p):
    x, y = p.xy(0.14, 0.9)
    pts = " ".join("%.1f,%.1f" % p.xy(u / 100, 0.126 / (u / 100)) for u in range(14, 93, 3))
    svg.append(f'<polyline points="{pts}" fill="none" stroke="{BLUE}" stroke-width="4"/>')
    p.label(0.9, 0.2, "D", BLUE)


def along_line(p):
    p.seg((0, 0.9), (0.9, 0), BLUE)
    p.guide(0.45, 0.45)
    p.label(0.2, 0.82, "elastic (PED > 1)", GREEN)
    p.label(0.49, 0.48, "unitary (= 1)", PURPLE)
    p.label(0.7, 0.3, "inelastic", RED)
    p.label(0.7, 0.19, "(< 1)", RED)


def p22():
    return poster("ae-poster-2-2", "2.2", "Elasticities of Demand",
                  "PED, YED and XED on one sheet, for A4 or A3.", [
        (2.5, [(1, "1  Three formulae", "2.2.1 · 2.2.2", BLUE, [
            columns([("Price (PED)", BLUE, ["% change in quantity demanded ÷ % change in price"]),
                     ("Income (YED)", GREEN, ["% change in quantity demanded ÷ % change in income"]),
                     ("Cross (XED)", PURPLE, ["% change in quantity demanded of A ÷ % change in price of B"])], 20),
            para("Example: price +20%, quantity demanded −30%, so PED = −1.5 (elastic).", 19, INK, True, True)])]),
        (3, [(1.7, "2  Extreme and unitary values", "2.2.3 · 2.2.4", PURPLE, [
            graphs(300, [("Perfectly inelastic", "PED = 0", vertical), ("Unitary", "PED = 1 (ignoring sign)", unitary),
                         ("Perfectly elastic", "PED = infinity", horizontal)]),
            para("Between these: inelastic is below 1, elastic is above 1.", 18, MUTED, False, True)]),
             (1, "3  Along a straight line", "2.2.5", RED, [
            graphs(300, [("PED falls as price falls", "", along_line)]),
            para("The slope is constant but PED is not.", 18, MUTED, False, True)])]),
        (3.4, [(1.25, "4  Total spending", "2.2.7", AMBER, [
            table(["Demand", "Price up", "Price down"], [
                ["Elastic", "Falls", "Rises"],
                ["Inelastic", "Rises", "Falls"],
                ["Unitary", "No change", "No change"]], AMBER, 0.36, 18),
            para("The table shows what happens to total expenditure.", 17, MUTED),
            para("£10 × 100 = £1000. At £12 × 70 = £840.", 18, INK, True)]),
               (1, "5  Reading signs", "2.2.3", GREEN, [
            bullets(["YED positive: normal good", "YED above 1: luxury", "YED negative: inferior good",
                     "XED positive: substitutes", "XED negative: complements", "XED zero: unrelated"], GREEN, 18)]),
               (1.1, "6  Factors, uses", "2.2.6 · 2.2.8", RED, [
            terms([("PED factors", "Substitutes, share of income, necessity or habit, time."),
                   ("YED and XED", "Type of good and income level; how closely goods are related."),
                   ("Uses", "Pricing, planning output, product range, setting indirect taxes."),
                   ("Limits", "Estimates may be out of date; other things change.")], RED, 17)])]),
    ], ["Give the formula, the working, the sign and what the value means.",
        "A coefficient has no units and no % sign."])


# 2.3
def supply(start, end):
    def fn(p):
        p.seg(start, end, GREEN)
        p.label(end[0] + 0.02, end[1], "S", GREEN)
    return fn


def s_vertical(p):
    p.seg((0.5, 0), (0.5, 0.9), GREEN)
    p.label(0.54, 0.84, "S", GREEN)


def s_horizontal(p):
    p.seg((0, 0.5), (0.9, 0.5), GREEN)
    p.label(0.9, 0.56, "S", GREEN)


def p23():
    return poster("ae-poster-2-3", "2.3", "Price Elasticity of Supply",
                  "PES, its diagrams and its causes on one sheet, for A4 or A3.", [
        (2.0, [(1, "1  Formula", "2.3.1 · 2.3.2", GREEN, [
            boxed("PES = % change in quantity supplied ÷ % change in price", GREEN, 24),
            para("Example: price rises 10% and quantity supplied rises 5%, so PES = +0.5 (inelastic).", 21, INK, True, True),
            para("The sign is usually positive: supply and price tend to move together.", 20, MUTED, False, True)])]),
        (3.2, [(1, "2  Elastic, unitary and inelastic", "2.3.3", PURPLE, [
            graphs(312, [("Elastic: PES > 1", "line meets the price axis", supply((0, 0.3), (0.88, 0.7))),
                         ("Unitary: PES = 1", "any straight line through the origin", supply((0, 0), (0.88, 0.86))),
                         ("Inelastic: PES < 1", "line meets the quantity axis", supply((0.28, 0), (0.84, 0.9)))])])]),
        (3.4, [(1, "3  The two extremes", "2.3.3", BLUE, [
            graphs(300, [("PES = 0", "fixed quantity", s_vertical), ("PES = infinity", "any amount at one price", s_horizontal)])]),
             (1, "4  What affects PES", "2.3.4", AMBER, [
            terms([("Spare capacity", "Spare machines and workers make supply more elastic."),
                   ("Stocks", "Goods that can be stored can be released quickly."),
                   ("Factor mobility", "Easily moved or hired resources raise PES."),
                   ("Time", "Supply is likely to be more elastic in the long run."),
                   ("Production period", "A long one, as with crops, lowers PES.")], AMBER, 18)])]),
        (2.2, [(1, "5  Why it matters", "2.3.5", RED, [
            columns([("Elastic supply", GREEN, ["Firms can respond quickly and easily when demand changes. Price may move little."]),
                     ("Inelastic supply", RED, ["Firms respond slowly. A change in demand may cause a large change in price."]),
                     ("Raising PES", BLUE, ["Spare capacity, stocks, flexible workers and new technology, each with a cost."])], 19)])]),
    ], ["Link PES to a time period and to the product in the question.",
        "Show with two diagrams how the same rise in demand affects price differently."])


# 2.4
def disequilibrium(p):
    p.curve(D, "D", BLUE)
    p.curve(S, "S", GREEN)
    p.guide(*p.meet(D, S), "Qe", "Pe")
    for price, name, colour in ((0.74, "excess supply", RED), (0.26, "excess demand", PURPLE)):
        low, high = sorted(((price - D[0]) / D[1], (price - S[0]) / S[1]))
        p.seg((0, price), (high, price), colour, 2, True)
        p.seg((low, price), (high, price), colour, 6)
        p.label((low + high) / 2, price + 0.04, name, colour, 19, "middle")


def p24():
    return poster("ae-poster-2-4", "2.4", "The Interaction of Demand and Supply",
                  "Equilibrium, shifts and the price mechanism on one sheet, for A4 or A3.", [
        (3.2, [(1.35, "1  Equilibrium and disequilibrium", "2.4.1", BLUE, [
            graphs(355, [("Market price", "", disequilibrium)])]),
               (1, "2  How price adjusts", "2.4.1", PURPLE, [
            terms([("Equilibrium", "Quantity demanded equals quantity supplied."),
                   ("Excess supply", "Price is above equilibrium, so sellers are likely to cut it."),
                   ("Excess demand", "Price is below equilibrium, so it is likely to be bid up.")], PURPLE, 19),
            para("If both curves shift, price or quantity is uncertain unless you know the sizes.", 18, MUTED)])]),
        (3.3, [(1, "3  The four shifts", "2.4.2", GREEN, [
            graphs(350, [("Demand rises", "P up, Q up", shift(D_LOW, D_HIGH, S, S)),
                         ("Demand falls", "P down, Q down", shift(D_HIGH, D_LOW, S, S)),
                         ("Supply rises", "P down, Q up", shift(D, D, S_LEFT, S_RIGHT)),
                         ("Supply falls", "P up, Q down", shift(D, D, S_RIGHT, S_LEFT))])])]),
        (3, [(1, "4  Related markets", "2.4.3", AMBER, [
            terms([("Joint demand (complements)", "Cars and fuel: used together."),
                   ("Alternative demand (substitutes)", "Tea and coffee: one can replace the other."),
                   ("Derived demand", "Demand for bricks comes from demand for houses."),
                   ("Joint supply", "Beef and leather: producing one yields the other.")], AMBER, 18)]),
             (1, "5  What price does", "2.4.4", RED, [
            terms([("Rationing", "A higher price limits demand for a scarce good."),
                   ("Signalling", "Price changes tell producers what consumers want."),
                   ("Incentive", "Higher prices encourage firms to supply more.")], RED, 19),
            para("Together these help to allocate resources.", 18, MUTED)])]),
    ], ["Chain: what changes, which curve, which direction, then the effect on price and quantity.",
        "Price changes cause movements along the curve that did not shift."])


# 2.5
def surplus(p):
    u, v = p.meet(D, S)
    p.area([(0, D[0]), (u, v), (0, v)], BLUE)
    p.area([(0, S[0]), (u, v), (0, v)], GREEN)
    p.curve(D, "D", BLUE, 0)
    p.curve(S, "S", GREEN, 0)
    p.guide(u, v, "Q", "P")
    p.label(0.05, v + 0.1, "CS", BLUE, 24)
    p.label(0.05, v - 0.13, "PS", GREEN, 24)


def changed(d0, d1, s0, s1, who):
    """Shows the gain in one surplus when a curve shifts."""
    def fn(p):
        u0, v0 = p.meet(d0, s0)
        u1, v1 = p.meet(d1, s1)
        if who == "consumer":
            p.area([(0, v0), (u0, v0), (u1, v1), (0, v1)], BLUE)
        else:
            p.area([(0, v0), (u0, v0), (u1, v1), (0, v1)], GREEN)
        shift(d0, d1, s0, s1)(p)
    return fn


def p25():
    steep, flat = (1.1, -1.4), (0.7, -0.4)
    return poster("ae-poster-2-5", "2.5", "Consumer and Producer Surplus",
                  "Both surpluses and how they change on one sheet, for A4 or A3.", [
        (3.3, [(1.35, "1  The two areas", "2.5.1 · 2.5.2", BLUE, [
            graphs(365, [("Market equilibrium", "", surplus)])]),
               (1, "2  Meaning and calculation", "2.5.1 · 2.5.2", PURPLE, [
            terms([("Consumer surplus", "What consumers are willing to pay minus what they pay: below D, above price."),
                   ("Producer surplus", "The price received minus the least producers would accept: above S, below price.")], PURPLE, 19),
            para("Triangle = ½ × base × height", 20, INK, True),
            para("D starts at £20, price £12, quantity 40: CS = ½ × 40 × £8 = £160.", 18)])]),
        (3.1, [(1, "3  Changes in surplus", "2.5.3", GREEN, [
            graphs(325, [("Supply rises", "price falls: shaded gain to consumers", changed(D, D, S_LEFT, S_RIGHT, "consumer")),
                         ("Demand rises", "price rises: shaded gain to producers", changed(D_LOW, D_HIGH, S, S, "producer"))])])]),
        (3.1, [(2, "4  Elasticity matters", "2.5.4", RED, [
            graphs(325, [("Inelastic demand", "large price fall, small rise in quantity", shift(steep, steep, S_LEFT, S_RIGHT)),
                         ("Elastic demand", "small price fall, large rise in quantity", shift(flat, flat, S_LEFT, S_RIGHT))])]),
             (1, "5  Significance", "2.5.3 · 2.5.4", AMBER, [
            terms([("Welfare", "A larger surplus suggests that group may be better off."),
                   ("Same shift, different split", "PED and PES affect how much each surplus changes."),
                   ("Limits", "Willingness to pay depends on income and is hard to measure.")], AMBER, 18)])]),
    ], ["Shade and label the area before and after, and say whether it grows or shrinks.",
        "A lower price does not guarantee a larger producer surplus: check what caused it."])


ALL = {"2.1": p21, "2.2": p22, "2.3": p23, "2.4": p24, "2.5": p25}

if __name__ == "__main__":
    problems = []
    for num in sys.argv[1:] or ALL:
        problems += ALL[num]()
        print(num, "done")
    sys.exit("\n".join(problems) if problems else None)
