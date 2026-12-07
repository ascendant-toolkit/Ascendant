"""A Level Economics Unit 8 posters (8.3 is two posters). Run: python3 tools/posters/unit_8.py [8.3b ...]
Writes artifacts_src/ae-poster-8-n/ and local PDF/PNG copies in Media/Posters/."""
import sys

from curves import dot, end_label, path
from diagrams import graphs
from poster_grid import *


# 8.1
def tax(p):
    d, mpc, msc = (0.9, -0.8), (0.1, 0.6), (0.3, 0.6)
    q1, qs = p.meet(d, mpc), p.meet(d, msc)
    p.area([qs, (q1[0], msc[0] + msc[1] * q1[0]), q1], RED)
    p.curve(d, "D", BLUE, 0.08, 0.86)
    p.curve(mpc, "MPC", GREEN, 0.08, 0.82)
    p.curve(msc, "MPC+tax", RED, 0.08, 0.74)
    p.guide(*q1, "Q1", "P1")
    p.guide(*qs, "Q*", "P2")


def subsidy(p):
    mpb, msb, s, sub = (0.75, -0.7), (0.95, -0.7), (0.2, 0.6), (0.0, 0.6)
    q1, qs = p.meet(mpb, s), p.meet(mpb, sub)
    p.curve(mpb, "MPB", BLUE, 0.08, 0.84)
    p.curve(msb, "MSB", PURPLE, 0.1, 0.84, True)
    p.curve(s, "S", GREEN, 0.08, 0.84)
    p.curve(sub, "S+sub", RED, 0.12, 0.84)
    p.guide(*q1, "Q1", "P1")
    p.guide(*qs, "Q*", "P2")


def quota(p):
    d, s = (0.9, -0.8), (0.1, 0.8)
    e = p.meet(d, s)
    p.curve(d, "D", BLUE, 0.08, 0.86)
    p.curve(s, "S", GREEN, 0.08, 0.86)
    p.seg((0.3, 0), (0.3, 0.9), RED, 4)
    p.label(0.32, 0.88, "Quota", RED, 17)
    p.guide(*e, "Qe", "Pe")
    p.guide(0.3, d[0] + d[1] * 0.3, "Qq", "Pq")


def permits(p):
    d = (0.9, -0.8)
    p.curve(d, "D", BLUE, 0.08, 0.9)
    for u, name, price, colour in ((0.65, "S1", "P1", MUTED), (0.4, "S2", "P2", RED)):
        p.seg((u, 0), (u, 0.88), colour, 4)
        p.label(u, 0.91, name, colour, 18, "middle")
        p.guide(u, d[0] + d[1] * u, "", price)
    p.arrow((0.63, 0.75), (0.42, 0.75), RED)


def p81():
    return poster("ae-poster-8-1", "8.1", "Correcting Market Failure",
                  "Taxes, subsidies, controls, permits, ownership, nudges and government failure on one sheet, for A4 or A3.", [
        (3.1, [(1, "1  Indirect tax", "8.1.1", RED, [
            graphs(300, [("External cost of production", "", tax)]),
            para("A tax equal to the external cost may move output to Q*. Specific: fixed sum per unit. Ad valorem: a percentage.",
                 17, MUTED, False, True)]),
               (1, "2  Subsidy", "8.1.1", GREEN, [
            graphs(300, [("External benefit of consumption", "", subsidy)]),
            para("A subsidy may raise consumption to Q*. It has an opportunity cost for the government.", 17, MUTED, False, True)])]),
        (2.85, [(1, "3  Quotas and permits", "8.1.1", BLUE, [
            graphs(270, [("Production quota", "", quota), ("Fewer permits", "", permits)]),
            para("Tradable permits cap pollution; firms that cut it cheaply can sell spare permits.", 17, MUTED, False, True)]),
               (0.8, "4  Information, nudges", "8.1.1", PURPLE, [
            terms([("Provision of information", "Labels and campaigns to improve choices."),
                   ("Nudge", "Changes how choices are presented without banning any, e.g. opt-out pensions."),
                   ("Possible strength", "Cheap, and keeps freedom of choice."),
                   ("Possible limit", "People may ignore information, and effects may be small or fade.")], PURPLE, 18)])]),
        (2.5, [(1, "5  Other measures", "8.1.1", AMBER, [
            table(["Measure", "May help by", "Possible limit"], [
                ["Maximum / minimum price", "Making goods affordable or less cheap", "Shortage or surplus"],
                ["Prohibition, licence", "Banning or restricting an activity", "Illegal markets; enforcement"],
                ["Regulation / deregulation", "Setting standards / freeing competition", "Cost; weaker protection"],
                ["Direct provision", "Supplying public and merit goods", "Opportunity cost"],
                ["Property rights", "Letting owners charge for damage", "Hard to assign and enforce"],
                ["Nationalisation / privatisation", "Public control / profit incentive", "Inefficiency / market power"]],
                AMBER, 0.28, 16)])]),
        (1.35, [(1, "6  Government failure", "8.1.2", RED, [
            flow(["Intervention to correct failure", "Poor information, incentives or political aims",
                  "Unintended effects", "Worse allocation and welfare loss"], RED, 17, 68),
            para("Intervention leads to a net welfare loss: wasted resources, high administration costs or new distortions.",
                 17, INK, True, True)])]),
    ], ["Say which failure the policy targets, show it on a diagram, then judge how well it may work.",
        "Consider elasticity, information, cost, enforcement and using policies together."])


# 8.2
def nit(p):
    p.seg((0, 0), (0.86, 0.86), MUTED, 3, True)
    p.label(0.87, 0.85, "no tax", MUTED, 17)
    p.area([(0, 0), (0, 0.3), (0.6, 0.6)], GREEN)
    p.seg((0, 0.3), (0.6, 0.6), GREEN, 4)
    p.seg((0.6, 0.6), (0.9, 0.75), RED, 4)
    p.label(0.9, 0.62, "with NIT", INK, 17, "middle")
    p.guide(0.6, 0.6, "T", "")
    p.label(-0.015, 0.28, "G", INK, 17, "end")
    p.label(0.06, 0.2, "payment", GREEN, 17)


def p82():
    return poster("ae-poster-8-2", "8.2", "Equity and Redistribution",
                  "Equity, poverty, the poverty trap and redistribution policies on one sheet, for A4 or A3.", [
        (1.85, [(1, "1  Equity, equality, efficiency", "8.2.1 · 8.2.2", BLUE, [
            columns([("Equity", BLUE, ["Fairness. A normative idea: people may disagree about what is fair."]),
                     ("Equality", GREEN, ["Everyone receiving the same share of income, wealth or opportunity."]),
                     ("Efficiency", PURPLE, ["Resources used to give the greatest output and welfare."])], 18),
            para("Redistribution may improve equity but weaken incentives, so there can be a trade-off.", 18, BLUE, True, True)])]),
        (3.0, [(1, "2  Poverty", "8.2.3", RED, [
            terms([("Absolute poverty", "Income too low to afford basic needs such as food, shelter and clothing."),
                   ("Relative poverty", "Income low compared with others in the same society, e.g. below 60% of median income."),
                   ("Why it matters", "Absolute poverty may fall as an economy grows while relative poverty persists.")], RED, 18)]),
               (1.1, "3  The poverty trap", "8.2.4", AMBER, [
            para("Earning an extra £100 may leave a household little better off:", 18),
            table(["Effect", "£"], [["Extra earnings", "+100"], ["Income tax", "−20"], ["Social insurance", "−10"],
                                    ["Benefits withdrawn", "−60"], ["Net gain", "+10"]], AMBER, 0.68, 17),
            para("Effective marginal tax rate: 90%. The incentive to work more may be weak.", 17, AMBER, True)])]),
        (3.1, [(1.1, "4  Negative income tax", "8.2.5", GREEN, [
            graphs(285, [("Income after tax and benefit", "", nit)], "Earnings", "£"),
            para("G: guaranteed income. T: threshold.", 17, MUTED, False, True)]),
               (1, "5  Worked example", "8.2.5", PURPLE, [
            para("Threshold £20 000, rate 50%. Payment = 50% of the gap below the threshold.", 18),
            table(["Earnings", "Payment", "Income"], [["£0", "£10 000", "£10 000"], ["£12 000", "£4 000", "£16 000"],
                                                      ["£20 000", "£0", "£20 000"]], PURPLE, 0.34, 17),
            para("Each extra £1 earned raises income by 50p.", 17, PURPLE, True)])]),
        (2.4, [(1, "6  Policies compared", "8.2.5", BLUE, [
            table(["Policy", "Possible strength", "Possible drawback"], [
                ["Universal benefits", "Simple, high take-up, no stigma", "Expensive; also paid to the well-off"],
                ["Means-tested benefits", "Targeted at those in need", "Low take-up; can create a poverty trap"],
                ["Negative income tax", "Joins tax and benefits; work still pays", "Cost depends on threshold and rate"],
                ["Universal basic income", "Security for all; little administration", "Very costly; may reduce work effort"]],
                BLUE, 0.26, 17)])]),
    ], ["Separate the positive effects of a policy from the normative question of what is fair.",
        "Evaluate cost, targeting, work incentives and administration."])


# 8.3 poster 1
def mrp_curve(p):
    def f(u):
        return 0.78 - 2.2 * (u - 0.34) ** 2
    path(p, f, 0.05, 0.34, MUTED, 3, True)
    path(p, f, 0.34, 0.86, BLUE)
    end_label(p, f, 0.86, "MRP", BLUE)
    p.seg((0, 0.42), (0.9, 0.42), RED, 3)
    p.label(0.92, 0.4, "W", RED, 18)
    u = 0.34 + ((0.78 - 0.42) / 2.2) ** 0.5
    p.guide(u, 0.42, "L1", "W1")


def demand_shift(p):
    p.curve((0.7, -0.7), "D1", MUTED, 0.08, 0.78)
    p.curve((0.92, -0.7), "D2", BLUE, 0.12, 0.84)
    p.arrow((0.42, 0.42), (0.55, 0.52), BLUE)


def supply_shift(p):
    p.curve((0.3, 0.7), "S1", MUTED, 0.08, 0.76)
    p.curve((0.08, 0.7), "S2", GREEN, 0.12, 0.84)
    p.arrow((0.45, 0.58), (0.58, 0.51), GREEN)


def market(p):
    d, s = (0.9, -0.8), (0.1, 0.8)
    p.curve(d, "D", BLUE, 0.08, 0.86)
    p.curve(s, "S", GREEN, 0.08, 0.86)
    p.guide(*p.meet(d, s), "Le", "We")


def firm(p):
    p.curve((0.9, -0.8), "MRP", BLUE, 0.08, 0.8)
    p.seg((0, 0.5), (0.8, 0.5), GREEN, 4)
    p.label(0.82, 0.54, "ACL=MCL", GREEN, 17, "middle")
    p.guide(0.5, 0.5, "L1", "We")


def p83a():
    return poster("ae-poster-8-3", "8.3", "Labour Demand and Wages",
                  "Marginal revenue product, labour supply and the competitive labour market on one sheet, for A4 or A3.", [
        (3.0, [(1, "1  Marginal revenue product", "8.3.4", BLUE, [
            para("MRP = marginal physical product × marginal revenue. Product price £5:", 17),
            table(["Workers", "TP", "MPP", "MRP £"], [["1", "10", "10", "50"], ["2", "24", "14", "70"], ["3", "39", "15", "75"],
                  ["4", "48", "9", "45"], ["5", "55", "7", "35"]], BLUE, 0.34, 17),
            para("At a wage of £45 the firm employs 4 workers.", 17, BLUE, True)]),
               (1.1, "2  The firm's demand for labour", "8.3.4", PURPLE, [
            graphs(300, [("Hire up to where W = MRP", "", mrp_curve)], "L", "W"),
            para("The falling part of MRP is the firm's demand curve for labour.", 17, MUTED, False, True)])]),
        (3.4, [(1, "3  Demand for labour", "8.3.1 to 8.3.3", AMBER, [
            terms([("Derived demand", "Labour is wanted for what it helps to produce."),
                   ("Shifts", "Product demand and price, productivity, the price and availability of capital."),
                   ("Movement along", "Caused by a change in the wage rate.")], AMBER, 18),
            graphs(190, [("Rise in demand", "", demand_shift)], "L", "W")]),
               (1, "4  Supply of labour", "8.3.5 · 8.3.6", GREEN, [
            terms([("Wage factors", "Pay, overtime and bonuses compared with other jobs."),
                   ("Non-wage factors", "Conditions, hours, holidays, security, status, location, training needed."),
                   ("Shifts", "Non-wage factors, qualifications and migration. A wage change is a movement.")], GREEN, 18),
            graphs(190, [("Rise in supply", "", supply_shift)], "L", "W")])]),
        (2.8, [(1, "5  Wages in a perfectly competitive labour market", "8.3.7", RED, [
            graphs(290, [("Market", "Demand and supply set the wage", market),
                         ("One firm", "A wage taker: it employs up to MRP = MCL", firm)], "L", "W"),
            para("Assumes many employers and workers, identical labour, good information and free movement.", 17, INK, True, True)])]),
    ], ["Link every shift to the labour market in the question and say which curve moves.",
        "MRP theory is harder to apply where output per worker cannot easily be measured."], part=1)


# 8.3 poster 2
def wage_floor(p):
    d, s = (0.9, -0.8), (0.1, 0.8)
    p.curve(d, "D", BLUE, 0.08, 0.86)
    p.curve(s, "S", GREEN, 0.08, 0.86)
    p.guide(*p.meet(d, s), "Le", "We")
    p.seg((0, 0.68), (0.88, 0.68), RED, 4)
    p.label(0.9, 0.66, "Wm", RED, 18)
    p.guide(0.275, 0.68, "LD", "")
    p.guide(0.725, 0.68, "LS", "")


MRP, ACL, MCL = (0.9, -0.6), (0.15, 0.5), (0.15, 1.0)


def _monopsony_curves(p):
    p.curve(MRP, "MRP", BLUE, 0.08, 0.86)
    p.curve(ACL, "ACL=S", GREEN, 0.08, 0.8)
    p.curve(MCL, "MCL", RED, 0.08, 0.7)


def monopsony(p):
    _monopsony_curves(p)
    lm = p.meet(MRP, MCL)[0]
    lc, wc = p.meet(MRP, ACL)
    wm = ACL[0] + ACL[1] * lm
    p.seg((lm, wm), p.meet(MRP, MCL), MUTED, 1.8, True)
    dot(p, *p.meet(MRP, MCL), RED)
    p.guide(lm, wm, "Lm", "Wm")
    p.guide(lc, wc, "Lc", "Wc")


def monopsony_floor(p):
    _monopsony_curves(p)
    lc, wc = p.meet(MRP, ACL)
    lm = p.meet(MRP, MCL)[0]
    p.guide(lm, ACL[0] + ACL[1] * lm, "L1", "W1")
    p.seg((0, wc), (lc, wc), PURPLE, 5)
    p.guide(lc, wc, "L2", "Wmin")


def rent(p):
    d, s = (0.95, -0.7), (0.15, 0.6)
    u, w = p.meet(d, s)
    p.area([(0, 0.15), (0, w), (u, w)], GREEN)
    p.area([(0, 0), (0, 0.15), (u, w), (u, 0)], AMBER)
    p.curve(d, "D", BLUE, 0.08, 0.86)
    p.curve(s, "S", INK, 0.0, 0.86)
    p.guide(u, w, "L", "W")
    p.label(0.04, w - 0.09, "rent", GREEN, 17)
    p.label(0.12, 0.08, "transfer earnings", AMBER, 17)


def p83b():
    return poster("ae-poster-8-3b", "8.3", "Imperfect Labour Markets and Pay",
                  "Trade unions, minimum wages, monopsony, wage differentials and economic rent on one sheet, for A4 or A3.", [
        (3.0, [(1, "1  Union or minimum wage", "8.3.8", RED, [
            graphs(295, [("In a competitive market", "", wage_floor)], "L", "W"),
            para("A wage above We may cut employment to LD and leave excess supply LD to LS.", 17, MUTED, False, True)]),
               (1, "2  Monopsony", "8.3.8", BLUE, [
            graphs(295, [("A single dominant employer", "", monopsony)], "L", "W"),
            para("Hires where MRP = MCL: wage and employment below the competitive Wc, Lc.", 17, MUTED, False, True)])]),
        (2.9, [(1.15, "3  Wage floor in monopsony", "8.3.8", PURPLE, [
            graphs(290, [("Wages and jobs can both rise", "", monopsony_floor)], "L", "W"),
            para("With a floor at Wmin, MCL is flat up to L2. Too high a floor may reduce jobs.", 17, MUTED, False, True)]),
               (1, "4  What affects the outcome", "8.3.8", AMBER, [
            terms([("Trade union power", "Membership, how essential the workers are and the elasticity of demand for labour."),
                   ("Productivity deals", "Higher MRP may allow higher pay without job losses."),
                   ("National minimum wage", "Effect depends on its level, elasticities and employer power.")], AMBER, 18)])]),
        (3.2, [(1, "5  Wage differentials", "8.3.9", GREEN, [
            table(["Higher pay may reflect", "Example"], [
                ["High demand (high MRP)", "Skills that earn firms large revenue"],
                ["Limited supply", "Long training or rare talent"],
                ["Compensation", "Dangerous or unsocial work"],
                ["Market imperfections", "Unions, monopsony, immobility, poor information"],
                ["Discrimination", "Unequal treatment of similar workers"]], GREEN, 0.44, 16)]),
               (1.05, "6  Transfer earnings and rent", "8.3.10", AMBER, [
            graphs(250, [("Splitting total earnings", "", rent)], "L", "W"),
            terms([("Transfer earnings", "The least needed to keep a worker in the occupation."),
                   ("Economic rent", "Pay above that. Larger where supply is inelastic.")], AMBER, 16)])]),
    ], ["In monopsony, find employment from MRP = MCL, then read the wage from ACL.",
        "Differentials come from demand, supply and imperfections together."], part=2)


ALL = {"8.1": p81, "8.2": p82, "8.3": p83a, "8.3b": p83b}

if __name__ == "__main__":
    problems = []
    for num in sys.argv[1:] or ALL:
        problems += ALL[num]()
        print(num, "done")
    sys.exit("\n".join(problems) if problems else None)
