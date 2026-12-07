"""A Level Economics unit 1 classroom posters. Run: python3 tools/posters/unit_1.py [1.5 ...]
Writes artifacts_src/ae-poster-1-n/ and local PDF/PNG copies in Media/Posters/."""
import sys

from poster_grid import *


def ppc(ox, oy, w, h, colour=BLUE, dash=False, rx=1.0, ry=1.0):
    """A bowed-out PPC from the y axis to the x axis."""
    d = ' stroke-dasharray="8 6"' if dash else ""
    ax, ay = w * rx, h * ry
    svg.append(f'<path d="M {ox} {oy - ay} C {ox + ax * .55} {oy - ay}, {ox + ax} {oy - ay * .55}, {ox + ax} {oy}" '
               f'fill="none" stroke="{colour}" stroke-width="4"{d}/>')


def dot(x, y, label, colour):
    svg.append(f'<circle cx="{x}" cy="{y}" r="7" fill="{colour}"/>')
    text(x + 12, y - 6, label, 19, colour, True)


def graph(ox, oy, w, h):
    axes(ox, oy, w, h, "Consumer goods", "Capital goods")


def points(x, y, w):
    ox, oy = x + 30, y + 330
    graph(ox, oy, 300, 290)
    ppc(ox, oy, 260, 260)
    dot(ox + 260 * .707, oy - 260 * .707, "A", GREEN)
    dot(ox + 90, oy - 100, "B", AMBER)
    dot(ox + 245, oy - 245, "C", RED)
    for i, (k, v, c) in enumerate((("A  efficient", "on the curve: all resources used well", GREEN),
                                   ("B  inefficient", "inside: resources unused or wasted", AMBER),
                                   ("C  unattainable", "outside: not possible with today's resources", RED))):
        text(x + 360, y + 90 + i * 84, k, 20, c, True)
        for j, r in enumerate(wrap(v, w - 360, 17)):
            text(x + 360, y + 114 + i * 84 + j * 21, r, 17)


def shapes(x, y, w):
    for i, (name, sub) in enumerate((("Constant opportunity cost", "resources equally suited"),
                                     ("Increasing opportunity cost", "resources not equally suited"))):
        left = x + i * (w / 2)
        ox, oy = left + 24, y + 250
        axes(ox, oy, 210, 180, "Good X", "Good Y")
        if i:
            ppc(ox, oy, 170, 160, PURPLE)
        else:
            line(ox, oy - 160, ox + 170, oy, BLUE, 4)
        for j, r in enumerate((name.split()[0], "opportunity cost")):
            text(left + w / 4, y + 24 + j * 22, r, 19, PURPLE if i else BLUE, True, "middle")
        text(left + w / 4, y + 300, sub, 17, MUTED, anchor="middle")


def shifts(x, y, w):
    for i, (name, sub) in enumerate((("Outward shift", "more or better resources, new technology"),
                                     ("Inward shift", "resources lost: war, disaster, emigration"),
                                     ("Pivot", "change affecting one good only"))):
        cw = w / 3
        left = x + i * cw
        ox, oy = left + 28, y + 235
        axes(ox, oy, cw - 70, 175, "X", "Y")
        ppc(ox, oy, 175, 130, MUTED)
        if i == 0:
            ppc(ox, oy, 235, 165, GREEN)
            arrow(ox + 118, oy - 88, ox + 158, oy - 115, GREEN, 4)
        elif i == 1:
            ppc(ox, oy, 120, 88, RED)
            arrow(ox + 125, oy - 93, ox + 92, oy - 68, RED, 4)
        else:
            ppc(ox, oy, 250, 130, PURPLE)
            arrow(ox + 178, oy - 20, ox + 244, oy - 20, PURPLE, 4)
        text(left + cw / 2, y + 30, name, 21, INK, True, "middle")
        for j, r in enumerate(wrap(sub, cw - 20, 17)):
            text(left + cw / 2, y + 282 + j * 21, r, 17, MUTED, anchor="middle")


def p11():
    return poster("ae-poster-1-1", "1.1", "Scarcity, Choice and Opportunity Cost",
                  "The basic economic problem on one sheet, for A4 or A3.", [
        (3.1, [(1, "1  The fundamental economic problem", "1.1.1", BLUE, [
            columns([("Unlimited wants", RED, ["People, firms and governments want more goods and services than they have."]),
                     ("Limited resources", BLUE, ["Land, labour, capital and enterprise are finite."])], 20),
            flow(["SCARCITY", "CHOICE", "OPPORTUNITY COST"], BLUE, 23),
            para("Scarcity affects rich and poor alike: it is about resources being limited compared with wants, not about having very little.", 21, MUTED, centre=True)])]),
        (3.1, [(1, "2  Opportunity cost", "1.1.3", GREEN, [
            boxed("The next best alternative forgone when a choice is made", GREEN, 25),
            table(["Who chooses", "The choice", "Possible opportunity cost"], [
                ["Individual", "Spends Saturday revising", "The pay from a shift at work, if that was the next best use"],
                ["Firm", "Spends its profit on new machines", "The staff training it could have paid for"],
                ["Government", "Builds a new hospital", "The school that the same funds could have built"]], GREEN),
            para("Choices have to be made at every level (1.1.2).", 20, MUTED, centre=True)])]),
        (2.6, [(1, "3  Three questions every economy must answer", "1.1.4", PURPLE, [
            columns([("What to produce?", PURPLE, ["Which goods and services, and how much of each.", "e.g. more health care or more defence?"]),
                     ("How to produce?", AMBER, ["Which mix of factors of production to use.", "e.g. many workers or more machines?"]),
                     ("For whom?", GREEN, ["How the output is shared out.", "e.g. by ability to pay, by need or equally?"])], 21)])]),
    ], ["Say \"next best alternative\", not just \"what you give up\".",
        "Apply it to the person, firm or government in the question."])


def p12():
    return poster("ae-poster-1-2", "1.2", "Economic Methodology",
                  "How economists work, on one sheet, for A4 or A3.", [
        (2.6, [(1, "1  Economics as a social science", "1.2.1", BLUE, [
            flow(["Observe behaviour", "Build a model with assumptions", "Test it against evidence", "Keep, change or reject it"], BLUE, 20, 96),
            para("Economists study people, so controlled experiments are difficult and behaviour may change. Models simplify reality to show the main links.", 21, centre=True)])]),
        (3.5, [(1, "2  Positive and normative statements", "1.2.2", PURPLE, [
            columns([("Positive: what is", GREEN, ["Can be tested against evidence.", "It may turn out to be false and still be positive.",
                                                    "\"A tax on sugar will reduce the quantity bought.\"", "\"Unemployment fell last year.\""]),
                     ("Normative: what ought to be", RED, ["A value judgement that evidence alone cannot settle.", "Often uses should, ought, fair or too much.",
                                                           "\"The government should tax sugar.\"", "\"Unemployment is a worse problem than inflation.\""])], 21),
            para("Economists may agree on the facts and still disagree about what to do.", 21, MUTED, centre=True)])]),
        (3.4, [(1, "3  Ceteris paribus", "1.2.3", AMBER, [
            boxed("Other things being equal", AMBER, 26),
            para("Change one variable and hold the rest constant, so its effect can be isolated.", 21),
            para("Example", 21, AMBER, True),
            para("A rise in the price of coffee is likely to reduce the quantity demanded, ceteris paribus.", 21),
            para("If incomes rise at the same time, sales might not fall.", 21)]),
               (1.25, "4  The time period", "1.2.4", GREEN, [
            terms([("Short run", "At least one factor of production is fixed, e.g. the size of a factory."),
                   ("Long run", "All factors of production can be varied."),
                   ("Very long run", "Technology and other key inputs, such as rules and social habits, can also change.")], GREEN, 20),
            para("These are not fixed lengths of calendar time: they differ between industries.", 19, MUTED)])]),
    ], ["Spot value words to identify normative statements.",
        "Use ceteris paribus when predicting the effect of one change, then ask what else might change."])


def p13():
    return poster("ae-poster-1-3", "1.3", "Factors of Production",
                  "The factors of production and specialisation on one sheet, for A4 or A3.", [
        (3.1, [(1, "1  The four factors and their rewards", "1.3.1 · 1.3.3", BLUE, [
            columns([("Land", GREEN, ["Natural resources.", "e.g. farmland, oil, water, fish", "Reward: RENT"]),
                     ("Labour", BLUE, ["Human effort, physical and mental.", "e.g. nurses, drivers, designers", "Reward: WAGES"]),
                     ("Capital", PURPLE, ["Man-made aids to production.", "e.g. machines, tools, factories", "Reward: INTEREST"]),
                     ("Enterprise", AMBER, ["Organising the others and taking risk.", "e.g. a business founder", "Reward: PROFIT"])], 21)])]),
        (2.6, [(1, "2  Physical capital", "1.3.2", PURPLE, [
            para("Man-made goods used to produce other goods and services.", 21),
            bullets(["Machinery and equipment", "Buildings and transport links", "Increased by investment"], PURPLE, 20)]),
               (1, "3  Human capital", "1.3.2", GREEN, [
            para("The skills, knowledge, experience and health of workers.", 21),
            bullets(["Education and training", "Health care", "Experience at work"], GREEN, 20),
            para("More of either may raise productivity.", 20, MUTED)])]),
        (3.3, [(1.5, "4  Division of labour", "1.3.4", RED, [
            para("Production is split into separate tasks, and each worker specialises.", 21),
            columns([("Advantages", GREEN, ["Practice makes workers faster", "Less time lost changing task", "Specialist machines can be used", "Output per worker may rise"]),
                     ("Disadvantages", RED, ["Work may become boring", "Workers depend on each other", "One stoppage can halt all output", "Narrow skills raise the risk of unemployment"])], 19)]),
               (1, "5  The entrepreneur", "1.3.5", AMBER, [
            terms([("Takes risks", "Puts money and time into an idea with no certainty of profit."),
                   ("Organises", "Brings land, labour and capital together and makes the key decisions."),
                   ("Why it matters today", "New firms and ideas may create jobs, competition, innovation and growth.")], AMBER, 20)])]),
    ], ["Money is not a factor of production: capital means man-made resources used to produce.",
        "Match each reward to its factor, and apply the factors to the industry in the question."])


def p14():
    return poster("ae-poster-1-4", "1.4", "Resource Allocation in Economic Systems",
                  "Market, planned and mixed economies on one sheet, for A4 or A3.", [
        (2, [(1, "1  A spectrum of systems", "1.4.1", BLUE, [
            flow(["MARKET: decisions by consumers and firms", "MIXED: private and public sectors share decisions", "PLANNED: decisions by the state"], BLUE, 20, 100),
            para("Most real economies are mixed, with different amounts of government involvement.", 20, MUTED, centre=True)])]),
        (3.3, [(1, "2  How each system answers the three questions", "1.4.2", PURPLE, [
            table(["Question", "Market", "Planned", "Mixed"], [
                ["What to produce?", "Consumer demand and the chance of profit", "The government's plan", "Markets for most goods; government for some, such as defence"],
                ["How to produce?", "Firms choose the method likely to cost least", "The government directs resources and methods", "Firms decide, within laws and regulations"],
                ["For whom?", "Those able and willing to pay", "The state shares out output", "Ability to pay, with taxes, benefits and free services"],
                ["Signals used", "Prices and profits", "Targets and instructions", "Prices, adjusted by policy"]], PURPLE, 0.19, 19)])]),
        (3.3, [(1, "3  Market economy", "", GREEN, [
            para("Possible strengths", 21, GREEN, True),
            bullets(["Wide choice", "Incentives to be efficient and innovate", "Responds to changes in demand"], GREEN, 19),
            para("Possible weaknesses", 21, RED, True),
            bullets(["Inequality", "Public goods may not be provided", "External costs and monopoly power"], RED, 19)]),
               (1, "4  Planned economy", "", RED, [
            para("Possible strengths", 21, GREEN, True),
            bullets(["Essentials can be provided for all", "Less inequality", "Can direct resources to national aims"], GREEN, 19),
            para("Possible weaknesses", 21, RED, True),
            bullets(["Planners lack information", "Weak incentives", "Shortages, surpluses and little choice"], RED, 19)]),
               (1, "5  Mixed economy", "", AMBER, [
            para("Aims to keep the benefits of markets while the government deals with their failures.", 20),
            para("The question is how much to intervene.", 21, AMBER, True),
            para("Too little may leave market failure. Too much may bring government failure, high taxes and weak incentives.", 20)])]),
    ], ["Compare systems using what, how and for whom.",
        "Judge which may work better for the particular good, country or aim in the question."])


def p15():
    return poster("ae-poster-1-5", "1.5", "Production Possibility Curves",
                  "Every PPC diagram you need on one sheet, for A4 or A3.", [
        (3.6, [(1.25, "1  Reading the curve", "1.5.1 · 1.5.4", BLUE, [
            para("Maximum combinations of two goods when all resources are fully and efficiently used.", 18),
            drawing(350, points)]),
               (1, "2  Shape", "1.5.2", PURPLE, [
            drawing(315, shapes),
            para("A bowed-out curve: each extra unit of X costs more Y.", 18, MUTED, centre=True)])]),
        (3, [(1, "3  Shifts and pivots", "1.5.3", GREEN, [drawing(325, shifts)])]),
        (2.9, [(1.15, "4  Calculating opportunity cost", "1.5.2", RED, [
            table(["Point", "Cloth", "Wheat", "Wheat lost"], [
                ["A", "0", "100", "–"], ["B", "10", "90", "10 wheat"], ["C", "20", "70", "20 wheat"],
                ["D", "30", "40", "30 wheat"], ["E", "40", "0", "40 wheat"]], RED, 0.16, 17)]),
               (1, "5  Choices today and growth", "1.5.3", AMBER, [
            terms([("More capital goods", "Fewer consumer goods now, but the PPC is likely to shift further out later."),
                   ("More consumer goods", "Higher living standards now, but slower growth is likely."),
                   ("From inside to the curve", "Using idle resources can raise output of both goods.")], AMBER, 19)])]),
    ], ["Label both axes and every curve, and show shifts with arrows.",
        "A move from inside the curve is not the same as an outward shift of the curve."])


def p16():
    return poster("ae-poster-1-6", "1.6", "Classification of Goods and Services",
                  "Free, private, public, merit and demerit goods on one sheet, for A4 or A3.", [
        (2.5, [(1, "1  Free goods", "1.6.1", GREEN, [
            para("Not scarce: there is enough for everyone at a zero price.", 20),
            bullets(["No resources used to supply them", "No opportunity cost", "e.g. air to breathe, sunlight"], GREEN, 20),
            para("Free of charge is not the same as a free good: free schooling uses scarce resources.", 19, MUTED)]),
               (1, "2  Private (economic) goods", "1.6.1", BLUE, [
            para("Scarce, with an opportunity cost.", 20),
            terms([("Rival", "One person's use leaves less for others."),
                   ("Excludable", "Those who do not pay can be kept out.")], BLUE, 20),
            para("e.g. a sandwich, a phone, a pair of shoes", 19, MUTED)])]),
        (3, [(1, "3  Public goods", "1.6.2", PURPLE, [
            columns([("Non-rival", PURPLE, ["One person's use does not reduce the amount left for others."]),
                     ("Non-excludable", PURPLE, ["It is not practical to stop non-payers benefiting."]),
                     ("Examples", BLUE, ["Street lighting, national defence, flood barriers."])], 20),
            flow(["Non-payers still benefit", "Free rider problem", "Firms struggle to charge", "The market may not provide it"], PURPLE, 19, 80)])]),
        (3.4, [(1, "4  Merit goods", "1.6.3", GREEN, [
            para("Better for people than they realise.", 21, GREEN, True),
            flow(["Imperfect information", "Under-consumed"], GREEN, 19, 70),
            bullets(["e.g. vaccinations, education, health checks", "Consumers may underrate the benefit to themselves", "A government may subsidise, provide or inform"], GREEN, 20)]),
               (1, "5  Demerit goods", "1.6.4", RED, [
            para("Worse for people than they realise.", 21, RED, True),
            flow(["Imperfect information", "Over-consumed"], RED, 19, 70),
            bullets(["e.g. cigarettes, harmful drugs, too much alcohol", "Consumers may underrate the harm to themselves", "A government may tax, restrict, ban or inform"], RED, 20)])]),
    ], ["A good provided by the government is not automatically a public good.",
        "Calling something a merit or demerit good involves a value judgement."])


ALL = {"1.1": p11, "1.2": p12, "1.3": p13, "1.4": p14, "1.5": p15, "1.6": p16}

if __name__ == "__main__":
    problems = []
    for num in sys.argv[1:] or ALL:
        problems += ALL[num]()
        print(num, "done")
    sys.exit("\n".join(problems) if problems else None)
