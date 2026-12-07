"""A Level Economics unit 6 classroom posters. Run: python3 tools/posters/unit_6.py [6.2 ...]
Writes artifacts_src/ae-poster-6-n/ and local PDF/PNG copies in Media/Posters/."""
import sys

from diagrams import graphs
from poster_grid import *
from unit_4 import AD_HIGH, AD_LOW, AS_LEFT, AS_RIGHT, adas

D, S = (0.88, -0.8), (0.1, 0.8)


def trading(p):
    p.seg((0, 0.45), (0.62, 0), BLUE)
    p.seg((0, 0.85), (0.62, 0), GREEN)
    p.label(0.08, 0.24, "PPC", BLUE)
    p.label(0.14, 0.72, "trading possibility curve", GREEN, 18)
    p.label(0.62, -0.09, "specialise here", INK, 16, "middle")


def p61():
    return poster("ae-poster-6-1", "6.1", "The Reasons for International Trade",
                  "Absolute and comparative advantage and the terms of trade on one sheet, for A4 or A3.", [
        (3.1, [(1.35, "1  Who should make what?", "6.1.1", BLUE, [
            table(["Output per worker", "Wheat", "Cloth", "1 cloth ="], [
                ["Country A", "20", "10", "2 wheat"], ["Country B", "6", "6", "1 wheat"]], BLUE, 0.34, 19),
            terms([("Absolute advantage", "Producing more with the same resources: A, in both goods."),
                   ("Comparative advantage", "Producing at a lower opportunity cost: B in cloth, A in wheat.")], BLUE, 19)]),
               (1, "2  Gains from trade", "6.1.2", GREEN, [
            graphs(300, [("Country B", "", trading)], "Cloth", "Wheat"),
            para("Both may gain if 1 cloth trades for between 1 and 2 wheat.", 18, INK, True, True)])]),
        (2.9, [(1, "3  Benefits of free trade", "6.1.2", PURPLE, [
            bullets(["More world output from specialisation", "Lower prices and wider choice", "More competition", "Economies of scale from larger markets"], PURPLE, 20)]),
               (1, "4  Limits of the theory", "6.1.4", RED, [
            bullets(["Assumes no transport costs or trade barriers", "Assumes resources move easily between uses", "Assumes constant opportunity costs",
                     "Specialising may bring risk and dependence"], RED, 20)])]),
        (2.8, [(1, "5  Terms of trade", "6.1.3", AMBER, [
            boxed("Index of export prices ÷ index of import prices × 100", AMBER, 22),
            columns([("Measure", AMBER, ["Export index 110, import index 100: terms of trade 110, an improvement from 100."]),
                     ("Causes of change", BLUE, ["Demand and supply of exports and imports, relative inflation and the exchange rate."]),
                     ("Impact", PURPLE, ["Each export buys more imports, but export sales may fall. It depends on elasticities."])], 18)])]),
    ], ["Compare opportunity costs, not just output.",
        "An \"improvement\" in the terms of trade is not always good for the economy."])


def tariff(p):
    demand, supply, world, taxed = (0.9, -0.8), (0.05, 0.8), 0.25, 0.4
    q1, q4 = (world - 0.05) / 0.8, (0.9 - world) / 0.8
    q2, q3 = (taxed - 0.05) / 0.8, (0.9 - taxed) / 0.8
    p.area([(q2, world), (q3, world), (q3, taxed), (q2, taxed)], BLUE)
    p.area([(q1, world), (q2, world), (q2, taxed)], RED)
    p.area([(q3, world), (q4, world), (q3, taxed)], RED)
    p.curve(demand, "D", INK)
    p.curve(supply, "S domestic", GREEN, 0.04, 0.78)
    for price, name in ((world, "Pw"), (taxed, "Pw+t")):
        p.seg((0, price), (0.9, price), PURPLE, 3)
        p.label(0.92, price - 0.02, name, PURPLE, 18)
    for u, price, name in ((q1, world, "Q1"), (q2, taxed, "Q2"), (q3, taxed, "Q3"), (q4, world, "Q4")):
        p.seg((u, 0), (u, price), MUTED, 1.8, True)
        p.label(u, -0.075, name, INK, 17, "middle")


def p62():
    return poster("ae-poster-6-2", "6.2", "Protectionism",
                  "Trade barriers and the case for and against them, on one sheet, for A4 or A3.", [
        (3.5, [(1.5, "1  The effect of a tariff", "6.2.1 · 6.2.2", BLUE, [
            graphs(390, [("Price rises from Pw to Pw+t", "", tariff)])]),
               (1, "2  Reading the diagram", "6.2.2", PURPLE, [
            terms([("Imports", "Fall from Q1–Q4 to Q2–Q3."),
                   ("Domestic output", "Rises from Q1 to Q2."),
                   ("Consumption", "Falls from Q4 to Q3."),
                   ("Government revenue", "The blue rectangle."),
                   ("Welfare loss", "The two red triangles.")], PURPLE, 19)])]),
        (2.5, [(1, "3  Other tools", "6.2.2", AMBER, [
            table(["Tool", "What it does", "Likely impact"], [
                ["Import quota", "Limits the quantity imported", "Higher price; gain may go to importers or foreign firms"],
                ["Export subsidy", "Pays domestic firms to sell abroad", "More exports; cost to taxpayers"],
                ["Embargo", "Bans a good or a country", "No legal trade; less choice"],
                ["Red tape", "Heavy paperwork and rules", "Raises importers' costs"]], AMBER, 0.2, 18)])]),
        (2.8, [(1, "4  Arguments for", "6.2.3", GREEN, [
            bullets(["Infant industries need time to grow", "Slow the decline of old industries", "Counter dumping", "Protect jobs and strategic goods", "Raise revenue"], GREEN, 20)]),
               (1, "5  Arguments against", "6.2.3", RED, [
            bullets(["Higher prices and less choice", "Firms may stay inefficient", "Other countries may retaliate", "Specialisation gains are lost", "Protection can be hard to remove"], RED, 20)])]),
    ], ["Label the world price, the tariff and all four quantities.",
        "Judge by the industry, how long protection lasts and how others respond."])


def p63():
    return poster("ae-poster-6-3", "6.3", "Current Account of the Balance of Payments",
                  "The four parts, how to calculate them and why imbalances matter, for A4 or A3.", [
        (2.8, [(1, "1  Four parts", "6.3.1", BLUE, [
            table(["Part", "What it records", "Example of money coming in (credit)"], [
                ["Trade in goods", "Physical products", "Selling cars abroad"],
                ["Trade in services", "Non-physical products", "Spending by foreign tourists"],
                ["Primary income", "Earnings from work and investment", "Interest and dividends from abroad"],
                ["Secondary income", "Transfers with nothing in return", "Money sent home by workers abroad"]], BLUE, 0.22, 19)])]),
        (3, [(1.15, "2  Worked calculation", "6.3.2", GREEN, [
            table(["$bn", "In", "Out", "Balance"], [
                ["Goods", "300", "380", "−80"], ["Services", "150", "100", "+50"], ["Goods and services", "", "", "−30"],
                ["Primary income", "40", "30", "+10"], ["Secondary income", "10", "25", "−15"], ["Current account", "", "", "−35"]], GREEN, 0.4, 18)]),
             (1, "3  Deficit and surplus", "6.3.1", PURPLE, [
            terms([("Deficit", "Money flowing out exceeds money flowing in."),
                   ("Surplus", "Money flowing in exceeds money flowing out."),
                   ("Balance of trade", "Goods only, unless services are stated too.")], PURPLE, 20),
            para("Here there is a current account deficit of $35bn.", 20, INK, True)])]),
        (3.2, [(1, "4  Causes of a deficit", "6.3.3", AMBER, [
            bullets(["Fast growth of incomes raises imports", "Inflation higher than in trading partners", "Low productivity or poor quality",
                     "A high exchange rate", "Weak incomes abroad", "A surplus may come from the opposite"], AMBER, 20)]),
               (1, "5  Possible consequences", "6.3.4", RED, [
            terms([("Domestic", "Lower AD, output and jobs; consumers may enjoy more goods for now."),
                   ("External", "Downward pressure on the currency; borrowing or asset sales to pay for it."),
                   ("It depends on", "Size, duration, cause and how it is financed.")], RED, 20)])]),
    ], ["Watch the signs and give units.",
        "A deficit is not automatically a problem: importing capital goods may support future exports."])


def forex(shift):
    """Currency market. shift: 'demand' for an appreciation, 'supply' for a depreciation."""
    def fn(p):
        if shift == "demand":
            d0, d1, s0, s1 = (0.74, -0.8), (1.0, -0.8), S, S
        else:
            d0, d1, s0, s1 = D, D, (0.26, 0.8), (-0.06, 0.8)
        p.curve(d0, "D1" if d0 != d1 else "D", BLUE, 0.08, 0.84)
        p.curve(s0, "S1" if s0 != s1 else "S", GREEN, 0.08, 0.84)
        if d0 != d1:
            p.curve(d1, "D2", RED, 0.08, 0.84)
        if s0 != s1:
            p.curve(s1, "S2", RED, 0.08, 0.84)
        p.guide(*p.meet(d0, s0), "Q1", "e1")
        p.guide(*p.meet(d1, s1), "Q2", "e2")
    return fn


def p64():
    return poster("ae-poster-6-4", "6.4", "Exchange Rates",
                  "Floating exchange rates and their effects on one sheet, for A4 or A3.", [
        (3.2, [(1.8, "1  A floating rate for the pound", "6.4.1 to 6.4.3", BLUE, [
            graphs(325, [("Appreciation", "demand for pounds rises", forex("demand")),
                         ("Depreciation", "supply of pounds rises", forex("supply"))], "Q£", "$/£"),
            para("A floating rate is set by demand for and supply of the currency.", 18, MUTED, False, True)]),
               (1, "2  Causes of change", "6.4.4", PURPLE, [
            bullets(["Demand for exports and imports", "Relative interest rates", "Investment flows into and out of the country",
                     "Relative inflation", "Speculation"], PURPLE, 19),
            para("Exchange rate: the price of one currency in terms of another.", 18, INK, True)])]),
        (2.4, [(1, "3  Effect on prices", "6.4.3", AMBER, [
            table(["A £100 export", "Rate", "Price abroad", "A $60 import costs"], [
                ["Before", "£1 = $1.50", "$150", "£40"], ["After depreciation", "£1 = $1.20", "$120", "£50"]], AMBER, 0.28, 20),
            para("A depreciation makes exports cheaper abroad and imports dearer at home.", 20, INK, True, True)])]),
        (3.3, [(1.6, "4  Depreciation and AD/AS", "6.4.5", GREEN, [
            graphs(325, [("AD may rise", "net exports increase", adas((AD_LOW, AD_HIGH))),
                         ("SRAS may fall", "imported costs rise", adas(sras=(AS_RIGHT, AS_LEFT)))], "Y", "PL")]),
               (1, "5  The outcome", "6.4.5", RED, [
            terms([("Output and jobs", "Likely to rise if net exports respond."),
                   ("Price level", "Likely to rise, from demand and from costs."),
                   ("Appreciation", "The likely effects are reversed."),
                   ("It depends on", "Elasticities, spare capacity and reliance on imports.")], RED, 18)])]),
    ], ["Label the axes with the currency being traded and its price in another currency.",
        "Appreciation and depreciation refer to floating rates."])


def p65():
    return poster("ae-poster-6-5", "6.5", "Correcting Current Account Imbalances",
                  "The policies that may reduce a current account deficit, on one sheet, for A4 or A3.", [
        (1.7, [(1, "1  The objective", "6.5.1", BLUE, [
            para("Stability of the current account: avoiding large or lasting deficits or surpluses.", 22, INK, True, True),
            para("A large deficit may need borrowing; a large surplus may mean lower living standards now or friction with partners.", 20, MUTED, False, True)])]),
        (3.6, [(1, "2  Four policies to cut a deficit", "6.5.2", GREEN, [
            table(["Policy", "How it may work", "Possible side effects"], [
                ["Fiscal", "Higher taxes or less government spending lower incomes and so imports", "Slower growth and more unemployment"],
                ["Monetary", "Higher interest rates reduce spending on imports", "May raise the exchange rate, hurting exports; less investment"],
                ["Supply-side", "Higher productivity and quality improve competitiveness", "Costly and slow; results uncertain"],
                ["Protectionist", "Tariffs and quotas reduce imports directly", "Higher prices and possible retaliation"]], GREEN, 0.17, 20)])]),
        (3.7, [(1.3, "3  Reducing spending", "6.5.2", PURPLE, [
            graphs(300, [("Contractionary policy", "less income, fewer imports; output may fall", adas((AD_HIGH, AD_LOW)))], "Real output", "PL")]),
               (1, "4  Choosing", "6.5.2", RED, [
            terms([("Cause", "Too much spending or weak competitiveness?"),
                   ("Time", "Demand policies act sooner than supply-side."),
                   ("Elasticities", "How strongly do imports and exports respond?"),
                   ("Other objectives", "Weigh the effects on growth, jobs and prices."),
                   ("A surplus", "The opposite measures could be used.")], RED, 19)])]),
    ], ["Say which imbalance you are correcting before choosing a policy.",
        "Finish with a judgement about which policy is likely to suit this country."])


ALL = {"6.1": p61, "6.2": p62, "6.3": p63, "6.4": p64, "6.5": p65}

if __name__ == "__main__":
    problems = []
    for num in sys.argv[1:] or ALL:
        problems += ALL[num]()
        print(num, "done")
    sys.exit("\n".join(problems) if problems else None)
