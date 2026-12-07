"""A Level Economics Unit 10 posters. Run: python3 tools/posters/unit_10.py [10.2 ...]
Writes artifacts_src/ae-poster-10-n/ and local PDF/PNG copies in Media/Posters/."""
import sys

from curves import dot, end_label, path, solve
from diagrams import graphs
from poster_grid import *


# 10.1
def p101():
    return poster("ae-poster-10-1", "10.1", "Macroeconomic Policy Objectives",
                  "The government's macroeconomic objectives, how they are measured and how they interact, for A4 or A3.", [
        (4.0, [(1, "1  The objectives and how they are measured", "10.1.1", BLUE, [
            table(["Objective", "A government may aim for", "Possible indicator"], [
                ["Price stability", "Low and stable inflation, often with a target", "Consumer prices index"],
                ["Balance of payments", "No large, lasting imbalance", "Current account as % of GDP"],
                ["Low unemployment", "Moving towards full employment", "Claimant count; labour force survey"],
                ["Economic growth", "A sustained rise in real output", "Real GDP and real GDP per head"],
                ["Development", "Wider improvements in living standards", "HDI and other composite measures"],
                ["Sustainability", "Growth that protects future resources", "Emissions; resource depletion"],
                ["Redistribution", "A fairer share of income and wealth", "Gini coefficient; quintile shares"]],
                BLUE, 0.22, 19)])]),
        (2.6, [(1, "2  Objectives may clash", "10.1.1", RED, [
            terms([("Growth and price stability", "Fast growth in AD may add to inflation."),
                   ("Unemployment and inflation", "Lower unemployment may push up wages and prices."),
                   ("Growth and balance of payments", "Higher incomes may draw in more imports."),
                   ("Growth and sustainability", "More output may mean more pollution and depletion.")], RED, 18)]),
               (1, "3  Objectives may support", "10.1.1", GREEN, [
            terms([("Growth and employment", "More output usually needs more workers."),
                   ("Supply-side gains", "Higher productivity may raise growth, restrain inflation and aid exports."),
                   ("Low inflation", "Stable prices may encourage investment and keep exports competitive."),
                   ("Education and health", "May support growth, development and equity together.")], GREEN, 18)])]),
        (2.0, [(1, "4  Why priorities differ", "10.1.1", PURPLE, [
            columns([("State of the economy", PURPLE, ["A recession may put jobs first; high inflation may put prices first."]),
                     ("Level of development", BLUE, ["Lower income economies may stress growth and poverty reduction."]),
                     ("Politics and values", AMBER, ["Governments differ on fairness and on the role of the state."]),
                     ("Time horizon", GREEN, ["Short term gains may be traded against long term sustainability."])], 18)])]),
    ], ["Name an indicator for each objective and say what has happened to it.",
        "State which objective matters most in the context, and why."])


# 10.2
def aggregate_supply(u):
    return 0.18 + 0.025 / (0.86 - u)


def ad_as(p):
    path(p, aggregate_supply, 0.04, 0.825, GREEN)
    p.label(0.82, 0.93, "AS", GREEN, 18, "end")
    for a, name, n, u1 in ((0.62, "AD1", "1", 0.6), (0.92, "AD2", "2", 0.86), (1.2, "AD3", "3", 0.92)):
        p.curve((a, -0.8), name, BLUE, 0.2, u1)
        u = solve(lambda q: a - 0.8 * q - aggregate_supply(q), 0.05, 0.855)
        p.guide(u, aggregate_supply(u), "Y" + n, "P" + n)


def phillips(p):
    def f(u):
        return 0.05 + 0.1 / u
    path(p, f, 0.12, 0.88, RED)
    end_label(p, f, 0.88, "PC", RED)
    for u, a, b in ((0.18, "U1", "π1"), (0.5, "U2", "π2")):
        p.guide(u, f(u), a, b)


def augmented(p):
    def curve(base):
        return lambda u: base + 0.12 * (1 / (u + 0.05) - 1 / 0.6)
    low, high = curve(0.15), curve(0.45)
    for f, name, colour in ((low, "SRPC1", BLUE), (high, "SRPC2", PURPLE)):
        path(p, f, 0.14, 0.82, colour)
        end_label(p, f, 0.82, name, colour)
    p.seg((0.55, 0), (0.55, 0.88), RED, 4)
    p.label(0.55, 0.91, "LRPC", RED, 18, "middle")
    p.label(0.55, -0.085, "NRU", INK, 17, "middle")
    p.guide(0.35, low(0.35), "U1", "π1")
    p.guide(0.55, 0.45, "", "π2")
    dot(p, 0.55, 0.15)
    for u, v, name in ((0.575, 0.18, "A"), (0.32, low(0.35) + 0.04, "B"), (0.575, 0.48, "C")):
        p.label(u, v, name, INK, 18)


def p102():
    return poster("ae-poster-10-2", "10.2", "How Macroeconomic Problems Link",
                  "How inflation, the exchange rate, growth, the balance of payments and unemployment interact, for A4 or A3.", [
        (2.2, [(1, "1  Value of money and the balance of payments", "10.2.1 · 10.2.2", BLUE, [
            para("Inflation lowers the internal value of money; a depreciation lowers its external value.", 18, BLUE, True, True),
            flow(["Higher inflation than rivals", "Exports less competitive", "Current account may worsen", "Currency may depreciate"], BLUE, 17, 66),
            flow(["Currency depreciates", "Import prices rise", "Cost-push inflation may follow"], RED, 17, 54)])]),
        (3.0, [(1.5, "2  Growth and inflation", "10.2.3", GREEN, [
            graphs(300, [("AD grows with little change in potential", "", ad_as)], "Y", "P"),
            para("Little inflation with spare capacity; more as it runs out. Growth in AS may offset this.", 17, MUTED, False, True)]),
               (1, "3  Growth and the balance", "10.2.4", AMBER, [
            terms([("May worsen it", "Rising incomes draw in imports, and firms may import capital goods."),
                   ("May improve it", "Export-led growth, or higher productivity that makes goods competitive."),
                   ("Depends on", "The marginal propensity to import and the source of growth.")], AMBER, 18)])]),
        (3.2, [(1, "4  Traditional Phillips curve", "10.2.5", RED, [
            graphs(310, [("A short run trade-off", "", phillips)], "U %", "Inf"),
            para("Lower unemployment may come with higher inflation (π).", 17, MUTED, False, True)]),
               (1.35, "5  Expectations-augmented", "10.2.5", PURPLE, [
            graphs(310, [("Short and long run", "", augmented)], "U %", "Inf"),
            para("A to B: demand cuts unemployment. B to C: expected inflation rises and unemployment returns to the natural rate (NRU).",
                 17, MUTED, False, True)])]),
        (1.1, [(1, "6  Policy meaning", "10.2.5", BLUE, [
            para("Holding unemployment below the natural rate may only raise inflation in the long run. "
                 "Supply-side policy may lower the natural rate itself.", 19, BLUE, True, True)])]),
    ], ["Set out each link step by step, then give a condition under which it may not hold.",
        "Distinguish a movement along a Phillips curve from a shift of it."])


# 10.3
def laffer(p):
    def f(u):
        return 0.82 * (1 - ((u - 0.45) / 0.45) ** 2)
    path(p, f, 0.0, 0.9, PURPLE)
    p.guide(0.45, f(0.45), "t*", "R")
    p.label(0.915, 0.03, "100%", INK, 16)


def p103():
    return poster("ae-poster-10-3", "10.3", "How Effective Is Macroeconomic Policy?",
                  "Policy options, their limits, conflicts and government failure on one sheet, for A4 or A3.", [
        (3.0, [(1, "1  Policy options", "10.3.1", BLUE, [
            table(["Policy", "May help", "Effectiveness depends on"], [
                ["Fiscal", "AD, jobs, growth, redistribution", "Multiplier size, debt level, time lags"],
                ["Monetary", "Inflation and AD", "Confidence, bank lending, how low rates already are"],
                ["Supply-side: market-based", "Incentives, competition, flexibility", "Response of firms and workers; equity effects"],
                ["Supply-side: interventionist", "Skills, infrastructure, research", "Cost, good targeting, long lags"],
                ["Exchange rate", "Current account, inflation", "Elasticities, spare capacity, reserves"],
                ["International trade", "Growth through trade; protection", "Partners' response, retaliation, efficiency"]],
                BLUE, 0.27, 18)])]),
        (3.15, [(1, "2  The Laffer curve", "10.3.1", PURPLE, [
            graphs(285, [("Tax rate and tax revenue", "", laffer)], "Rate", "T"),
            para("Above t*, a higher rate may reduce revenue. Where t* lies is disputed.", 17, MUTED, False, True)]),
               (1.2, "3  Problems and conflicts", "10.3.2", RED, [
            terms([("Higher interest rates", "May curb inflation but slow growth and raise the currency."),
                   ("Expansionary fiscal policy", "May cut unemployment but add to inflation, imports and debt."),
                   ("Devaluation", "May help the current account but raise import prices."),
                   ("Protection", "May save some jobs but invite retaliation.")], RED, 18)])]),
        (1.6, [(1, "4  Using a policy mix", "10.3.2", GREEN, [
            columns([("Match the tool", GREEN, ["Aim each instrument at the objective it is likely to affect most."]),
                     ("Combine", BLUE, ["Use demand-side policy for the short run and supply-side for the long run."]),
                     ("Check side effects", AMBER, ["A second policy may offset the harm done by the first."])], 18)])]),
        (2.0, [(1, "5  Government failure in macroeconomic policy", "10.3.3", AMBER, [
            flow(["Poor data and forecasts", "Time lags", "Wrong timing or size of policy", "Greater instability or debt"], AMBER, 17, 68),
            bullets(["Political pressure may favour short term gains over long term stability",
                     "Responses of households and firms may differ from those expected",
                     "The outcome may be worse than if the government had done nothing"], AMBER, 17)])]),
    ], ["Say which policy is likely to work best, for which objective and in what conditions.",
        "Weigh time lags, side effects and the starting position of the economy."])


ALL = {"10.1": p101, "10.2": p102, "10.3": p103}

if __name__ == "__main__":
    problems = []
    for num in sys.argv[1:] or ALL:
        problems += ALL[num]()
        print(num, "done")
    sys.exit("\n".join(problems) if problems else None)
