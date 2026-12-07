"""A Level Economics posters 7.5 to 7.8 (7.6 is two posters). Run: python3 tools/posters/unit_7b.py [7.6b ...]
Writes artifacts_src/ae-poster-7-n/ and local PDF/PNG copies in Media/Posters/."""
import sys

from curves import dot, end_label, path, revenue, solve
from diagrams import graphs
from poster_grid import *


# short run cost family: AVC is a U, ATC adds average fixed cost, MC follows from total cost
def avc(q):
    return 0.2 + (q - 0.35) ** 2


def afc(q):
    return 0.09 / q


def atc(q):
    return avc(q) + afc(q)


def smc(q):
    return avc(q) + q * 2 * (q - 0.35)


# long run style average cost with its marginal curve
def ac(q):
    return 0.3 + (q - 0.55) ** 2


def mc(q):
    return ac(q) + q * 2 * (q - 0.55)


def cost_family(p):
    for f, name, colour, u0, u1 in ((smc, "MC", RED, 0.1, 0.74), (atc, "ATC", BLUE, 0.14, 0.88),
                                    (avc, "AVC", GREEN, 0.1, 0.88), (afc, "AFC", MUTED, 0.11, 0.88)):
        path(p, f, u0, u1, colour)
        end_label(p, f, u1, name, colour)


def long_run(p):
    def lrac(q):
        if q < 0.36:
            return 0.35 + 3.2 * (0.36 - q) ** 2
        if q > 0.6:
            return 0.35 + 3.2 * (q - 0.6) ** 2
        return 0.35
    path(p, lrac, 0.08, 0.9, BLUE)
    end_label(p, lrac, 0.9, "LRAC", BLUE)
    p.seg((0.36, 0), (0.36, 0.35), MUTED, 1.8, True)
    p.label(0.36, -0.085, "MES", INK, 17, "middle")
    p.label(0.1, 0.16, "economies", GREEN, 17)
    p.label(0.9, 0.16, "diseconomies", RED, 17, "end")


def p75():
    return poster("ae-poster-7-5", "7.5", "Costs, Revenue, Profit and Production",
                  "Production, cost curves, scale and profit on one sheet, for A4 or A3.", [
        (3.1, [(1, "1  Short run production", "7.5.1", GREEN, [
            table(["Workers", "TP", "AP", "MP"], [["1", "10", "10", "10"], ["2", "24", "12", "14"], ["3", "39", "13", "15"],
                  ["4", "48", "12", "9"], ["5", "55", "11", "7"]], GREEN, 0.34, 17),
            para("Diminishing returns: as a variable factor is added to a fixed one, MP eventually falls.", 17, GREEN, True)]),
               (1.35, "2  Short run cost curves", "7.5.2", RED, [
            graphs(325, [("MC cuts AVC and ATC at their lowest", "", cost_family)], "Output", "Cost"),
            para("AFC always falls. MC mirrors MP: it rises once returns diminish.", 17, MUTED, False, True)])]),
        (2.9, [(1, "3  Cost formulae", "7.5.2", PURPLE, [
            bullets(["TC = TFC + TVC", "AFC = TFC ÷ Q", "AVC = TVC ÷ Q", "ATC = TC ÷ Q = AFC + AVC", "MC = change in TC ÷ change in Q"], PURPLE, 19),
            para("TFC 100, TVC 150, Q 10: TC 250, ATC 25.", 17, INK, True)]),
               (1.35, "4  Long run average cost", "7.5.3 to 7.5.5", BLUE, [
            graphs(300, [("All factors variable", "MES: lowest output at which LRAC is minimised", long_run)], "Output", "Cost")])]),
        (3.1, [(1.15, "5  Economies and diseconomies", "7.5.6 · 7.5.7", AMBER, [
            terms([("Internal economies", "Technical, purchasing, financial, managerial, marketing, risk-bearing."),
                   ("External economies", "A skilled local workforce, nearby suppliers, shared infrastructure."),
                   ("Internal diseconomies", "Poor communication, control and motivation."),
                   ("External diseconomies", "Congestion, higher rents and wages as the industry grows.")], AMBER, 17),
            para("Returns to scale: output rises more than, the same as or less than inputs (7.5.3).", 17, INK, True)]),
             (1, "6  Revenue and profit", "7.5.8 to 7.5.10", GREEN, [
            bullets(["TR = P × Q", "AR = TR ÷ Q (= price, if one price)", "MR = change in TR ÷ change in Q"], GREEN, 18),
            terms([("Normal profit", "TR = TC: just enough to keep the firm there."),
                   ("Supernormal", "TR above TC: (AR − AC) × Q."),
                   ("Subnormal", "TR below TC.")], GREEN, 17),
            para("TC includes the opportunity cost of enterprise.", 16, MUTED)])]),
    ], ["Diminishing returns is a short run idea; returns to scale is a long run one.",
        "Label cost curves carefully and draw MC through the minimum points."])


# 7.6, poster 1
def pc_firm(price, short_run):
    q = solve(lambda u: mc(u) - price, 0.4, 0.9)

    def fn(p):
        if short_run:
            p.area([(0, price), (q, price), (q, ac(q)), (0, ac(q))], GREEN)
            p.seg((0, ac(q)), (q, ac(q)), MUTED, 1.8, True)
            p.label(-0.015, ac(q) - 0.02, "C", INK, 17, "end")
        p.seg((0, price), (0.88, price), PURPLE, 4)
        p.label(0.9, price - 0.02, "AR=MR", PURPLE, 17)
        path(p, ac, 0.12, 0.86, BLUE)
        end_label(p, ac, 0.86, "AC", BLUE)
        top = solve(lambda u: mc(u) - 0.9, 0.5, 1.0)
        path(p, mc, 0.12, top, RED)
        end_label(p, mc, top, "MC", RED)
        p.guide(q, price, "Q", "P")
    return fn


def monopoly(p):
    a, b = 0.9, 0.7
    q = solve(lambda u: a - 2 * b * u - mc(u), 0.2, 0.7)
    price, cost = a - b * q, ac(q)
    p.area([(0, price), (q, price), (q, cost), (0, cost)], GREEN)
    revenue(p, a, b)
    path(p, ac, 0.12, 0.88, INK, 3)
    end_label(p, ac, 0.88, "AC", INK)
    path(p, mc, 0.2, 0.8, RED)
    end_label(p, mc, 0.8, "MC", RED)
    p.seg((0, cost), (q, cost), MUTED, 1.8, True)
    p.label(-0.015, cost - 0.02, "C", INK, 17, "end")
    p.seg((q, 0), (q, a - 2 * b * q), MUTED, 1.8, True)
    p.guide(q, price, "Q", "P")
    dot(p, q, a - 2 * b * q)


def shutdown(p):
    for f, name, colour, u0, u1 in ((smc, "MC", RED, 0.12, 0.74), (atc, "ATC", BLUE, 0.15, 0.86), (avc, "AVC", GREEN, 0.12, 0.86)):
        path(p, f, u0, u1, colour)
        end_label(p, f, u1, name, colour)
    low_atc = solve(lambda u: smc(u) - atc(u), 0.4, 0.7)
    p.guide(0.35, avc(0.35), "", "P1")
    p.guide(low_atc, atc(low_atc), "", "P2")
    path(p, smc, 0.35, 0.74, RED, 8)


def p76a():
    return poster("ae-poster-7-6", "7.6", "Perfect Competition and Monopoly",
                  "Market structures, perfect competition and monopoly, for A4 or A3. Poster 1 of 2.", [
        (2.8, [(1.6, "1  The structures compared", "7.6.1 · 7.6.2", BLUE, [
            table(["Structure", "Firms", "Product", "Entry", "Information"], [
                ["Perfect competition", "Very many", "Identical", "Free", "Full"],
                ["Monopolistic competition", "Many", "Differentiated", "Easy", "Good, not full"],
                ["Oligopoly", "Few dominate", "Often differentiated", "Hard", "Imperfect"],
                ["Monopoly", "One", "No close substitute", "Blocked", "Imperfect"]], BLUE, 0.3, 16),
            para("Natural monopoly: one firm can supply the market at lower cost than two or more. There are many buyers in each.", 16, MUTED)]),
               (1, "2  Barriers to entry and exit", "7.6.3", AMBER, [
            terms([("Legal", "Patents, licences, state franchises."),
                   ("Market", "Brand loyalty, advertising."),
                   ("Cost", "Economies of scale, high start-up and sunk costs."),
                   ("Physical", "Control of a key site or resource.")], AMBER, 18)])]),
        (3, [(1, "3  Perfect competition: short run", "7.6.4", GREEN, [
            graphs(290, [("Supernormal profit", "", pc_firm(0.62, True))], "Output", "£"),
            para("A price taker produces where MC = MR. Losses are also possible.", 17, MUTED, False, True)]),
             (1, "4  Perfect competition: long run", "7.6.4", GREEN, [
            graphs(290, [("Normal profit only", "", pc_firm(0.3, False))], "Output", "£"),
            para("Entry or exit moves price to minimum AC: productive and allocative efficiency.", 17, MUTED, False, True)])]),
        (3.2, [(1.15, "5  Monopoly", "7.6.4", PURPLE, [
            graphs(320, [("Supernormal profit, short and long run", "", monopoly)], "Output", "£"),
            para("P above MC and not at minimum AC. Possible X-inefficiency, but also dynamic efficiency.", 17, MUTED, False, True)]),
               (1, "6  Shutdown and supply", "7.6.4", RED, [
            graphs(255, [("Perfectly competitive firm", "", shutdown)], "Output", "£"),
            bullets(["Short run: shut if P is below AVC (P1)", "Long run: leave if P is below ATC (P2)", "SR supply curve: MC above AVC (thick)"], RED, 17)])]),
    ], ["Find output where MC = MR first, then read price from AR and cost from AC.",
        "A monopolist sets price or quantity, not both: demand fixes the other."], part=1)


# 7.6, poster 2
def mono_comp(a):
    """AR = a - 0.3q. a = 0.4425 is just tangent to AC: the long run."""
    b, k = 0.3, 1.6
    q = solve(lambda u: a - 2 * b * u - mc(u), 0.2, 0.75)
    price, cost = a - b * q, ac(q)

    def fn(p):
        if price - cost > 0.005:
            p.area([(0, k * price), (q, k * price), (q, k * cost), (0, k * cost)], GREEN)
            p.seg((0, k * cost), (q, k * cost), MUTED, 1.8, True)
            p.label(-0.015, k * cost - 0.045, "C", INK, 17, "end")
        revenue(p, k * a, k * b, u1=0.74)
        path(p, lambda u: k * ac(u), 0.12, 0.86, INK, 3)
        end_label(p, lambda u: k * ac(u), 0.86, "AC", INK)
        path(p, lambda u: k * mc(u), 0.14, 0.75, RED)
        end_label(p, lambda u: k * mc(u), solve(lambda u: k * mc(u) - 0.9, 0.5, 0.9), "MC", RED)
        p.seg((q, 0), (q, k * mc(q)), MUTED, 1.8, True)
        p.guide(q, k * price, "Q", "P")
    return fn


def natural(p):
    a, b = 0.9, 1.0

    def cost(q):
        return 0.2 + 0.07 / q
    revenue(p, a, b, u1=0.8)
    path(p, cost, 0.1, 0.92, INK)
    end_label(p, cost, 0.92, "LRAC", INK)
    p.seg((0, 0.2), (0.94, 0.2), RED, 4)
    p.label(0.96, 0.18, "MC", RED, 18)
    qm = (a - 0.2) / (2 * b)
    p.guide(qm, a - b * qm, "Qm", "Pm")
    p.guide((a - 0.2) / b, 0.2, "Qa", "Pa")


def matrix(x, y, w, k=1):
    left, cw = x + 130, (w - 130) / 2
    text(left + cw, y + 24, "Firm B", 22, BLUE, True, "middle")
    text(x + 4, y + 148, "Firm A", 22, RED, True)
    for j, name in enumerate(("High price", "Low price")):
        text(left + cw * (j + 0.5), y + 56, name, 19, BLUE, True, "middle")
        text(left - 10, y + 108 + j * 76, name, 17, RED, True, "end")
    cells = [[("10", "10"), ("4", "15")], [("15", "4"), ("6", "6")]]
    for i, row in enumerate(cells):
        for j, (a, b) in enumerate(row):
            cx, cy = left + j * cw, y + 68 + i * 76
            rect(cx + 3, cy + 3, cw - 6, 70, "#fbead2" if i == j == 1 else PAPER, LINE, 8)
            text(cx + cw / 2 - 12, cy + 47, a, 28, RED, True, "end")
            text(cx + cw / 2, cy + 47, ",", 28, INK, True, "middle")
            text(cx + cw / 2 + 12, cy + 47, b, 28, BLUE, True)
    return y + 230


def p76b():
    return poster("ae-poster-7-6b", "7.6", "Monopolistic Competition and Oligopoly",
                  "Monopolistic competition, oligopoly, natural monopoly and contestability, for A4 or A3. Poster 2 of 2.", [
        (3, [(1, "1  Monopolistic competition: short run", "7.6.4", GREEN, [
            graphs(290, [("Supernormal profit", "", mono_comp(0.6))], "Output", "£"),
            para("Differentiation gives some power over price. Losses are also possible.", 17, MUTED, False, True)]),
             (1, "2  Long run", "7.6.4", GREEN, [
            graphs(290, [("AR just touches AC: normal profit", "", mono_comp(0.4425))], "Output", "£"),
            para("Free entry removes supernormal profit. Output is below minimum AC.", 17, MUTED, False, True)])]),
        (3, [(1.2, "3  Prisoner's Dilemma", "7.6.4", RED, [
            drawing(232, matrix),
            para("Profits (A, B). Each does better by cutting price whatever the other does, so both may end at 6, 6.", 17)]),
             (1, "4  Oligopoly behaviour", "7.6.4", PURPLE, [
            terms([("Interdependence", "Each firm must consider how rivals may react."),
                   ("Collusion", "Agreeing on price or output to raise joint profit; often illegal."),
                   ("Price competition", "Price cuts, which risk a price war."),
                   ("Non-price competition", "Branding, quality, service, loyalty schemes.")], PURPLE, 17)])]),
        (3.2, [(1.15, "5  Natural monopoly", "7.6.1 · 7.6.4", BLUE, [
            graphs(300, [("LRAC falls across market demand", "", natural)], "Q", "£"),
            para("At Qa (price = MC) the firm makes a loss, so a subsidy may be needed.", 17, MUTED, False, True)]),
               (1, "6  Contestability", "7.6.4 · 7.6.5", AMBER, [
            terms([("Contestable", "Free entry and exit with no sunk costs."),
                   ("Effect", "The threat of entry may keep price near AC."),
                   ("Concentration ratio", "Combined market share of the largest n firms."),
                   ("Example", "Shares 30, 25, 15, 10: four-firm ratio = 80%.")], AMBER, 18)])]),
    ], ["Compare structures using price, output, profit and efficiency, short run and long run.",
        "In oligopoly, behaviour matters as much as the number of firms."], part=2)


# 7.7
def integration(x, y, w, k=1):
    cx = x + w / 2

    def box(bx, by, label, colour):
        rect(bx - 120, by, 240, 54, colour, rx=10)
        text(bx, by + 35, label, 20, "#fff", True, "middle")
    box(cx, y + 6, "Supplier", MUTED)
    box(cx, y + 116, "THE FIRM", BLUE)
    box(cx, y + 226, "Retailer", MUTED)
    box(cx - 380, y + 116, "Same stage rival", GREEN)
    box(cx + 380, y + 116, "Unrelated industry", PURPLE)
    arrow(cx, y + 112, cx, y + 66, RED, 5)
    arrow(cx, y + 174, cx, y + 220, RED, 5)
    arrow(cx - 126, y + 143, cx - 254, y + 143, GREEN, 5)
    arrow(cx + 126, y + 143, cx + 254, y + 143, PURPLE, 5)
    text(cx + 14, y + 94, "backward vertical", 18, RED, True)
    text(cx + 14, y + 204, "forward vertical", 18, RED, True)
    text(cx - 190, y + 128, "horizontal", 18, GREEN, True, "middle")
    text(cx + 190, y + 128, "conglomerate", 18, PURPLE, True, "middle")
    return y + 290


def p77():
    return poster("ae-poster-7-7", "7.7", "Growth and Survival of Firms",
                  "Firm size, integration, cartels and the principal-agent problem, for A4 or A3.", [
        (2.2, [(1, "1  Why firms differ in size", "7.7.1 · 7.7.2", BLUE, [
            columns([("Small firms survive", BLUE, ["Niche or local markets, personal service, few economies of scale, owners' choice, limited finance."]),
                     ("Firms grow large", GREEN, ["Economies of scale, market power, higher profit and spreading risk."]),
                     ("Internal growth", PURPLE, ["Organic growth by investing more; diversification into new products or markets."])], 19)])]),
        (4.1, [(1, "2  External growth: mergers and takeovers", "7.7.3", RED, [
            drawing(292, integration),
            table(["Type", "Possible reasons", "Possible consequences"], [
                ["Horizontal", "Economies of scale, market share", "Less competition, job cuts"],
                ["Vertical", "Secure supplies or outlets", "More control; harder for rivals"],
                ["Conglomerate", "Spread risk", "Management may be stretched"]], RED, 0.2, 16)])]),
        (3, [(1, "3  Cartels", "7.7.4", AMBER, [
            para("Firms agree to fix prices or limit output.", 19, AMBER, True),
            bullets(["Works better with few firms, similar products and similar costs", "Needs barriers to entry and a way to detect cheating",
                     "Higher price, lower output, less consumer surplus", "Members may cheat; often illegal"], AMBER, 19)]),
             (1, "4  Principal-agent problem", "7.7.5", PURPLE, [
            flow(["Owners (principals)", "Managers (agents)"], PURPLE, 19, 64),
            para("Managers know more and may pursue growth, status or an easier life instead of profit.", 19),
            para("Possible remedies", 19, PURPLE, True),
            bullets(["Share options and profit-related pay", "Monitoring by directors and shareholders"], PURPLE, 18)])]),
    ], ["Name the type of integration from the stage of production in the context.",
        "Weigh the effects on firms, consumers, workers and suppliers."])


# 7.8
def objectives(p):
    a, b = 0.9, 0.7
    profit = solve(lambda u: a - 2 * b * u - mc(u), 0.2, 0.7)
    rev = a / (2 * b)
    sales = solve(lambda u: a - b * u - ac(u), 0.6, 0.95)
    revenue(p, a, b, u1=0.88)
    path(p, ac, 0.12, 0.88, INK, 3)
    end_label(p, ac, 0.88, "AC", INK)
    path(p, mc, 0.2, 0.8, RED)
    end_label(p, mc, 0.8, "MC", RED)
    for q, v, name in ((profit, a - b * profit, "Qp"), (rev, a - b * rev, "Qr"), (sales, a - b * sales, "Qs")):
        p.guide(q, v, name)
    dot(p, profit, mc(profit), RED)
    dot(p, rev, 0.0, PURPLE)


def market(a, b):
    def fn(p):
        cost = 0.25
        q = (a - cost) / (2 * b)
        revenue(p, a, b, u1=min(0.82, (a - 0.08) / b))
        p.seg((0, cost), (0.9, cost), RED, 3)
        p.label(0.92, cost - 0.02, "MC", RED, 17)
        p.guide(q, a - b * q, "Q", "P")
    return fn


def total_revenue(p):
    path(p, lambda q: 3.4 * q * (0.9 - q), 0.0, 0.9, GREEN)
    p.label(0.78, 0.5, "TR", GREEN)
    p.guide(0.45, 3.4 * 0.45 * 0.45, "MR = 0")
    p.label(0.2, 0.08, "elastic", GREEN, 17, "middle")
    p.label(0.68, 0.08, "inelastic", RED, 17, "middle")


def kinked(p):
    p.seg((0.06, 0.717), (0.45, 0.6), BLUE)
    p.seg((0.45, 0.6), (0.85, 0.2), BLUE)
    p.label(0.86, 0.17, "AR", BLUE, 18)
    p.seg((0.06, 0.699), (0.45, 0.465), PURPLE)
    p.seg((0.45, 0.465), (0.45, 0.15), PURPLE, 3, True)
    p.seg((0.45, 0.15), (0.52, 0.01), PURPLE)
    p.label(0.3, 0.44, "MR", PURPLE, 18)
    for a, name, colour in ((0.15, "MC1", RED), (0.28, "MC2", AMBER)):
        p.seg((0.2, a + 0.04), (0.72, a + 0.144), colour, 3)
        p.label(0.74, a + 0.13, name, colour, 17)
    p.guide(0.45, 0.6, "Q", "P")


def p78():
    return poster("ae-poster-7-8", "7.8", "Objectives and Pricing Policies of Firms",
                  "Objectives, price discrimination, pricing and revenue on one sheet, for A4 or A3.", [
        (3.1, [(1.35, "1  Different objectives", "7.8.1 · 7.8.2", BLUE, [
            graphs(320, [("Three output levels", "", objectives)], "Output", "£")]),
               (1, "2  What each means", "7.8.2", PURPLE, [
            terms([("Qp: profit maximisation", "MC = MR."),
                   ("Qr: revenue maximisation", "MR = 0."),
                   ("Qs: sales maximisation", "AC = AR: largest output without a loss."),
                   ("Survival", "Cover costs through a difficult period."),
                   ("Satisficing", "Earn enough profit to satisfy owners while pursuing other aims.")], PURPLE, 18)])]),
        (3.1, [(1.7, "3  Third degree price discrimination", "7.8.3", GREEN, [
            graphs(255, [("Less elastic market: higher price", "", market(0.9, 1.0)),
                         ("More elastic market: lower price", "", market(0.65, 0.4))], "Q", "P"),
            para("Needs market power, separate markets with different PEDs and no resale.", 17, INK, True, True)]),
               (1, "4  Degrees and effects", "7.8.3", AMBER, [
            terms([("First", "Each unit at the buyer's maximum price."),
                   ("Second", "Price varies with the quantity bought."),
                   ("Third", "Different prices for different groups."),
                   ("Effects", "More profit and often less consumer surplus; some may gain access.")], AMBER, 17)])]),
        (3.2, [(1, "5  PED and revenue", "7.8.5", GREEN, [
            graphs(275, [("Straight line demand", "", total_revenue)], "Q", "TR"),
            para("TR is highest where PED = 1 and MR = 0.", 16, MUTED, False, True)]),
             (1, "6  Kinked demand", "7.8.5", RED, [
            graphs(275, [("Why price may stick", "", kinked)]),
            para("Rivals follow cuts, not rises. MC can move in the gap.", 16, MUTED, False, True)]),
             (0.9, "7  Other pricing", "7.8.4", PURPLE, [
            terms([("Limit pricing", "Set low enough to deter entry."),
                   ("Predatory pricing", "Below cost to drive out a rival; often illegal."),
                   ("Price leadership", "Others follow one firm's price.")], PURPLE, 18)])]),
    ], ["Show the output for each objective on one diagram and compare price and profit.",
        "The kinked demand curve explains price rigidity, not how the first price was set."])


ALL = {"7.5": p75, "7.6": p76a, "7.6b": p76b, "7.7": p77, "7.8": p78}

if __name__ == "__main__":
    problems = []
    for num in sys.argv[1:] or ALL:
        problems += ALL[num]()
        print(num, "done")
    sys.exit("\n".join(problems) if problems else None)
