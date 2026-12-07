"""A Level Economics unit 7 classroom posters (7.1 to 7.4 so far). Run: python3 tools/posters/unit_7.py [7.2 ...]
Writes artifacts_src/ae-poster-7-n/ and local PDF/PNG copies in Media/Posters/."""
import sys

from diagrams import graphs
from poster_grid import *

D, S = (0.88, -0.8), (0.1, 0.8)


def path(p, f, u0, u1, colour, width=4):
    """A smooth curve v = f(u) on the plot."""
    pts = " ".join("%.1f,%.1f" % p.xy(u0 + (u1 - u0) * i / 160, f(u0 + (u1 - u0) * i / 160)) for i in range(161))
    svg.append(f'<polyline points="{pts}" fill="none" stroke="{colour}" stroke-width="{width}" stroke-linecap="round"/>')


# 7.1
def total_utility(p):
    values = [0, 20, 36, 48, 56, 60, 60]
    pts = [(i * 0.14, v / 70) for i, v in enumerate(values)]
    for a, b in zip(pts, pts[1:]):
        p.seg(a, b, BLUE)
    for i, (u, v) in enumerate(pts[1:], 1):
        p.label(u, -0.085, str(i), INK, 16, "middle")
    p.label(0.84, 0.93, "TU", BLUE)


def marginal_utility(p):
    for i, v in enumerate([20, 16, 12, 8, 4, 0], 1):
        u = i * 0.14
        p.area([(u - 0.045, 0), (u + 0.045, 0), (u + 0.045, v / 22), (u - 0.045, v / 22)], GREEN)
        p.seg((u - 0.045, v / 22), (u + 0.045, v / 22), GREEN, 4)
        p.label(u, v / 22 + 0.04, str(v), GREEN, 17, "middle")
        p.label(u, -0.085, str(i), INK, 16, "middle")


def derived_demand(p):
    p.curve((0.88, -0.8), "MU = D", BLUE, 0.08, 0.78)
    for u, q, price in ((0.28, "Q1", "P1"), (0.56, "Q2", "P2")):
        p.guide(u, 0.88 - 0.8 * u, q, price)


def p71():
    return poster("ae-poster-7-1", "7.1", "Utility",
                  "Marginal utility theory on one sheet, for A4 or A3.", [
        (3.3, [(1, "1  Total utility", "7.1.1", BLUE, [
            graphs(300, [("Rises, but more slowly", "units consumed", total_utility)], "", "TU"),
            para("TU: all the satisfaction from the units consumed.", 18, INK, True, True)]),
               (1, "2  Diminishing marginal utility", "7.1.1 · 7.1.2", GREEN, [
            graphs(300, [("Each extra unit adds less", "units consumed", marginal_utility)], "", "MU"),
            para("MU = change in TU from one more unit. TU peaks when MU = 0.", 18, INK, True, True)])]),
        (3, [(1.25, "3  Equi-marginal principle", "7.1.3", PURPLE, [
            boxed("MUa ÷ Pa = MUb ÷ Pb = MUc ÷ Pc", PURPLE, 22),
            table(["Good", "MU", "Price", "MU per $"], [["A", "12", "$2", "6"], ["B", "15", "$3", "5"]], PURPLE, 0.25, 18),
            para("A gives more per dollar, so buy more A and less B until the two are equal.", 18)]),
               (1, "4  Deriving demand", "7.1.4", BLUE, [
            graphs(270, [("Price falls, quantity rises", "", derived_demand)]),
            para("A lower price raises MU per dollar, so more is bought.", 18, MUTED, False, True)])]),
        (2.4, [(1, "5  Limitations", "7.1.5", RED, [
            columns([("Measurement", RED, ["Utility cannot easily be measured or compared between people."]),
                     ("Rationality", AMBER, ["Habit, impulse and advertising may guide choices."]),
                     ("Information", PURPLE, ["Consumers may not know prices or what they will enjoy."]),
                     ("Lumpy goods", BLUE, ["A car or house cannot be bought in small extra units."])], 19)])]),
    ], ["Show the working for MU and MU per unit of money.",
        "The theory assumes a rational consumer with a limited income who aims to maximise utility."])


# 7.2
def budget_basic(p):
    p.seg((0, 0.8), (0.8, 0), BLUE)
    path(p, lambda u: 0.4 - (u - 0.4) + 1.3 * (u - 0.4) ** 2, 0.14, 0.7, GREEN)
    path(p, lambda u: 0.56 - (u - 0.52) + 1.3 * (u - 0.52) ** 2, 0.3, 0.8, MUTED, 2.5)
    path(p, lambda u: 0.26 - (u - 0.28) + 1.3 * (u - 0.28) ** 2, 0.08, 0.5, MUTED, 2.5)
    p.guide(0.4, 0.4, "X1", "Y1")
    p.label(0.72, 0.17, "IC", GREEN)
    p.label(0.12, 0.76, "budget line", BLUE, 17)


def budget_shift(p):
    p.seg((0, 0.55), (0.55, 0), BLUE)
    p.seg((0, 0.85), (0.85, 0), RED)
    p.arrow((0.3, 0.3), (0.42, 0.42), RED)
    p.label(0.14, 0.27, "B1", BLUE)
    p.label(0.74, 0.16, "B2", RED)


def budget_pivot(p):
    p.seg((0, 0.8), (0.45, 0), BLUE)
    p.seg((0, 0.8), (0.9, 0), RED)
    p.arrow((0.4, 0.13), (0.68, 0.13), RED)
    p.label(0.28, 0.34, "B1", BLUE)
    p.label(0.5, 0.42, "B2", RED)


def effects(xb):
    """Fall in the price of X: A to C is the substitution effect, C to B the income effect."""
    top, m1, m2, xa, c = 0.8, 1.6, 0.8, 0.25, 2.67
    ya = top - m1 * xa

    def ic1(u):
        return ya - m1 * (u - xa) + c * (u - xa) ** 2

    xc = xa + (m1 - m2) / (2 * c)
    yc, yb = ic1(xc), top - m2 * xb

    def fn(p):
        p.seg((0, top), (top / m1, 0), BLUE, 3)
        p.seg((0, top), (top / m2, 0), RED, 3)
        p.seg((0, yc + m2 * xc), ((yc + m2 * xc) / m2, 0), MUTED, 2.5, True)
        path(p, ic1, 0.13, 0.52, GREEN, 3)
        path(p, lambda u: yb - m2 * (u - xb) + 2 * (u - xb) ** 2, max(xb - 0.13, 0.05), xb + 0.18, PURPLE, 3)
        for u, v, name in ((xa, ya, "A"), (xc, yc, "C"), (xb, yb, "B")):
            p.seg((u, 0), (u, v), MUTED, 1.5, True)
            x, y = p.xy(u, v)
            svg.append(f'<circle cx="{x}" cy="{y}" r="5" fill="{INK}"/>')
            p.label(u, -0.085, name, INK, 18, "middle")
        p.label(0.54, ic1(0.52), "IC1", GREEN, 17)
        p.label(xb + 0.19, yb - m2 * 0.18 + 2 * 0.18 ** 2, "IC2", PURPLE, 17)
    return fn


def p72():
    return poster("ae-poster-7-2", "7.2", "Indifference Curves and Budget Lines",
                  "Consumer choice, income and substitution effects on one sheet, for A4 or A3.", [
        (3, [(1.25, "1  The consumer's best choice", "7.2.1", GREEN, [
            graphs(300, [("Highest curve that can be reached", "", budget_basic)], "Good X", "Y"),
            para("Optimum: the budget line just touches an indifference curve.", 18, INK, True, True)]),
               (1, "2  Meaning", "7.2.1", BLUE, [
            terms([("Indifference curve", "Combinations giving equal satisfaction. It slopes down and is convex."),
                   ("Budget line", "Combinations that can just be bought with a given income at given prices."),
                   ("Higher curves", "Further from the origin means more satisfaction.")], BLUE, 19)])]),
        (2.6, [(1, "3  Shifts of the budget line", "7.2.2", PURPLE, [
            graphs(285, [("Income rises", "parallel shift outwards", budget_shift),
                         ("Price of X falls", "pivot outwards along the X axis", budget_pivot)], "Good X", "Y")])]),
        (3.5, [(1, "4  Price fall: A to C is substitution, C to B is income", "7.2.3", RED, [
            graphs(358, [("Normal good", "both effects raise quantity", effects(0.55)),
                         ("Inferior good", "income effect is opposite but smaller", effects(0.33)),
                         ("Giffen good", "income effect is opposite and larger", effects(0.17))], "X", "Y"),
            para("The dashed line has the new prices but leaves the consumer on the original curve, IC1.", 17, MUTED, False, True)])]),
    ], ["Limitations (7.2.4): only two goods; assumes full information, consistent and rational choice.",
        "State the direction of each effect separately, then the overall price effect from A to B."])


# 7.3
def average_cost(u):
    return 0.35 + 1.6 * (u - 0.5) ** 2


def cost_curves(p):
    path(p, average_cost, 0.1, 0.9, BLUE)
    path(p, lambda u: average_cost(u) + u * 3.2 * (u - 0.5), 0.1, 0.72, RED)
    p.guide(0.5, 0.35, "Q", "C")
    p.label(0.91, average_cost(0.9), "AC", BLUE)
    p.label(0.74, 0.92, "MC", RED)


def allocative(p):
    p.curve(D, "D = MSB", BLUE, 0.08, 0.74)
    p.curve(S, "S = MSC", GREEN, 0.08, 0.74)
    p.guide(*p.meet(D, S), "Q*", "P*")


def pareto(p):
    path(p, lambda u: (max(0.0, 0.7225 - u * u)) ** 0.5, 0.0, 0.85, BLUE)
    for u, v, name, colour in ((0.35, 0.35, "W", RED), (0.35, 0.775, "X", GREEN), (0.775, 0.35, "Y", GREEN)):
        x, y = p.xy(u, v)
        svg.append(f'<circle cx="{x}" cy="{y}" r="6" fill="{colour}"/>')
        text(x + 10, y - 6, name, 20, colour, True)
    p.arrow((0.35, 0.39), (0.35, 0.73), GREEN)
    p.arrow((0.39, 0.35), (0.73, 0.35), GREEN)


def p73():
    return poster("ae-poster-7-3", "7.3", "Efficiency and Market Failure",
                  "Types of efficiency and why markets fail, on one sheet, for A4 or A3.", [
        (3.2, [(1, "1  Productive efficiency", "7.3.1 · 7.3.2", BLUE, [
            graphs(300, [("Lowest average cost", "", cost_curves)], "Output", "Cost"),
            para("Output at minimum AC, where MC = AC. For an economy: on the PPC.", 18, INK, True, True)]),
               (1, "2  Allocative efficiency", "7.3.1 · 7.3.2", GREEN, [
            graphs(300, [("What people value most", "", allocative)]),
            para("Price = marginal cost. With externalities: MSB = MSC.", 18, INK, True, True)])]),
        (3, [(1, "3  Pareto optimality", "7.3.3", PURPLE, [
            graphs(290, [("From W, someone can gain at no one's cost", "", pareto)], "Person A", "B"),
            para("On the curve, one cannot gain without the other losing.", 17, MUTED, False, True)]),
             (1, "4  Dynamic efficiency", "7.3.4", AMBER, [
            para("Efficiency over time: investment, research and innovation lower costs and improve products.", 20, INK, True),
            bullets(["May need profit to pay for investment", "May conflict with the lowest price today", "Competition may also spur it"], AMBER, 20)])]),
        (2.8, [(1, "5  Market failure", "7.3.5 · 7.3.6", RED, [
            para("The market does not allocate resources efficiently.", 20, RED, True, True),
            columns([("Spillovers", RED, ["Positive and negative externalities."]),
                     ("Type of good", PURPLE, ["Public goods; merit and demerit goods."]),
                     ("Information", AMBER, ["Imperfect or asymmetric information."]),
                     ("Power and mobility", BLUE, ["Monopoly power; factors that cannot move easily."])], 19)])]),
    ], ["Define the type of efficiency before applying it to a diagram.",
        "An efficient outcome is not necessarily a fair one."])


# 7.4
def externality(kind):
    """Market output against the social optimum, with the deadweight welfare loss shaded."""
    mpc, mpb = S, D
    msc, msb = mpc, mpb
    if kind == "neg_prod":
        msc = (0.3, 0.8)
    elif kind == "pos_prod":
        msc = (-0.1, 0.8)
    elif kind == "neg_cons":
        msb = (0.68, -0.8)
    else:
        msb = (1.08, -0.8)

    def fn(p):
        qm, pm = p.meet(mpb, mpc)
        qs, ps = p.meet(msb, msc)
        p.area([(qs, ps), (qm, msc[0] + msc[1] * qm), (qm, msb[0] + msb[1] * qm)], RED)
        if kind.endswith("prod"):
            p.curve(mpc, "MPC", GREEN, 0.08, 0.76)
            p.curve(msc, "MSC", RED, 0.08, 0.76)
            p.curve(D, "MSB", BLUE, 0.08, 0.84)
        else:
            p.curve(S, "MSC", GREEN, 0.08, 0.76)
            p.curve(mpb, "MPB", BLUE, 0.08, 0.76)
            p.curve(msb, "MSB", RED, 0.08, 0.76)
        p.guide(qm, pm, "Qm", "Pm")
        p.guide(qs, ps, "Q*", "P*")
    return fn


def p74():
    return poster("ae-poster-7-4", "7.4", "Externalities and Social Costs and Benefits",
                  "The four externality diagrams on one sheet, for A4 or A3.", [
        (2.2, [(1, "1  Social = private + external", "7.4.1 to 7.4.3", BLUE, [
            columns([("Costs", RED, ["SC = PC + EC and MSC = MPC + MEC", "Example: MPC $10 + MEC $4 = MSC $14"]),
                     ("Benefits", GREEN, ["SB = PB + EB and MSB = MPB + MEB", "Example: MPB $9 + MEB $3 = MSB $12"])], 20),
            para("An externality is an effect on a third party: negative if harmful, positive if helpful.", 19, MUTED, False, True)])]),
        (3, [(1, "2  Negative, in production", "7.4.4 · 7.4.5", RED, [
            graphs(285, [("Over-production", "e.g. factory pollution", externality("neg_prod"))])]),
             (1, "3  Positive, in production", "7.4.4 · 7.4.5", GREEN, [
            graphs(285, [("Under-production", "e.g. training workers who later move", externality("pos_prod"))])])]),
        (3, [(1, "4  Negative, in consumption", "7.4.4 · 7.4.5", RED, [
            graphs(285, [("Over-consumption", "e.g. passive smoking", externality("neg_cons"))])]),
             (1, "5  Positive, in consumption", "7.4.4 · 7.4.5", GREEN, [
            graphs(285, [("Under-consumption", "e.g. vaccination", externality("pos_cons"))])])]),
        (2.2, [(1, "6  Information and decisions", "7.4.6 · 7.4.7", PURPLE, [
            columns([("Asymmetric information", PURPLE, ["One side of a deal knows more than the other."]),
                     ("Moral hazard", AMBER, ["Taking more risk because someone else bears the cost."]),
                     ("Cost-benefit analysis", BLUE, ["Compare social costs with social benefits; external values are hard to measure."])], 18)])]),
    ], ["The red triangle is the deadweight welfare loss: it points towards the social optimum, Q*.",
        "Label Qm (market output) and Q* (socially optimal output)."])


ALL = {"7.1": p71, "7.2": p72, "7.3": p73, "7.4": p74}

if __name__ == "__main__":
    problems = []
    for num in sys.argv[1:] or ALL:
        problems += ALL[num]()
        print(num, "done")
    sys.exit("\n".join(problems) if problems else None)
