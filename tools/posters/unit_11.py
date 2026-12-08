"""A Level Economics Unit 11 posters. Run: python3 tools/posters/unit_11.py [11.2 ...]
Writes artifacts_src/ae-poster-11-n/ and local PDF/PNG copies in Media/Posters/."""
import math
import sys

from curves import path
from diagrams import graphs
from poster_grid import *


# 11.1
def p111():
    return poster("ae-poster-11-1", "11.1", "Correcting the Balance of Payments",
                  "The balance of payments accounts and the policies that may correct a disequilibrium, for A4 or A3.", [
        (2.6, [(1, "1  The accounts", "11.1.1", BLUE, [
            columns([("Current account", BLUE, ["Trade in goods and services.", "Primary income: wages, interest, profits, dividends.",
                                                "Secondary income: transfers."]),
                     ("Financial account", GREEN, ["Direct investment.", "Portfolio investment.", "Other flows and reserve assets."]),
                     ("Capital account", PURPLE, ["Capital transfers, such as debt forgiveness.",
                                                  "Non-produced, non-financial assets, such as patents."])], 18),
            para("With net errors and omissions, the accounts sum to zero.", 18, BLUE, True, True)])]),
        (2.6, [(1, "2  Expenditure-switching", "11.1.3", GREEN, [
            flow(["Imports dearer or limited", "Spending moves to home output"], GREEN, 18, 74),
            bullets(["Tariffs, quotas and export subsidies", "Devaluation or depreciation",
                     "Needs spare capacity and suitable elasticities", "Retaliation is a risk with protection"], GREEN, 18)]),
               (1, "3  Expenditure-reducing", "11.1.3", RED, [
            flow(["Total spending falls", "Spending on imports falls"], RED, 18, 74),
            bullets(["Higher taxes or lower government spending", "Higher interest rates",
                     "May also free output for export", "May raise unemployment and slow growth"], RED, 18)])]),
        (3.2, [(1, "4  Policies and their effect on a current account deficit", "11.1.2", AMBER, [
            table(["Policy", "How it may help", "Possible drawback"], [
                ["Fiscal", "Contraction lowers demand for imports", "Lower output and jobs"],
                ["Monetary", "Higher rates lower spending and attract money inflows",
                 "A stronger currency may offset the gain"],
                ["Supply-side", "Better productivity and quality raise competitiveness", "Slow, and often costly"],
                ["Protectionist", "Restricts imports directly", "Retaliation, higher prices, trade rules"],
                ["Exchange rate", "A fall makes exports cheaper and imports dearer",
                 "Import inflation; time lags (J curve)"]], AMBER, 0.2, 19)])]),
        (1.1, [(1, "5  Judging the choice", "11.1.2", PURPLE, [
            para("Match the policy to the cause: weak competitiveness may need supply-side action, "
                 "excess spending may need demand reduction.", 19, PURPLE, True, True)])]),
    ], ["Say whether each policy switches or reduces spending, then follow the effect on exports and imports.",
        "A surplus can also be a disequilibrium."])


# 11.2
def fixed_rate(p):
    s, d1, d2 = (0.1, 0.8), (0.9, -0.8), (0.66, -0.8)
    p.curve(s, "S", GREEN, 0.08, 0.84)
    p.curve(d1, "D1", BLUE, 0.1, 0.84)
    p.curve(d2, "D2", MUTED, 0.08, 0.7)
    p.guide(0.5, 0.5, "Q1", "Fix")
    p.guide(*p.meet(d2, s), "Q2", "XR2")
    p.arrow((0.3, 0.46), (0.46, 0.57), RED)


def managed(p):
    s, d = (0.1, 0.8), (0.9, -0.8)
    p.curve(s, "S", GREEN, 0.08, 0.84)
    p.curve(d, "D", BLUE, 0.1, 0.84)
    for v, name in ((0.72, "Upper"), (0.28, "Lower")):
        p.seg((0, v), (0.9, v), PURPLE, 3, True)
        p.label(0.45, v + 0.025, name + " limit", PURPLE, 16, "middle")
    p.guide(0.5, 0.5, "Q", "XR")


def j_curve(p):
    def f(u):
        if u <= 0.3:
            return 0.46 - 0.26 * math.sin(u / 0.3 * math.pi / 2)
        return 0.2 + 0.58 * (1 - math.cos((u - 0.3) / 0.6 * math.pi)) / 2
    p.seg((0, 0.46), (0.92, 0.46), MUTED, 2, True)
    p.label(-0.015, 0.44, "0", INK, 17, "end")
    path(p, f, 0.0, 0.9, RED)
    p.label(0.02, 0.52, "devaluation", INK, 16)
    p.label(0.9, 0.82, "surplus", GREEN, 17, "end")
    p.label(0.3, 0.11, "deficit widens first", RED, 16, "middle")


def p112():
    return poster("ae-poster-11-2", "11.2", "Exchange Rates",
                  "Measuring exchange rates, fixed and managed systems, Marshall-Lerner and the J curve, for A4 or A3.", [
        (2.2, [(1, "1  Measuring the rate", "11.2.1", BLUE, [
            columns([("Nominal", BLUE, ["The price of one currency in terms of another."]),
                     ("Real", GREEN, ["Nominal rate × home price level ÷ foreign price level."]),
                     ("Trade-weighted", PURPLE, ["An index against a basket, weighted by trade shares."])], 18),
            para("Weights 60% and 40%; changes +10% and −5%: index moves from 100 to 104.", 18, BLUE, True, True)])]),
        (3.0, [(1.55, "2  Fixed and managed systems", "11.2.2 · 11.2.4", GREEN, [
            graphs(290, [("Fixed: demand falls", "", fixed_rate), ("Managed: within limits", "", managed)], "Q", "XR"),
            para("To hold the fix, the central bank may buy its currency with reserves or raise interest rates.", 17, MUTED, False, True)]),
               (1, "3  Official changes", "11.2.3", AMBER, [
            terms([("Devaluation", "A fixed rate is officially lowered."),
                   ("Revaluation", "A fixed rate is officially raised."),
                   ("Depreciation, appreciation", "Falls and rises caused by market forces."),
                   ("Fixed compared with managed", "Certainty and discipline against more freedom and less need for reserves.")], AMBER, 18)])]),
        (3.0, [(1, "4  Marshall-Lerner condition", "11.2.5", PURPLE, [
            boxed("PEDx + PEDm > 1", PURPLE, 28),
            para("Using absolute values. If met, a fall in the currency is likely to improve the trade balance.", 18),
            para("Example: 0.7 + 0.6 = 1.3, so the balance may improve.", 18, PURPLE, True),
            para("It assumes supply can respond and trade starts roughly in balance.", 17, MUTED)]),
               (1.25, "5  The J curve", "11.2.5", RED, [
            graphs(280, [("Trade balance after devaluation", "", j_curve)], "Time", "£"),
            para("Contracts and habits make demand inelastic at first; it may become more elastic later.", 17, MUTED, False, True)])]),
    ], ["State the system first: it decides whether the rate is changed by markets or by officials.",
        "Apply Marshall-Lerner before claiming a fall in the currency improves the balance."])


# 11.3
def kuznets(p):
    def f(u):
        return 0.12 + 0.68 * (1 - ((u - 0.47) / 0.43) ** 2)
    path(p, f, 0.06, 0.88, PURPLE)
    p.seg((0.47, 0), (0.47, 0.8), MUTED, 1.8, True)
    p.label(0.47, -0.085, "turning point", INK, 16, "middle")


def p113():
    return poster("ae-poster-11-3", "11.3", "Economic Development",
                  "Classifying economies and measuring living standards and development on one sheet, for A4 or A3.", [
        (1.7, [(1, "1  Classifying economies", "11.3.1 · 11.3.2", BLUE, [
            columns([("By development", BLUE, ["Developed, developing and emerging economies, judged on many features."]),
                     ("By income", GREEN, ["Low, middle and high income, based on national income per head."])], 18)])]),
        (2.9, [(1, "2  Monetary indicators", "11.3.3", GREEN, [
            terms([("Real GDP per head", "Output per person, adjusted for inflation."),
                   ("GNI per head", "GDP plus net income from abroad."),
                   ("NNI per head", "GNI minus capital consumption."),
                   ("Purchasing power parity", "Converts incomes so a unit buys a similar basket in each country.")], GREEN, 18)]),
               (1, "3  Problems of comparison", "11.3.3", RED, [
            bullets(["Market exchange rates may mislead", "Informal and subsistence output is missed",
                     "Averages hide the distribution of income", "Data quality and methods differ",
                     "Hours worked, needs and the environment are ignored"], RED, 18)])]),
        (2.4, [(1, "4  Non-monetary and composite indicators", "11.3.3", PURPLE, [
            para("Non-monetary: life expectancy, infant mortality, literacy, schooling, doctors and access to clean water.", 18),
            table(["Measure", "What it includes"], [
                ["HDI", "Life expectancy; mean and expected years of schooling; GNI per head (PPP)"],
                ["MPI", "Deprivations in health, education and living standards"],
                ["MEW", "Output adjusted for leisure and unpaid work, minus costs such as pollution"]], PURPLE, 0.14, 18)])]),
        (2.8, [(1.15, "5  The Kuznets curve", "11.3.3", AMBER, [
            graphs(270, [("Inequality may rise, then fall", "", kuznets)], "Income per head", "Gap"),
            para("A hypothesis: evidence is mixed and policy matters.", 17, MUTED, False, True)]),
               (1, "6  Making comparisons", "11.3.4", BLUE, [
            terms([("Over time", "Use real, per head figures; allow for new and better products."),
                   ("Between countries", "Use PPP, and more than one indicator."),
                   ("Judgement", "Faster growth need not mean better living standards for most people.")], BLUE, 18)])]),
    ], ["Use at least two indicators and say what each one misses.",
        "Keep growth (more output) separate from development (wider wellbeing)."])


# 11.4
def lorenz(p):
    def f(u):
        return 0.88 * (u / 0.88) ** 2.4
    curve = [(0.88 * i / 40, f(0.88 * i / 40)) for i in range(41)]
    p.area(curve, AMBER)
    p.area(curve + [(0.88, 0), (0, 0)], BLUE)
    p.seg((0, 0), (0.88, 0.88), INK, 3)
    path(p, f, 0.0, 0.88, RED)
    p.label(0.52, 0.57, "line of equality", INK, 16, "end")
    p.label(0.72, 0.45, "Lorenz curve", RED, 16)
    p.label(0.47, 0.31, "A", INK, 22)
    p.label(0.68, 0.13, "B", INK, 22)


def optimum(p):
    def f(u):
        return 0.78 - 2.4 * (u - 0.48) ** 2
    path(p, f, 0.06, 0.88, GREEN)
    p.guide(0.48, 0.78, "Optimum", "")


def p114():
    return poster("ae-poster-11-4", "11.4", "Characteristics of Development",
                  "Population, income distribution and economic structure at different levels of development, for A4 or A3.", [
        (3.1, [(1.1, "1  Population measures", "11.4.1", BLUE, [
            terms([("Birth rate", "Live births per 1 000 people a year."),
                   ("Death rate", "Deaths per 1 000 people a year."),
                   ("Infant mortality", "Deaths under age one per 1 000 live births."),
                   ("Net migration", "Immigrants minus emigrants."),
                   ("Causes of change", "Income, healthcare, education, contraception, culture and policy.")], BLUE, 17)]),
               (1, "2  Optimum population", "11.4.1", GREEN, [
            graphs(280, [("Highest output per head", "", optimum)], "Population", "Y"),
            para("It may rise as capital and technology improve.", 17, MUTED, False, True)])]),
        (3.3, [(1.15, "3  Lorenz curve", "11.4.2", RED, [
            graphs(330, [("Share of income by share of people", "", lorenz)], "% of people", "% Y")]),
               (1, "4  Gini coefficient", "11.4.2", AMBER, [
            boxed("Gini = A ÷ (A + B)", AMBER, 26),
            para("0 means complete equality; 1 means complete inequality.", 18),
            para("Example: A = 0.2 and B = 0.3 gives 0.4.", 18, AMBER, True),
            para("Further from the line of equality means more unequal. Two curves with different shapes may share one Gini value.", 17, MUTED)])]),
        (2.6, [(1, "5  Economic structure and other features", "11.4.1 · 11.4.3", PURPLE, [
            table(["Feature", "Lower income, often", "Higher income, often"], [
                ["Employment", "Large primary sector", "Mainly tertiary"],
                ["Exports", "Primary products, some low cost manufactures", "Manufactures and services"],
                ["Population", "Higher birth rate, young structure", "Lower birth rate, ageing"],
                ["Urbanisation", "Lower but rising quickly", "High and more stable"]], PURPLE, 0.22, 18),
            para("Countries at a similar income level may differ widely.", 18, PURPLE, True, True)])]),
    ], ["Describe a pattern, then explain why it may matter for development.",
        "Urbanisation may bring jobs and services, but also congestion and pressure on housing."])


# 11.5
def p115():
    return poster("ae-poster-11-5", "11.5", "Relationships Between Countries",
                  "Aid, trade, multinationals, foreign direct investment, debt, the IMF and the World Bank, for A4 or A3.", [
        (2.7, [(1, "1  Forms of aid", "11.5.1", BLUE, [
            terms([("Bilateral / multilateral", "From one government / through international bodies."),
                   ("Tied", "Must be spent on the donor's goods or projects."),
                   ("Grants / loans", "Not repaid / repaid, perhaps on easy terms."),
                   ("Humanitarian", "Emergency relief.")], BLUE, 18)]),
               (1, "2  Reasons and effects of aid", "11.5.1", GREEN, [
            terms([("Reasons", "Humanitarian concern, political ties, trade and security."),
                   ("May help", "Fills savings and foreign exchange gaps; funds health, schools and infrastructure."),
                   ("May not", "Dependency, corruption, poor targeting, debt from loans.")], GREEN, 18)])]),
        (2.9, [(1, "3  Trade, MNCs and FDI", "11.5.2 to 11.5.4", PURPLE, [
            para("MNC: a firm operating in more than one country. FDI: investment giving a lasting interest in an enterprise abroad.", 18),
            columns([("Possible benefits", GREEN, ["Jobs, capital, technology and skills; tax revenue; export earnings."]),
                     ("Possible costs", RED, ["Profits sent abroad, low wages, harm to local firms or the environment, political influence."]),
                     ("Trade links", BLUE, ["Access to markets may raise growth, but reliance on primary exports may be risky."])], 18)])]),
        (2.1, [(1, "4  External debt", "11.5.5", RED, [
            flow(["Borrowing or weak export earnings", "Rising debt service",
                  "Less spent on development", "Risk of default"], RED, 17, 76),
            para("Higher interest rates or a weaker currency may add to the burden. Responses: rescheduling, relief and export growth.", 18, RED, True, True)])]),
        (2.0, [(1, "5  IMF and World Bank", "11.5.6 · 11.5.7", AMBER, [
            columns([("International Monetary Fund", AMBER, ["Supports monetary stability, monitors economies and lends to countries "
                                                            "with balance of payments difficulties, often with conditions."]),
                     ("World Bank", BLUE, ["Provides longer term finance, grants and advice for development projects "
                                           "and poverty reduction."])], 18)])]),
    ], ["Effects depend on how aid, loans and investment are used and governed.",
        "Weigh short term gains against long term dependence."])


# 11.6
def creation(p):
    d, s = (0.9, -0.8), (0.1, 0.9)
    high, low = 0.46, 0.3
    qs1, qs2 = (high - s[0]) / s[1], (low - s[0]) / s[1]
    qd1, qd2 = (d[0] - high) / -d[1], (d[0] - low) / -d[1]
    p.area([(qs2, low), (qs1, high), (qs1, low)], GREEN)
    p.area([(qd1, low), (qd1, high), (qd2, low)], GREEN)
    p.curve(d, "D", BLUE, 0.08, 0.88)
    p.curve(s, "S", INK, 0.06, 0.78)
    for v, name, colour in ((high, "P1", RED), (low, "P2", GREEN)):
        p.seg((0, v), (0.9, v), colour, 3)
        p.label(-0.015, v - 0.02, name, colour, 17, "end")
    for u, v, name in ((qs2, low, "Q1"), (qs1, high, "Q2"), (qd1, high, "Q3"), (qd2, low, "Q4")):
        p.seg((u, 0), (u, v), MUTED, 1.5, True)
        p.label(u, -0.085, name, INK, 16, "middle")


def p116():
    return poster("ae-poster-11-6", "11.6", "Globalisation and Integration",
                  "Globalisation, forms of economic integration, and trade creation and diversion, for A4 or A3.", [
        (2.7, [(1, "1  Meaning and causes", "11.6.1", BLUE, [
            para("Growing integration of the world's economies through trade, investment, technology and movement of people.", 18, BLUE, True),
            bullets(["Cheaper transport and communication", "Trade and capital flow liberalisation",
                     "Spread of multinational companies", "Trade agreements and institutions"], BLUE, 18)]),
               (1, "2  Consequences", "11.6.1", PURPLE, [
            terms([("Consumers", "Lower prices and wider choice."),
                   ("Workers", "New jobs for some; losses in industries facing competition."),
                   ("Firms and governments", "Bigger markets, but less independence and greater exposure to shocks."),
                   ("Environment", "Faster resource use, though cleaner technology may spread.")], PURPLE, 17)])]),
        (2.1, [(1, "3  Levels of integration", "11.6.2", GREEN, [
            table(["Form", "Free trade inside", "Common external tariff", "Shared currency"], [
                ["Free trade area", "Yes", "No", "No"], ["Customs union", "Yes", "Yes", "No"],
                ["Monetary union", "Not required by definition", "Not required by definition", "Yes"],
                ["Full economic union", "Yes", "Yes", "Usually"]], GREEN, 0.25, 18),
            para("A full economic union also has a single market and common or coordinated policies.", 17, GREEN, True, True)])]),
        (3.0, [(1, "4  Trade creation", "11.6.3", AMBER, [
            graphs(280, [("Tariff removed on a partner", "", creation)]),
            para("Imports rise from Q2Q3 to Q1Q4. Shaded areas: welfare gains.", 17, MUTED, False, True)]),
               (1, "5  Creation or diversion?", "11.6.3", RED, [
            para("A joins a customs union with B. The 50% import tariff then applies only to C.", 17),
            table(["Unit cost", "Good 1", "Good 2"], [["A (home)", "£20", "£20"], ["B (partner)", "£14", "£13"],
                  ["C (outsider)", "£16", "£10"], ["Buys before", "A, £20", "C, £15"], ["Buys after", "B, £14", "B, £13"]], RED, 0.34, 17),
            para("Good 1: creation (A to cheaper B). Good 2: diversion (C, cost £10, to B, cost £13).", 17, RED, True)])]),
    ], ["A union may bring both creation and diversion: judge which is likely to be larger.",
        "Consider dynamic effects too: competition, economies of scale and investment."])


ALL = {"11.1": p111, "11.2": p112, "11.3": p113, "11.4": p114, "11.5": p115, "11.6": p116}

if __name__ == "__main__":
    problems = []
    for num in sys.argv[1:] or ALL:
        problems += ALL[num]()
        print(num, "done")
    sys.exit("\n".join(problems) if problems else None)
