"""A Level Economics posters 9.2 to 9.4 (9.4 is two posters). Run: python3 tools/posters/unit_9.py [9.4b ...]
Writes artifacts_src/ae-poster-9-n/ and local PDF/PNG copies in Media/Posters/. 9.1's posters were made separately."""
import math
import sys

from curves import end_label, path
from diagrams import graphs
from poster_grid import *


# 9.2
def cycle(p):
    def trend(u):
        return 0.22 + 0.5 * u

    def actual(u):
        return trend(u) + 0.15 * math.sin(4 * math.pi * u)
    path(p, trend, 0.03, 0.9, MUTED, 3, True)
    p.label(0.91, trend(0.9) - 0.02, "trend", MUTED, 17)
    path(p, actual, 0.03, 0.9, BLUE)
    end_label(p, actual, 0.9, "actual", BLUE)
    for u, v, name, colour in ((0.625, 0.75, "boom", GREEN), (0.76, 0.43, "downturn", AMBER),
                               (0.375, 0.17, "recession", RED), (0.485, 0.62, "recovery", PURPLE)):
        p.label(u, v, name, colour, 17, "middle")
    p.arrow((0.625, trend(0.625) + 0.01), (0.625, actual(0.625) - 0.01), GREEN)
    p.arrow((0.375, trend(0.375) - 0.005), (0.375, actual(0.375) + 0.01), RED)


def ppc(p):
    for r, name, colour in ((0.6, "PPC1", MUTED), (0.82, "PPC2", BLUE)):
        path(p, lambda u, r=r: math.sqrt(max(r * r - u * u, 0)), 0.0, r, colour)
        p.label(r, 0.04, name, colour, 16)
    for u, v, name in ((0.2, 0.25, "A"), (0.42, 0.43, "B")):
        x, y = p.xy(u, v)
        svg.append(f'<circle cx="{x}" cy="{y}" r="6" fill="{INK}"/>')
        p.label(u - 0.04, v + 0.03, name, INK, 18, "end")
    p.arrow((0.23, 0.275), (0.4, 0.41), GREEN)


def p92():
    return poster("ae-poster-9-2", "9.2", "Economic Growth and Sustainability",
                  "Actual and potential growth, the business cycle, and inclusive and sustainable growth on one sheet, for A4 or A3.", [
        (3.3, [(1, "1  Actual and potential", "9.2.1 · 9.2.2", GREEN, [
            graphs(270, [("Two kinds of growth", "", ppc)], "Good X", "Y"),
            terms([("A to B: actual growth", "Output rises using spare resources."),
                   ("PPC1 to PPC2: potential growth", "Productive capacity rises.")], GREEN, 17)]),
               (1.4, "2  The business cycle", "9.2.2 · 9.2.3", BLUE, [
            graphs(320, [("Actual output around its trend", "", cycle)], "Time", "Output"),
            para("Arrows show output gaps: actual minus potential output. Positive gaps may add inflation; negative gaps leave spare capacity.",
                 17, MUTED, False, True)])]),
        (1.9, [(1, "3  Causes and stabilisers", "9.2.3", AMBER, [
            columns([("Causes of the cycle", AMBER, ["Changes in AD and confidence, multiplier and accelerator effects, "
                                                    "credit, stock building and external shocks."]),
                     ("Automatic stabilisers", BLUE, ["In a boom tax revenue rises and benefit spending falls; in a recession "
                                                      "the reverse. No new decision is needed."])], 18)])]),
        (2.0, [(1, "4  Policies to promote growth", "9.2.4", PURPLE, [
            table(["Policy", "May raise", "Possible limit"], [
                ["Fiscal and monetary", "AD, so actual growth", "Inflation if little spare capacity; time lags"],
                ["Supply-side", "LRAS, so potential growth", "Slow and often costly"],
                ["Trade and investment", "Capital, technology and markets", "Depends on conditions abroad"]], PURPLE, 0.26, 18)])]),
        (2.5, [(1, "5  Inclusive growth", "9.2.5", GREEN, [
            para("Growth whose benefits and opportunities are shared widely across society.", 18, GREEN, True),
            bullets(["Growth may raise incomes and tax revenue, yet widen gaps",
                     "Education, training and healthcare for all",
                     "Progressive taxes, benefits and access to credit",
                     "Infrastructure for poorer regions"], GREEN, 17)]),
               (1, "6  Sustainable growth", "9.2.6", RED, [
            para("Growth that meets present needs without harming the ability of future generations to meet theirs.", 18, RED, True),
            bullets(["Risks: resource depletion, pollution, climate change",
                     "Use renewable resources and conserve others",
                     "Taxes, permits, regulation, subsidies, international agreements",
                     "Trade-off: costs now for benefits later"], RED, 17)])]),
    ], ["Say whether a policy raises actual or potential growth, and show it on a diagram.",
        "Judge growth by who gains and what it costs the environment, not only by its rate."])


# 9.3
def above_equilibrium(p):
    d, s = (0.9, -0.8), (0.1, 0.8)
    p.curve(d, "ADL", BLUE, 0.08, 0.82)
    p.curve(s, "ASL", GREEN, 0.08, 0.9)
    p.seg((0, 0.68), (0.82, 0.68), RED, 4)
    p.label(0.85, 0.66, "W1", RED, 17)
    p.guide(0.275, 0.68, "LD", "")
    p.guide(0.725, 0.68, "LS", "")


def sticky(p):
    s = (0.1, 0.8)
    p.curve((0.92, -0.8), "ADL1", MUTED, 0.14, 0.82)
    p.curve((0.66, -0.8), "ADL2", BLUE, 0.08, 0.68)
    p.curve(s, "ASL", GREEN, 0.08, 0.82)
    w = 0.51
    p.seg((0, w), (0.55, w), RED, 4)
    p.guide((0.66 - w) / 0.8, w, "L2", "W")
    p.guide((0.92 - w) / 0.8, w, "L1", "")


def natural_rate(p):
    d, s, lf = (0.9, -0.8), (0.1, 0.8), (-0.7, 2.0)
    u, w = p.meet(d, s)
    p.curve(d, "ADL", BLUE, 0.08, 0.84)
    p.curve(s, "ASL", GREEN, 0.08, 0.84)
    p.curve(lf, "LF", PURPLE, 0.37, 0.8)
    total = (w - lf[0]) / lf[1]
    p.seg((u, w), (total, w), RED, 6)
    p.guide(u, w, "L1", "W")
    p.guide(total, w, "L2", "")


def p93():
    return poster("ae-poster-9-3", "9.3", "Employment and Unemployment",
                  "Full employment, types of unemployment, the natural rate, mobility and policies on one sheet, for A4 or A3.", [
        (2.0, [(1, "1  Key ideas", "9.3.1 to 9.3.3", BLUE, [
            columns([("Full employment", BLUE, ["The highest sustainable use of the labour force. Some unemployment remains."]),
                     ("Equilibrium", GREEN, ["Unemployment when the labour market clears: mainly frictional and structural."]),
                     ("Disequilibrium", RED, ["Labour supply exceeds demand at the going wage, e.g. demand-deficient."]),
                     ("Voluntary or not", PURPLE, ["Choosing not to work at the going wage, or unable to find work at it."])], 17)])]),
        (3.0, [(1.5, "2  Disequilibrium unemployment", "9.3.2", RED, [
            graphs(290, [("Wage above equilibrium", "", above_equilibrium), ("Demand falls, wage sticks", "", sticky)], "L", "W"),
            para("Excess supply of labour: LD to LS, or L2 to L1.", 17, MUTED, False, True)]),
               (1, "3  Natural rate", "9.3.4", PURPLE, [
            graphs(290, [("Labour market in balance", "", natural_rate)], "L", "W"),
            para("L1 to L2: in the labour force (LF) but not taking jobs at W.", 17, MUTED, False, True)])]),
        (2.4, [(1, "4  What sets the natural rate", "9.3.4", AMBER, [
            bullets(["Occupational and geographical mobility", "Information about vacancies", "Benefits and taxes",
                     "Trade union power and minimum wages", "Skills and the structure of industry"], AMBER, 17),
            para("Demand-side policy alone is unlikely to lower it for long.", 17, AMBER, True)]),
               (1, "5  Patterns and mobility", "9.3.5 · 9.3.6", GREEN, [
            terms([("Patterns and trends", "Compare age, sex, region, sector, duration and change over time."),
                   ("Geographical mobility", "Limited by housing costs, family ties and transport."),
                   ("Occupational mobility", "Limited by skills, qualifications and licensing."),
                   ("Hysteresis", "Long unemployment may erode skills and raise the natural rate.")], GREEN, 17)])]),
        (2.35, [(1, "6  Policies to reduce unemployment", "9.3.7", BLUE, [
            table(["Type", "Possible policy", "Possible limit"], [
                ["Cyclical", "Lower taxes or interest rates, more government spending", "Inflation, debt and time lags"],
                ["Structural", "Retraining, relocation help, regional policy", "Slow, costly; workers may not move"],
                ["Frictional", "Better job information, benefit reform", "May worsen job matching"],
                ["Real wage", "Reduce labour market rigidities", "Lower incomes for some workers"]], BLUE, 0.18, 17)])]),
    ], ["Identify the type of unemployment before recommending a policy.",
        "Judge cost, time lags, the inflation risk and how much spare capacity there is."])


# 9.4 poster 1
def p94a():
    return poster("ae-poster-9-4", "9.4", "Money and Banking",
                  "Money, the quantity theory, commercial banks, credit creation and the money supply on one sheet, for A4 or A3.", [
        (2.3, [(1, "1  Functions of money", "9.4.1", BLUE, [
            columns([("Medium of exchange", BLUE, ["Accepted in payment, so barter is not needed."]),
                     ("Store of value", GREEN, ["Holds purchasing power for later, though inflation erodes it."]),
                     ("Unit of account", PURPLE, ["A common measure for comparing values."]),
                     ("Deferred payment", AMBER, ["Debts can be set and settled later."])], 17),
            para("Good money is acceptable, durable, portable, divisible, scarce and hard to forge.", 18, BLUE, True, True)])]),
        (2.05, [(1, "2  Money supply", "9.4.2", GREEN, [
            para("The total stock of money in an economy at a point in time.", 19, GREEN, True),
            para("Narrow measures: cash and very liquid deposits. Broad measures also include less liquid deposits.", 18)]),
               (1, "3  Quantity theory of money", "9.4.3", PURPLE, [
            boxed("MV = PT", PURPLE, 30),
            para("Money supply × velocity = price level × transactions. Example: 200 × 5 = 2 × 500.", 18),
            para("If V and T are constant, a rise in M raises P in proportion. Both may in fact change.", 17, MUTED)])]),
        (3.45, [(1, "4  Commercial banks", "9.4.4", AMBER, [
            terms([("Functions", "Demand and savings accounts, overdrafts and loans."),
                   ("Assets and liabilities", "Cash, securities and loans; deposits and equity."),
                   ("Reserve ratio", "Reserves ÷ deposits."),
                   ("Capital ratio", "Capital ÷ risk-weighted assets."),
                   ("Objectives", "Liquidity, security and profitability. Safer, liquid assets tend to earn less.")], AMBER, 17)]),
               (1.1, "5  Credit creation", "9.4.5", RED, [
            para("£1 000 is deposited and banks keep 10%:", 18),
            table(["Round", "Deposit £", "Reserve £", "Lent £"], [["1", "1 000", "100", "900"], ["2", "900", "90", "810"],
                  ["3", "810", "81", "729"], ["...", "...", "...", "..."], ["Total", "10 000", "1 000", "9 000"]], RED, 0.22, 17),
            boxed("Credit multiplier = 1 ÷ reserve ratio = 10", RED, 18),
            para("Less if banks hold extra reserves or people hold cash or will not borrow.", 16, MUTED)])]),
        (2.0, [(1, "6  Other causes of money supply changes", "9.4.5", BLUE, [
            table(["Cause", "Money supply tends to rise when"], [
                ["Central bank", "It cuts its policy rate or eases reserve rules"],
                ["Deficit financing", "Government borrows from the banking system"],
                ["Quantitative easing", "The central bank creates money to buy assets"],
                ["Balance of payments", "Money flows in from a surplus that is not offset"]], BLUE, 0.3, 17)])]),
    ], ["Link bank lending to the money supply, then to interest rates, AD and prices.",
        "State the assumptions before using MV = PT to explain inflation."], part=1)


# 9.4 poster 2
def demand_for_money(u):
    return 0.2 + 2.4 * max(0, 0.6 - u) ** 2


def money_supply(p, u, name, colour):
    p.seg((u, 0), (u, 0.86), colour, 4)
    p.label(u, 0.89, name, colour, 17, "middle")


def keynesian(p):
    path(p, demand_for_money, 0.08, 0.86, BLUE)
    end_label(p, demand_for_money, 0.86, "LP", BLUE)
    for u, ms, r, q, colour in ((0.22, "MS1", "r1", "M1", MUTED), (0.38, "MS2", "r2", "M2", GREEN)):
        money_supply(p, u, ms, colour)
        p.guide(u, demand_for_money(u), q, r)


def trap(p):
    path(p, demand_for_money, 0.08, 0.9, BLUE)
    end_label(p, demand_for_money, 0.9, "LP", BLUE)
    money_supply(p, 0.64, "MS1", MUTED)
    money_supply(p, 0.82, "MS2", GREEN)
    p.guide(0.64, 0.2, "M1", "r")
    p.guide(0.82, 0.2, "M2", "")


def loanable(p):
    d, s1, s2 = (0.88, -0.8), (0.2, 0.7), (0.0, 0.7)
    p.curve(d, "DLF", BLUE, 0.08, 0.82)
    p.curve(s1, "S1", MUTED, 0.08, 0.82)
    p.curve(s2, "S2", GREEN, 0.1, 0.82)
    p.guide(*p.meet(d, s1), "Q1", "r1")
    p.guide(*p.meet(d, s2), "Q2", "r2")


def p94b():
    return poster("ae-poster-9-4b", "9.4", "Inflation and Interest Rates",
                  "Policies against inflation, liquidity preference and theories of the interest rate on one sheet, for A4 or A3.", [
        (2.8, [(1, "1  Policies to reduce inflation", "9.4.6", RED, [
            table(["Policy", "How it may work", "Possible limit"], [
                ["Higher interest rates", "Less borrowing and spending, so lower AD", "Time lags; slower growth and jobs"],
                ["Tighter money and credit", "Limits bank lending", "Hard to control the money supply"],
                ["Higher taxes, less spending", "Reduces AD", "Politically hard; may raise unemployment"],
                ["Supply-side policy", "Raises productivity and capacity", "Slow to work"],
                ["Exchange rate rise", "Cheaper imports", "Exports may suffer"]], RED, 0.27, 18),
            para("Match the policy to the cause: demand-pull, cost-push or monetary growth.", 18, RED, True, True)])]),
        (2.25, [(1, "2  Demand for money: liquidity preference", "9.4.7", PURPLE, [
            columns([("Transactions", PURPLE, ["Money for everyday spending. Rises with income."]),
                     ("Precautionary", BLUE, ["Money for unexpected events. Also rises with income."]),
                     ("Speculative", GREEN, ["Money held instead of bonds. Higher when interest rates are low."])], 18),
            para("Bond prices and interest rates move in opposite directions.", 18, PURPLE, True, True)])]),
        (3.1, [(1.6, "3  Keynesian theory", "9.4.7 · 9.4.8", BLUE, [
            graphs(300, [("More money, lower rate", "", keynesian), ("Liquidity trap", "", trap)], "M", "r"),
            para("In a liquidity trap extra money is held idle, so the interest rate may not fall.", 17, MUTED, False, True)]),
               (1, "4  Loanable funds", "9.4.8", GREEN, [
            graphs(300, [("More saving, lower rate", "", loanable)], "Funds", "r"),
            para("Rate set by the supply of savings and the demand to borrow.", 17, MUTED, False, True)])]),
        (1.4, [(1, "5  Comparing the two theories", "9.4.8", AMBER, [
            columns([("Keynesian", BLUE, ["Interest is the reward for giving up liquidity; set in the money market."]),
                     ("Loanable funds", GREEN, ["Interest is the price of borrowing; set by saving and investment."])], 18)])]),
    ], ["For inflation, say what is causing it before judging a policy.",
        "Label the axes r and quantity of money (or funds) and show the shift clearly."], part=2)


ALL = {"9.2": p92, "9.3": p93, "9.4": p94a, "9.4b": p94b}

if __name__ == "__main__":
    problems = []
    for num in sys.argv[1:] or ALL:
        problems += ALL[num]()
        print(num, "done")
    sys.exit("\n".join(problems) if problems else None)
