"""A Level Economics unit 3 classroom posters. Run: python3 tools/posters/unit_3.py [3.2 ...]
Writes artifacts_src/ae-poster-3-n/ and local PDF/PNG copies in Media/Posters/."""
import sys

from diagrams import graphs
from poster_grid import *

D, S = (0.88, -0.8), (0.1, 0.8)


def information(merit):
    """Actual demand against the demand there would be with full information."""
    actual, informed = ((0.74, -0.8), (1.0, -0.8)) if merit else ((1.0, -0.8), (0.74, -0.8))

    def fn(p):
        p.curve(actual, "D actual", BLUE, 0.08, 0.72)
        p.curve(informed, "D informed", GREEN if merit else RED, 0.08, 0.72, True)
        p.curve(S, "S", INK)
        p.guide(*p.meet(actual, S), "Q1")
        p.guide(*p.meet(informed, S), "Q*")
    return fn


def p31():
    return poster("ae-poster-3-1", "3.1", "Reasons for Government Intervention",
                  "Why governments step into markets, on one sheet, for A4 or A3.", [
        (2.5, [(1, "1  Public goods may not be provided", "3.1.1", PURPLE, [
            flow(["Non-rival and non-excludable", "People can free ride", "Firms cannot easily charge", "No or too little provision"], PURPLE, 20, 96),
            para("A government may provide them and pay from taxation, e.g. defence, street lighting.", 21, INK, False, True)])]),
        (3.6, [(1, "2  Merit goods: under-consumed", "3.1.2", GREEN, [
            graphs(340, [("Too little is bought", "Q1 is below the preferred Q*", information(True))]),
            bullets(["Consumers underrate the benefit to themselves", "e.g. education, vaccination"], GREEN, 18)]),
               (1, "3  Demerit goods: over-consumed", "3.1.2", RED, [
            graphs(340, [("Too much is bought", "Q1 is above the preferred Q*", information(False))]),
            bullets(["Consumers underrate the harm to themselves", "e.g. tobacco, harmful drugs"], RED, 18)])]),
        (3, [(1, "4  Controlling prices", "3.1.3", AMBER, [
            columns([("Prices too high", AMBER, ["Essentials such as rent or staple food may be unaffordable.", "Possible response: a maximum price."]),
                     ("Prices too low", BLUE, ["Producers' incomes may be too small to keep them in the market.", "Possible response: a minimum price."]),
                     ("Prices unstable", PURPLE, ["Farm prices may swing with the harvest, making incomes uncertain.", "Possible response: a buffer stock."])], 21),
            para("Intervention has an opportunity cost and may not improve the outcome.", 20, MUTED, False, True)])]),
    ], ["State what goes wrong in the market before naming a policy.",
        "Merit and demerit goods involve a value judgement about what people should consume."])


def tax(demand, per_unit=0.2, quantities=("Q1", "Q0")):
    """Specific tax (or, if negative, subsidy) shifting supply, with the revenue or cost shaded."""
    def fn(p):
        new = (S[0] + per_unit, S[1])
        u0, v0 = p.meet(demand, S)
        u1, v1 = p.meet(demand, new)
        other = v1 - per_unit  # price received by producers
        top, bottom = max(v1, other), min(v1, other)
        p.area([(0, v0), (u1, v0), (u1, top if per_unit > 0 else bottom), (0, top if per_unit > 0 else bottom)], BLUE)
        p.area([(0, v0), (u1, v0), (u1, bottom if per_unit > 0 else top), (0, bottom if per_unit > 0 else top)], AMBER)
        p.curve(demand, "D", INK)
        p.curve(S, "S", GREEN)
        p.curve(new, "S + tax" if per_unit > 0 else "S + subsidy", RED, 0.08, 0.72 if per_unit > 0 else 0.9)
        p.guide(u0, v0, quantities[1], "P0")
        p.guide(u1, v1, quantities[0], "Pc")
        p.guide(u1, other, "", "Pp")
    return fn


def control(price, maximum):
    def fn(p):
        p.curve(D, "D", BLUE)
        p.curve(S, "S", GREEN)
        p.guide(*p.meet(D, S), "", "Pe")
        qs, qd = (price - S[0]) / S[1], (price - D[0]) / D[1]
        p.seg((0, price), (0.9, price), RED, 3)
        p.label(0.92, price - 0.02, "max" if maximum else "min", RED, 17)
        for u, name in ((qs, "Qs"), (qd, "Qd")):
            p.guide(u, price, name)
        v = price - 0.12 if maximum else price + 0.05
        x, y = p.xy(0.4875, v)
        rect(x - 40, y - 16, 80, 21, "#fff", rx=3)  # keeps the dashed guide out of the word
        p.label(0.4875, v, "shortage" if maximum else "surplus", RED, 18, "middle")
    return fn


def buffer_stock(p):
    p.curve(D, "D", BLUE)
    p.curve((-0.2, 0.8), "S good", GREEN, 0.32, 0.88)
    p.curve((0.4, 0.8), "S poor", AMBER, 0.04, 0.55)
    for price, name in ((0.56, "ceiling"), (0.42, "floor")):
        p.seg((0, price), (0.94, price), RED, 2.5, True)
        p.label(0.02, price + (0.02 if name == "ceiling" else -0.07), name, RED, 17)
    p.seg(((0.88 - 0.42) / 0.8, 0.42), ((0.42 + 0.2) / 0.8, 0.42), GREEN, 8)
    p.seg(((0.56 - 0.4) / 0.8, 0.56), ((0.88 - 0.56) / 0.8, 0.56), AMBER, 8)
    p.label(0.68, 0.46, "buy", GREEN, 18, "middle")
    p.label(0.3, 0.465, "sell", AMBER, 18, "middle")


def p32():
    return poster("ae-poster-3-2", "3.2", "Methods of Government Intervention",
                  "Taxes, subsidies, price controls and more on one sheet, for A4 or A3.", [
        (3.3, [(1, "1  Specific indirect tax", "3.2.1", RED, [
            graphs(335, [("Price up, quantity down", "", tax(D))]),
            para("Revenue = (Pc − Pp) × Q1. Blue is paid by consumers, orange by producers.", 17, INK, True, True)]),
               (1, "2  Subsidy", "3.2.2", GREEN, [
            graphs(335, [("Price down, quantity up", "", tax(D, -0.2))]),
            para("Cost = (Pp − Pc) × Q1. Blue goes to consumers, orange to producers.", 17, INK, True, True)])]),
        (3.3, [(1.5, "3  Incidence of a tax", "3.2.1", PURPLE, [
            graphs(310, [("Inelastic demand", "consumers bear more", tax((1.1, -1.4), quantities=("", ""))),
                         ("Elastic demand", "producers bear more", tax((0.7, -0.4), quantities=("", "")))]),
            para("Blue = paid by consumers, orange = by producers. A subsidy's benefit is split the same way.", 17, MUTED, False, True)]),
               (1.5, "4  Price controls", "3.2.4", AMBER, [
            graphs(310, [("Maximum price", "set below equilibrium", control(0.32, True)),
                         ("Minimum price", "set above equilibrium", control(0.68, False))]),
            para("Possible results: queues and informal markets, or unsold surpluses.", 17, MUTED, False, True)])]),
        (3, [(1.15, "5  Buffer stock", "3.2.5", BLUE, [
            graphs(290, [("Buy in glut, sell in shortage", "", buffer_stock)])]),
             (1, "6  Provision and information", "3.2.3 · 3.2.6", GREEN, [
            terms([("Direct provision", "The state supplies the service itself, e.g. schools."),
                   ("Information", "Labels and campaigns to improve choices."),
                   ("Buffer stock limits", "Storage costs, perishable goods, running out of money or stock."),
                   ("Evaluate any method", "Cost, elasticity, information, unintended effects.")], GREEN, 18)])]),
    ], ["Label the old and new equilibrium and shade the area the question asks about.",
        "The burden of a tax depends on relative elasticities, not on who sends the money to government."])


def gini(x, y, w, k=1):
    left, width = x + 20, w - 40
    for i in range(60):
        rect(left + i * width / 60, y + 20, width / 60 + 1, 36, RED if i > 39 else AMBER if i > 19 else GREEN, rx=0)
    text(left, y + 90, "0  complete equality", 22, GREEN, True)
    text(left + width, y + 90, "1  complete inequality", 22, RED, True, "end")
    arrow(left + width * 0.3, y + 112, left + width * 0.7, y + 112, INK, 4)
    text(left + width / 2, y + 142, "more unequal", 20, INK, True, "middle")
    return y + 156


def minimum_wage(p):
    p.curve(D, "DL", BLUE)
    p.curve(S, "SL", GREEN)
    p.guide(*p.meet(D, S), "Le", "We")
    price = 0.68
    p.seg((0, price), (0.9, price), RED, 3)
    p.label(0.5, price + 0.09, "minimum wage", RED, 17, "middle")
    p.guide((price - D[0]) / D[1], price, "Ld")
    p.guide((price - S[0]) / S[1], price, "Ls")


def p33():
    return poster("ae-poster-3-3", "3.3", "Income and Wealth Inequality",
                  "Measuring, explaining and reducing inequality on one sheet, for A4 or A3.", [
        (2.7, [(1, "1  Income and wealth", "3.3.1", BLUE, [
            columns([("Income: a flow", BLUE, ["Received over a period.", "Wages, rent, interest, profit, benefits."]),
                     ("Wealth: a stock", PURPLE, ["Held at a point in time.", "Property, savings, shares, land."])], 20),
            para("Wealth can generate income, and saved income adds to wealth.", 18, MUTED, False, True)]),
               (1, "2  Gini coefficient", "3.3.2", PURPLE, [
            drawing(160, gini),
            para("A fall suggests a more equal distribution. It does not show how rich or poor a country is. No calculation needed at AS.", 19)])]),
        (2.5, [(1, "3  Why inequality arises", "3.3.3", RED, [
            columns([("Income", RED, ["Skills and education", "Hours and type of work", "Bargaining power", "Unemployment, age, ill health"]),
                     ("Wealth", AMBER, ["Inheritance", "Ability to save", "Rising asset prices", "Successful enterprise"])], 19)])]),
        (3.8, [(1.5, "4  Policies to redistribute", "3.3.4", GREEN, [
            table(["Policy", "How it may help", "Possible drawback"], [
                ["Minimum wage", "Raises low pay", "Job losses or fewer hours"],
                ["Transfer payments", "Supports low incomes", "Cost; weaker work incentive"],
                ["Progressive income tax", "Higher earners pay a larger share", "Weaker incentives; avoidance"],
                ["Inheritance and capital taxes", "Limit build-up of wealth", "Hard to collect; avoidance"],
                ["State provision", "Essentials free or cheap", "Cost and opportunity cost"]], GREEN, 0.3, 17)]),
               (1, "5  Minimum wage", "3.3.4", AMBER, [
            graphs(330, [("Competitive labour market", "Ls above Ld: possible unemployment", minimum_wage)], "L", "W"),
            para("The effect depends on how high it is set and on elasticities.", 17, MUTED, False, True)])]),
    ], ["Keep income and wealth separate.",
        "Weigh equity against effects on incentives and efficiency, then reach a judgement."])


ALL = {"3.1": p31, "3.2": p32, "3.3": p33}

if __name__ == "__main__":
    problems = []
    for num in sys.argv[1:] or ALL:
        problems += ALL[num]()
        print(num, "done")
    sys.exit("\n".join(problems) if problems else None)
