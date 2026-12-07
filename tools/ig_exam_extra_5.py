"""Exam-style questions, batch 5: fills topic gaps found on lesson pages. Appended after batches 1 to 4. See ig_exam_extra.py."""

K, A, N, E = "K", "A", "N", "E"

DATA = {
    "ig-government-intervention": [
        ("Analyse", 6, "Analyse, using a demand and supply diagram, the effects of a minimum price on the market for alcohol.",
         "Set the minimum price above equilibrium. Show the effect on both quantity demanded and quantity supplied.",
         [[(K, "A minimum price is the lowest price that can legally be charged, and it only has an effect if it is set above the equilibrium price.")],
          [(A, "On the diagram, the price of alcohol rises from the equilibrium to the minimum price, shown by a horizontal line above where demand meets supply."),
           (N, "Quantity demanded is likely to contract, because alcohol becomes more expensive."),
           (N, "Quantity supplied may extend, because selling is more profitable, so a surplus could appear.")],
          [(N, "Consumption may fall, which could reduce health problems and the external costs of drinking."),
           (N, "If demand is price inelastic, the fall is likely to be small, and consumers would spend more on alcohol, which may hit poorer households hardest.")]]),
        ("Discuss", 8, "Discuss whether regulation is the best way for a government to reduce pollution by firms.",
         "Give both sides, compare with at least one other policy and reach a judgement.",
         [[(K, "Regulation means laws and rules that firms must follow, such as a limit on emissions.")],
          [(N, "It could reduce pollution directly, because firms that break the limit may be fined or closed."),
           (A, "A ban on dumping chemicals in rivers, for example, is clear and may protect health quickly.")],
          [(N, "However, regulation needs inspection and enforcement, which can be costly, and some firms may ignore the rules if fines are low."),
           (N, "Complying may raise costs, which could lead to higher prices or job losses, and firms have little reason to cut pollution below the limit.")],
          [(N, "A tax on pollution could raise revenue and give a continuing incentive to cut emissions, although the right rate is hard to set.")],
          [(E, "Regulation is likely to be the better choice where a pollutant is very harmful and can be monitored."),
           (E, "Where firms differ greatly in how cheaply they can cut pollution, a tax may work better, so a mix of policies could be most effective.")]]),
    ],
    "ig-economies-of-scale": [
        ("Explain", 4, "Explain two external economies of scale.",
         "External means the whole industry grows. Develop each one to a lower average cost.",
         [[(K, "A skilled labour force may develop in an area where an industry is concentrated."),
           (N, "Firms could then spend less on recruiting and training, which lowers their average cost.")],
          [(K, "Specialist suppliers may set up close to the industry."),
           (N, "This could reduce transport costs and delays, so average cost falls for each firm even if it has not grown itself.")]]),
    ],
}
