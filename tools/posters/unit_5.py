"""A Level Economics unit 5 classroom posters. Run: python3 tools/posters/unit_5.py [5.2 ...]
Writes artifacts_src/ae-poster-5-n/ and local PDF/PNG copies in Media/Posters/."""
import sys

from diagrams import graphs
from poster_grid import *
from unit_4 import AD_HIGH, AD_LOW, adas, lras_vertical

UP, DOWN = adas((AD_LOW, AD_HIGH)), adas((AD_HIGH, AD_LOW))


def policy_pair(height, up, down, xl="Real output"):
    return graphs(height, [(up, "AD right: output up, price level up", UP),
                           (down, "AD left: output down, price level down", DOWN)], xl, "PL")


def p51():
    return poster("ae-poster-5-1", "5.1", "Macroeconomic Policy Objectives",
                  "The three objectives and the policies used to meet them, on one sheet, for A4 or A3.", [
        (2.9, [(1, "1  Three objectives", "5.1.1", BLUE, [
            columns([("Price stability", BLUE, ["A low and steady rate of inflation.", "Measured by the change in a price index such as the CPI.", "Helps firms and households to plan."]),
                     ("Low unemployment", GREEN, ["As few as possible of the labour force without work.", "Measured by the claimant count or a labour force survey.", "Raises output and incomes."]),
                     ("Economic growth", PURPLE, ["A sustained rise in real output.", "Measured by the percentage change in real GDP.", "Can raise living standards."])], 21)])]),
        (2.7, [(1, "2  Three types of policy", "5.1.1", AMBER, [
            table(["Policy", "Main tools", "Main route"], [
                ["Fiscal", "Taxation and government spending", "Mostly aggregate demand"],
                ["Monetary", "Interest rates, money supply, credit rules", "Mostly aggregate demand"],
                ["Supply-side", "Training, infrastructure, support for technology", "Mostly long run aggregate supply"]], AMBER, 0.2, 20),
            para("Policy conflicts and trade-offs are not needed until A Level.", 19, MUTED, False, True)])]),
        (3.4, [(1.6, "3  Changing aggregate demand", "Link to 4.3", GREEN, [
            policy_pair(345, "Expansionary", "Contractionary", "Y")]),
               (1, "4  Raising capacity", "Link to 5.4", PURPLE, [
            graphs(345, [("Supply-side", "LRAS right", lras_vertical)], "Y", "PL")])]),
    ], ["Name the objective, choose a policy, then trace the chain to output, prices and jobs.",
        "Use an AD/AS diagram and refer to it in your writing."])


def p52():
    return poster("ae-poster-5-2", "5.2", "Fiscal Policy",
                  "The budget, taxation, spending and fiscal policy on one sheet, for A4 or A3.", [
        (2.5, [(1, "1  The government budget", "5.2.1 to 5.2.3", BLUE, [
            para("A plan of government revenue and spending.", 19),
            terms([("Deficit", "Spending is greater than revenue."),
                   ("Surplus", "Revenue is greater than spending."),
                   ("National debt", "The total of past borrowing still owed. Interest has an opportunity cost.")], BLUE, 18)]),
               (1.2, "2  Government spending", "5.2.5", PURPLE, [
            table(["Type", "Meaning", "Example"], [
                ["Capital", "Investment in long lasting assets", "Building a hospital"],
                ["Current", "Day to day spending", "Nurses' pay"]], PURPLE, 0.24, 18),
            para("Reasons: provide public and merit goods, support incomes, invest and manage the economy.", 19)])]),
        (3, [(1.25, "3  Types of tax", "5.2.4", RED, [
            table(["Type", "Meaning"], [
                ["Direct", "On income or wealth, e.g. income tax"],
                ["Indirect", "On spending, e.g. sales tax"],
                ["Progressive", "Takes a rising share of income as income rises"],
                ["Proportional", "Takes the same share at all incomes"],
                ["Regressive", "Takes a falling share as income rises"]], RED, 0.32, 18),
            para("Why tax? Revenue, redistribution, changing behaviour.", 18, INK, True)]),
             (1, "4  Tax rates", "5.2.4", AMBER, [
            boxed("Average rate = tax ÷ income", AMBER, 20),
            boxed("Marginal rate = change in tax ÷ change in income", AMBER, 20),
            para("Income $20 000, tax $2000: average 10%.", 18),
            para("Income rises to $30 000, tax to $4000: marginal 20%, average 13.3%.", 18),
            para("Here the tax is progressive.", 18, AMBER, True)])]),
        (3.4, [(1, "5  AD/AS analysis", "5.2.6 · 5.2.7", GREEN, [
            policy_pair(310, "Expansionary: spend more, tax less", "Contractionary: spend less, tax more"),
            para("Evaluate: spare capacity, time lags, confidence, size of debt and possible crowding out.", 18, INK, True, True)])]),
    ], ["Say which tax or spending changes, which part of AD moves, then the effects.",
        "The budget deficit is a flow in one period; the national debt is a stock."])


def p53():
    return poster("ae-poster-5-3", "5.3", "Monetary Policy",
                  "Interest rates, money supply and credit on one sheet, for A4 or A3.", [
        (2.7, [(1, "1  Meaning and tools", "5.3.1 · 5.3.2", BLUE, [
            para("Changes to interest rates, the money supply or credit rules to influence the economy.", 21, INK, True, True),
            columns([("Interest rates", BLUE, ["The cost of borrowing and the reward for saving."]),
                     ("Money supply", PURPLE, ["More or less money available to lend and spend."]),
                     ("Credit regulations", AMBER, ["Rules on who may borrow, how much and on what terms."])], 20)])]),
        (3.1, [(1, "2  How a lower interest rate may work", "5.3.4", GREEN, [
            flow(["Interest rate falls", "Borrowing cheaper, saving less rewarding", "Consumption and investment rise", "AD rises"], GREEN, 20, 100),
            flow(["Interest rate falls", "Money may flow abroad", "Currency may depreciate", "Net exports may rise"], BLUE, 20, 90),
            para("A higher rate is likely to work in the opposite direction.", 20, MUTED, False, True)])]),
        (3.3, [(1.9, "3  AD/AS analysis", "5.3.3 · 5.3.4", PURPLE, [
            policy_pair(345, "Expansionary", "Contractionary", "Y")]),
               (1, "4  It depends on", "Evaluate", RED, [
            bullets(["Time lags", "Confidence of households and firms", "Whether banks pass the change on", "How low rates already are",
                     "Spare capacity", "How much is saved or borrowed"], RED, 19)])]),
    ], ["Build the chain one link at a time: tool, spending, AD, then output, prices and jobs.",
        "Lower rates do not guarantee more borrowing."])


def p54():
    return poster("ae-poster-5-4", "5.4", "Supply-side Policy",
                  "Raising productive capacity, on one sheet, for A4 or A3.", [
        (2.3, [(1, "1  Meaning and objectives", "5.4.1 · 5.4.2", BLUE, [
            boxed("Measures intended to shift long run aggregate supply to the right", BLUE, 24),
            columns([("Raise productivity", BLUE, ["More output from each worker or machine."]),
                     ("Raise capacity", GREEN, ["A higher level of output the economy can sustain."])], 21)])]),
        (3.2, [(1, "2  Tools and how they may work", "5.4.3", GREEN, [
            table(["Tool", "How it may raise supply", "Possible limit"], [
                ["Education and training", "Better skills raise output per worker", "Takes years; skills may not match jobs"],
                ["Infrastructure", "Better transport, power and internet lower costs", "Very costly and slow to build"],
                ["Support for technology", "Research and new methods raise productivity", "Results are uncertain"]], GREEN, 0.24, 20),
            para("The syllabus gives these as examples; other measures may also count.", 19, MUTED, False, True)])]),
        (3.5, [(1.6, "3  AD/AS analysis", "5.4.4", PURPLE, [
            graphs(350, [("LRAS shifts right", "output and jobs may rise, price level may fall", lras_vertical)], "Real output", "PL"),
            para("Spending on these measures may also raise AD in the short run.", 18, MUTED, False, True)]),
               (1, "4  It depends on", "Evaluate", RED, [
            terms([("Cost", "Public spending has an opportunity cost."),
                   ("Time", "Benefits may take many years."),
                   ("Demand", "Extra capacity is of little use if AD stays weak."),
                   ("Response", "Workers and firms may not react as hoped.")], RED, 19)])]),
    ], ["Show LRAS shifting, not just AD.",
        "Judge short run and long run effects separately."])


ALL = {"5.1": p51, "5.2": p52, "5.3": p53, "5.4": p54}

if __name__ == "__main__":
    problems = []
    for num in sys.argv[1:] or ALL:
        problems += ALL[num]()
        print(num, "done")
    sys.exit("\n".join(problems) if problems else None)
