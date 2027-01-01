#!/usr/bin/env python3
"""Builds artifacts_src/a-level-marked-essays/index.html: six marked CIE 9708 essays (8, 12 and 20 marks).

Each essay has a real question from a past paper, a fictional student answer with numbered highlights, an
improved version as a chain of K/A/N/E steps, and the marking. Every essay fixes a different weakness.
Run from the repo root: python3 tools/artifact-kit/mk_marked_essays.py, then python3 build.py.
"""
import re, html, os, json

OUT = os.path.join(os.path.dirname(__file__), "..", "..", "artifacts_src", "a-level-marked-essays", "index.html")


def esc(s):
    return html.escape(s, quote=False)


def stu(text):
    """Student answer: paragraphs split on blank lines, {n|text} marks a numbered highlight."""
    paras = []
    for p in text.strip().split("\n\n"):
        p = esc(p.strip())
        p = re.sub(r"\{(\d+)\|(.+?)\}", r'<mark class="hl miss" data-n="\1">\2</mark>', p)
        paras.append(f"<p>{p}</p>")
    return "".join(paras)


def chain_blocks(blocks):
    """A figure inside a block closes the chain div and a following step starts a new one, as on the Edexcel page."""
    html_out = []
    for block in blocks:
        if isinstance(block, dict):
            html_out.append(f'<figure class="dg"><div data-dg="{block["dg"]}"></div><figcaption>{esc(block["cap"])}</figcaption></figure>')
            continue
        cur = []
        parts = []
        n = 0
        for it in block:
            if isinstance(it, dict):
                if cur:
                    parts.append('<div class="chain-p">' + "".join(cur) + "</div>")
                    cur = []
                parts.append(f'<figure class="dg"><div data-dg="{it["dg"]}"></div><figcaption>{esc(it["cap"])}</figcaption></figure>')
                continue
            tag, text = it
            n += 1
            if cur:
                cur.append('<div class="ar" aria-hidden="true">↓</div>')
            cur.append(f'<div class="st {tag.lower()}"><span class="no">{n}</span><span class="tx">{esc(text)}</span><span class="ty">{tag}</span></div>')
        if cur:
            parts.append('<div class="chain-p">' + "".join(cur) + "</div>")
        html_out.append("".join(parts))
    return "".join(html_out)


def essay(e):
    earned = "".join(f'<li><span class="tg {t}">{t}</span>{esc(x)}</li>' for t, x in e["earned"])
    missed = "".join(f"<li>{esc(x)}</li>" for x in e["missed"])
    absent = "".join(f"<li>{esc(x)}</li>" for x in e["absent"])
    changes = "".join(f"<tr><td>{esc(a)}</td><td>{esc(b)}</td></tr>" for a, b in e["changes"])
    diag = f'<div class="diagbox"><b>What to draw and label.</b> {esc(e["diag"])}</div>' if e.get("diag") else ""
    return f'''
<section id="{e["id"]}" role="tabpanel" hidden>
  <h2>{esc(e["title"])}</h2>
  <p class="focus"><b>Improvement focus:</b> {esc(e["focus"])} <span>{esc(e["focus_note"])}</span></p>
  <div class="qbox"><span class="cmd">{esc(e["cmd"])}</span> <span class="mark">{e["marks"]} marks</span><p class="qt">{esc(e["q"])}</p><p class="note">{esc(e["src"])}</p></div>

  <div class="sbs">
    <div class="col">
      <h3>Her answer</h3>
      <div class="stu"><b class="h">Student answer (fictional, written to show a common weakness)</b>{stu(e["student"])}</div>
    </div>
    <div class="col">
      <h3>An improved version</h3>
      {diag}
      <div class="imp"><b class="h">Each box is one step. The arrow means the next step is caused by it.</b>{chain_blocks(e["blocks"])}</div>
      <p class="note">An answer like this is aiming at about {e["aim"]}. Wording is hedged (could, may, likely) because the analysis is conditional.</p>
    </div>
  </div>

  <h3>Marking</h3>
  <div class="mkpanel">
    <p class="score">{e["score"]} / {e["marks"]}</p>
    <p class="note">{esc(e["split"])}</p>
    <div class="mk3">
      <div><h4>How the marks were earned</h4><ul>{earned}</ul></div>
      <div><h4>How marks were missed: in her answer (numbers match the highlights)</h4><ol>{missed}</ol></div>
      <div><h4>How marks were missed: not there at all</h4><ul>{absent}</ul></div>
    </div>
  </div>

  <h3>What changed, and why it earns more</h3>
  <table class="tb"><tr><th>What changed</th><th>Why it earns more marks</th></tr>{changes}</table>
</section>'''


ESSAYS = []

# ---------------------------------------------------------------- 1. keywords (8)
ESSAYS.append(dict(
    id="e1", tab="Indirect tax (8)", title="An indirect tax and who pays it",
    focus="Key words not used well.", focus_note="The reasoning is sound, but everyday phrases replace the terms the mark scheme looks for.",
    cmd="Explain and consider", marks=8,
    q="With the help of a demand and supply diagram, explain how the introduction of an indirect tax affects equilibrium in a market and consider the extent to which the incidence of the tax will fall on the consumer.",
    src="9708/22 February/March 2024, Question 2(a). Part (a) is point-marked: about 3 marks for knowledge (AO1), 3 for analysis (AO2) and 2 for the \"consider\" part (AO3).",
    student="""An indirect tax is a tax that the government puts on {1|stuff that is sold}. It makes it cost more to make things so {2|the supply line goes up and to the left}. The price goes up and {3|less is bought}. On the diagram the new price is higher than before so the consumer pays more of the tax. The business has to pay extra too and they give some of the money to the government.

However, the consumer may not pay all of it. {4|If people still buy the same amount when the price goes up}, like cigarettes, then the shop can put the whole tax on the price so the consumer pays most of it. But if people can easily buy something else, {5|the shop has to keep its prices low so it loses some of the money itself}. So it depends on {6|how much people care about the price}.""",
    diag="Draw D and S crossing at P₁, Q₁. Draw a second supply curve S + tax above S, the vertical gap being the tax per unit. Mark the new equilibrium P₂, Q₂. Read the price the producer keeps (P₂ minus the tax) down to the original S curve. Shade the consumer's share (P₁ to P₂) and the producer's share (below P₁), and label the tax revenue.",
    blocks=[[
        ("K", "An indirect tax is a tax on spending, such as VAT or an excise duty, which is paid to the government by the seller but may be passed on in the price."),
        ("N", "The tax raises the firm's cost of supplying each unit, so the supply curve shifts to the left (upwards by the amount of the tax per unit)."),
        ("N", "At the original price P₁ quantity demanded is now greater than quantity supplied, so the price is likely to be bid up."),
        ("N", "As the price rises to P₂ there is a contraction in quantity demanded along the demand curve, from Q₁ to Q₂. The new equilibrium has a higher price and a lower quantity."),
        ("K", "The incidence of a tax is how the burden is shared. The consumer's share is the rise in price (P₂ − P₁) per unit. The producer's share is the rest of the tax, because the price it keeps after paying the tax is lower than P₁."),
        ],
        {"dg": "tax", "cap": "Indirect tax: S shifts up by the tax. The price rises from P₁ to P₂ (consumer pays the red part) and the producer keeps P₂ minus the tax, which is below P₁ (producer pays the green part). Demand is steeper than supply, so the consumer bears more."},
        [
        ("N", "How much falls on the consumer depends on price elasticity of demand. If demand is price inelastic, for example cigarettes or petrol with few close substitutes, the quantity demanded falls proportionately less than the price rises."),
        ("E", "The seller is therefore likely to lose few sales when it passes the tax on, so the consumer is likely to bear most of the tax."),
        ("E", "If demand is price elastic, for example one brand of crisps with many substitutes, a rise in price would cause a more than proportional fall in quantity demanded, so the seller may absorb more of the tax to protect sales."),
        ("E", "The extent also depends on price elasticity of supply, because the side that is less responsive tends to carry more of the burden. The consumer is likely to bear most only when demand is less elastic than supply."),
    ]],
    aim="7 to 8 / 8", score=4,
    split="Knowledge about 1 / 3, analysis about 2 / 3, evaluation about 1 / 2",
    earned=[("K", "Knows that a tax raises costs and that the consumer and the business both pay some of it."),
            ("N", "The logic is correct: supply shifts left, price rises, quantity falls."),
            ("A", "Uses cigarettes as an example of a good where the consumer is likely to pay most."),
            ("E", "Sees that the answer depends on how easily people can switch to something else, which is the right test.")],
    missed=["\"Stuff that is sold\" is not a definition. Goods and services, and the tax type (VAT, excise duty, specific or ad valorem), are the words an examiner looks for.",
            "A supply \"line\" does not \"go\" anywhere. The supply curve shifts left, or upwards by the amount of the tax. A shift needs its direction and its cause.",
            "\"Less is bought\" should be a contraction in quantity demanded along the demand curve, not a change in demand.",
            "This describes price inelastic demand without naming it. The fall in quantity demanded is proportionately less than the rise in price.",
            "The incidence on the producer is the part of the tax it cannot pass on. Without the word incidence, and without \"price elastic\", the point reads as everyday talk.",
            "\"How much people care about the price\" is price elasticity of demand. This is the idea the whole consider part rests on, and it is never named."],
    absent=["The diagram is mentioned but not labelled: no S + tax, no P₁ and P₂, no Q₁ and Q₂, no marked consumer and producer share.",
            "No definition of incidence of a tax.",
            "No conclusion that uses the idea: the consumer bears most if demand is inelastic and less if demand is elastic."],
    changes=[("Technical terms replace everyday phrases: indirect tax, supply curve shifts left, contraction in quantity demanded, incidence, price inelastic.", "Knowledge marks reward accurate use of terms. The same ideas written with the right words earn AO1 marks that were missing."),
             ("The diagram is labelled with S + tax, P₁, P₂, Q₁, Q₂ and the two shares of the tax.", "A labelled diagram that matches the words is the marks in the knowledge and analysis rows, and it makes the incidence point easy to see."),
             ("\"How much people care\" becomes price elasticity of demand, with the reason (few close substitutes) and the effect on quantity demanded.", "The mark is for the concept named, then explained. Naming it alone would not earn the analysis mark."),
             ("The consider part ends on a judgement: the consumer is likely to bear most when demand is less elastic than supply.", "The \"to what extent\" part is answered with a condition and a verdict, not a repeat of the explanation.")]))

# ---------------------------------------------------------------- 2. chains (8)
ESSAYS.append(dict(
    id="e2", tab="Interest rates (8)", title="Lower interest rates, growth and inflation",
    focus="Chains of analysis not long or deep enough.", focus_note="Right ideas, but each one jumps straight to its result.",
    cmd="Explain and consider", marks=8,
    q="With the help of an aggregate demand and aggregate supply diagram, explain how a decrease in interest rates could cause economic growth and consider whether economic growth will always result in inflation.",
    src="9708/22 February/March 2024, Question 5(a). About 3 marks knowledge (AO1), 3 analysis (AO2) and 2 for the \"consider\" part (AO3).",
    student="""When interest rates decrease {1|people borrow more money and spend more. This increases AD so there is economic growth}. {2|On the diagram the AD curve moves to the right and GDP goes up.}

Economic growth does not always cause inflation. {3|If there is spare capacity in the economy then firms can produce more without raising prices.} But if the economy is near full employment, growth could cause inflation {4|because AD is greater than AS}. {5|So growth does not always cause inflation.}""",
    diag="An AD/AS diagram with a short-run aggregate supply curve that is flat at low output and steep near full capacity. Draw AD₁ and a shifted AD₂. Mark P₁, Y₁ and P₂, Y₂ on the axes. The best answers draw the shift twice: once in the flat part and once in the steep part, to show the effect on price.",
    blocks=[[
        ("K", "A fall in the interest rate (the cost of borrowing and the reward for saving) is the start of the chain."),
        ("N", "Borrowing becomes cheaper, so households are more likely to take loans and mortgages, and saving becomes less rewarding, so households are likely to spend more of their income."),
        ("N", "Firms also find more investment projects profitable at the lower rate of return required, so investment is likely to rise."),
        ("N", "Consumption (C) and investment (I) are components of aggregate demand, so AD shifts to the right, from AD₁ to AD₂."),
        ("N", "Firms see stocks falling and orders rising, so they are likely to increase output and take on more workers."),
        ("N", "Real GDP rises from Y₁ to Y₂. This is economic growth, and the multiplier may increase it further, as the extra income of workers is spent again."),
        ],
        {"dg": "adas", "cap": "The same increase in AD with spare capacity (left) and near full capacity (right). On the left real output rises a lot and the price level hardly moves. On the right output rises little and the price level rises more."},
        [
        ("N", "With spare capacity there are unemployed workers and idle machines, so firms can raise output without bidding up wages or the cost of materials. The price level may rise very little, as the left diagram shows."),
        ("N", "Near full capacity firms compete for scarce labour and resources, so wage and other costs rise, and firms are likely to pass these on in higher prices. This is demand-pull inflation."),
        ("E", "Growth is therefore not always inflationary. It is most likely to be inflationary when it comes from AD with little spare capacity. Growth from a shift of LRAS, such as better technology, could raise output with stable prices."),
    ]],
    aim="7 to 8 / 8", score=4,
    split="Knowledge about 2 / 3, analysis about 1 / 3, evaluation about 1 / 2",
    earned=[("K", "Links lower interest rates to more borrowing and spending, and AD shifting to the right."),
            ("A", "Distinguishes spare capacity from near full employment, which is the right context for the consider part."),
            ("N", "The conclusion that growth does not always cause inflation is correct and has a reason, even if a thin one."),
            ("E", "Recognises that the answer depends on how close the economy is to full capacity.")],
    missed=["Four steps in two sentences. Why do people borrow more? Which part of AD is it? Why do firms produce more? Without these links the chain cannot be credited as analysis.",
            "The diagram is described but not labelled: no AD₁ and AD₂, no real GDP and price level on the axes, and no mention of the shape of the aggregate supply curve. \"GDP goes up\" should be real GDP.",
            "Spare capacity is asserted. The reason, unemployed resources so costs are unlikely to rise, is the analysis, and it is missing.",
            "\"AD is greater than AS\" is a statement, not a chain. Firms cannot raise output, so they bid for scarce resources, costs rise and prices follow.",
            "The final sentence repeats the opening line. The consider part earns marks for saying when growth is and is not inflationary, not for restating the question."],
    absent=["Which components of AD change (consumption and investment) is never stated.",
            "No multiplier effect, so the second round of spending is lost.",
            "No mention that growth from a rise in LRAS is not inflationary, which is the strongest reply to \"always\"."],
    changes=[("The first sentence becomes six steps: interest rate, cost of borrowing, consumption and investment, AD shift, firms' output, real GDP.", "Each step is one cause and one effect, so the examiner can credit a fully developed chain. A jump from interest rates to growth earns only the first mark."),
             ("The AD/AS diagram is drawn with a curved aggregate supply curve and the shift shown twice.", "The diagram now shows the spare capacity and full capacity cases that the consider part asks about, so it works as evidence rather than decoration."),
             ("Spare capacity and full employment are each explained with a reason: idle resources against competition for scarce resources.", "Reasons turn assertions into analysis, so the consider part earns its two marks."),
             ("The ending names the condition that decides the answer and adds the supply-side route to growth.", "A reasoned verdict that uses a condition is what the evaluation mark rewards.")]))

# ---------------------------------------------------------------- 3. no conclusion (12)
ESSAYS.append(dict(
    id="e3", tab="Information (12)", title="Information and demerit goods",
    focus="Evaluation, but no conclusion.", focus_note="The counter-points are there, but the essay stops without ever answering the question.",
    cmd="Assess whether", marks=12,
    q="Assess whether the improved provision of information is likely to be the best method to reduce the consumption of demerit goods.",
    src="9708/22 February/March 2024, Question 2(b). Analysis and application are marked together out of 8 (AO1 + AO2), evaluation out of 4 (AO3). A justified conclusion is what lifts AO3 into the upper level.",
    student="""A demerit good is a good that is bad for people but they do not realise how bad, like cigarettes. Consumers have imperfect information so they overconsume, because the private benefit they think they get is higher than the true benefit. Improved information, such as health warnings and advertising campaigns, tells people the real harm, so the marginal private benefit curve shifts to the left towards the marginal social benefit curve. This reduces demand so consumption falls towards the socially optimum level. It is cheap for the government compared with a tax and it does not make poorer households worse off.

However, information may not work for everyone. {1|Cigarettes are addictive so smokers may carry on even though they know the harm.} {2|Some people may ignore the information.} It can take a long time for people to change their behaviour, and {3|campaigns cost money which could be spent on schools}.

Other methods could be used. A tax raises the price so quantity demanded falls and the government gets revenue, but if demand is inelastic the fall in consumption would be small and the tax is regressive. {4|A ban could stop consumption but it may create a black market.}""",
    diag=None,
    blocks=[[
        ("K", "A demerit good is one whose harm, to the consumer and often to others, is underestimated by consumers because of imperfect information, for example cigarettes or sugary drinks."),
        ("N", "Because the harm is underestimated, marginal private benefit (demand) is above marginal social benefit, so consumption is higher than the socially optimum level and there is a welfare loss."),
        ("N", "Improved information such as health warnings and campaigns could make consumers aware of the long-run cost, so they are likely to value the good less."),
        ("N", "Demand (MPB) shifts to the left towards MSB, so price and quantity fall, and consumption moves closer to the socially optimum level."),
        ("N", "Information does not raise the price, so it avoids the regressive effect of a tax on low-income households that spend a larger share of income on the good."),
        ],
        [
        ("E", "Information is likely to be much less effective where a good is addictive. A smoker who already knows the risks may have price inelastic demand and little response to a campaign, so the shift left is small."),
        ("E", "Information works slowly, as attitudes change over years, and campaigns cost money, so the effect on consumption this year may be small, and producers may spend more on advertising to counter it."),
        ("E", "A tax could work when information fails, because it raises the price immediately and raises revenue. But if demand is inelastic the fall in quantity is also small, which is why the two methods are more likely to work together."),
        ],
        [
        ("E", "Overall, improved information is unlikely to be the best method on its own for an addictive good such as cigarettes, because demand from those already addicted responds little to either information or a small price rise."),
        ("E", "It is more likely to be the best single method for goods that are not yet habitual, such as sugary drinks among young people, where beliefs and habits are still forming."),
        ("E", "The most significant factor is how addictive the good is. Where addiction is strong, information is likely to need a tax and regulation alongside it."),
    ]],
    aim="10 to 12 / 12", score=7,
    split="Analysis and application about 5 / 8 (upper Level 2), evaluation about 2 / 4 (Level 1: comments but no justified conclusion)",
    earned=[("K", "A clear definition of a demerit good with imperfect information as the cause."),
            ("N", "A good chain for information: awareness, MPB shifts left towards MSB, consumption falls."),
            ("A", "Cigarettes used as the example throughout."),
            ("E", "Several counter-points: addiction, time lag and cost, and two alternative methods.")],
    missed=["Addiction is the right point, but the chain stops after one sentence. Why does it matter? Because addicted demand is price inelastic and information does not shift it far.",
            "\"Some people may ignore it\" does not say who, or why. Without a reason it cannot be credited as evaluation.",
            "The cost of campaigns is true but is not linked to the question. Does it make information worse than other methods, or only one more cost?",
            "Each alternative gets one sentence and is not compared with information. \"Best\" needs a comparison, so the essay should say when a ban or tax beats information and when it does not."],
    absent=["There is no conclusion. The essay stops after the last alternative, so the question \"assess whether ... the best method\" is never answered. A conclusion earns the upper marks in AO3.",
            "No factor is named as the most important, such as how addictive the good is.",
            "No judgement that the methods may work best together."],
    changes=[("A final paragraph of three steps answers the question: Answer (unlikely best for addictive goods), Because (addicted demand responds little), Unless (goods that are not yet habitual).", "The conclusion is what the AO3 mark scheme calls a justified conclusion. Without it the evaluation stays in the lower level however good the points are."),
             ("Addiction is developed into a chain: addicted demand, price inelastic, small shift left.", "A developed evaluative comment is worth more than several listed ones."),
             ("The alternatives are compared with information instead of being listed.", "\"Best\" is a comparison, so each alternative is weighed against the method in the question."),
             ("One factor is named as the most significant.", "Naming and justifying the main factor is how a conclusion becomes a judgement rather than a summary.")]))

# ---------------------------------------------------------------- 4. summary, not conclusion (12)
ESSAYS.append(dict(
    id="e4", tab="Supply-side (12)", title="Supply-side policy and inflation",
    focus="Evaluation that is a summary, not a conclusion.", focus_note="The last paragraph feels like a conclusion, but it only repeats what has been said.",
    cmd="Assess the extent to which", marks=12,
    q="Assess the extent to which supply-side policy is the best method to reduce the rate of inflation.",
    src="9708/22 February/March 2025, Question 5(b). Analysis and application are marked together out of 8 (AO1 + AO2), evaluation out of 4 (AO3).",
    student="""Supply-side policies aim to increase the productive capacity of the economy. For example, spending on education and training increases the skills of workers, so labour productivity rises and the cost of producing each unit falls. This shifts the aggregate supply curve to the right and {1|the price level falls}. Deregulation and privatisation could also increase competition, so firms have to cut costs and lower prices.

However, {2|supply-side policies take a long time to work} and are expensive for the government, because training and infrastructure have to be paid for by taxes or borrowing. They may also not work if workers do not use the skills they have been given.

Another policy is contractionary monetary policy. A higher interest rate makes borrowing more expensive and saving more attractive, so consumption and investment fall and AD shifts to the left. This reduces demand-pull inflation quickly, but unemployment may rise.

{3|In conclusion, supply-side policy increases productivity, which lowers costs and reduces inflation. It takes a long time and is expensive. Monetary policy reduces AD quickly but increases unemployment.} {4|Therefore there are advantages and disadvantages of both policies.}""",
    diag=None,
    blocks=[[
        ("K", "Supply-side policies aim to raise the productive capacity of the economy, shifting long-run aggregate supply to the right, for example through education, training, deregulation or tax incentives."),
        ("N", "Better-trained workers are more productive, so output per worker rises and unit costs fall."),
        ("N", "Lower unit costs shift SRAS and LRAS to the right, so firms can supply more at each price level, and the price level rises more slowly or stops rising. It is the rate of inflation that falls."),
        ("A", "Privatisation or deregulation of an industry such as energy supply could increase competition, which is likely to push firms to cut costs and hold prices down."),
        ],
        [
        ("N", "Higher interest rates raise the cost of borrowing, so consumption and investment are likely to fall and AD shifts to the left. This removes demand-pull inflation quickly, but with lower output and higher unemployment."),
        ("E", "Supply-side policies take years to work, because training takes time to turn into productivity, and the cost is paid today. If inflation is high now, they are unlikely to bring it down quickly enough."),
        ("E", "They also depend on the policy working. If workers do not take up the training, or firms do not invest, productivity may not rise, and the cost is a wasted budget."),
        ],
        [
        ("E", "Supply-side policy is likely to be the best method over the long run, but not the best method for inflation that is high and caused by excess demand now. (Answer)"),
        ("E", "It lowers costs and shifts LRAS to the right, so it reduces inflationary pressure without cutting output and employment, whereas interest rates trade lower inflation for slower growth. (Because)"),
        ("E", "Unless the inflation is demand-pull with the economy at full capacity. Then the time lag means supply-side policy would arrive too late, and monetary policy is likely to be needed first, with supply-side policy used to stop inflation returning. (Unless)"),
        ("E", "The most significant factor is the cause of the inflation and how quickly it must be reduced."),
    ]],
    aim="10 to 12 / 12", score=8,
    split="Analysis and application about 6 / 8 (Level 3), evaluation about 2 / 4 (Level 1: comments, conclusion not justified)",
    earned=[("K", "Defines supply-side policy and gives education, deregulation and privatisation as examples."),
            ("N", "Developed chain for training: skills, productivity, falling unit costs, SRAS shifts right."),
            ("N", "Develops monetary policy as a comparison, with a full chain from interest rates to AD."),
            ("E", "Time lag, cost and failure of take-up are all sound evaluation points.")],
    missed=["\"The price level falls\" is not what the question asks. Inflation is the rate of change of prices. Supply-side policy slows the rise, and prices rarely fall.",
            "\"A long time\" is a claim without a chain: how long, why, and what difference it makes to inflation today.",
            "The first two sentences of the conclusion repeat the first two paragraphs word for word. Repeating earns nothing, because those points are already credited.",
            "\"Advantages and disadvantages of both\" is true of every policy. It does not choose, so it does not answer \"the extent to which ... the best\"."],
    absent=["No judgement. The essay never says which policy is better, or in what circumstances.",
            "No condition: the answer changes if the inflation is demand-pull or cost-push, or if it is high now or expected to persist.",
            "No most significant factor to justify the choice."],
    changes=[("The conclusion is rebuilt as Answer, Because, Unless, and the three parts each do a different job.", "A summary repeats. A conclusion decides, gives a reason and says when the decision would change. That is the difference between a vague and a justified conclusion."),
             ("\"Price level falls\" becomes \"price level rises more slowly\", and the analysis is about the rate of inflation.", "Accurate use of the question's own words secures the analysis marks and avoids an error that undermines the diagram."),
             ("The time lag is developed: years against the inflation that exists today.", "Evaluation that is tied to the question's \"best method\" carries more weight than a general disadvantage."),
             ("A single factor, the cause of the inflation and the time available, is named as the most significant.", "The top evaluation level wants a justified judgement. Naming the deciding factor is the clearest way to show one.")]))

# ---------------------------------------------------------------- 5. off topic (20)
ESSAYS.append(dict(
    id="e5", tab="Expenditure-switching (20)", title="Expenditure-switching policies and the current account",
    focus="Straying off topic.", focus_note="Good knowledge, but time goes on a different policy and on explaining the problem, not on the policies the question names.",
    cmd="Evaluate", marks=20,
    q="With the help of a diagram, evaluate the effectiveness of the use of expenditure-switching policies to reduce a current account deficit on the balance of payments.",
    src="9708/42 February/March 2025, Question 5. A Level essays are marked out of 14 for knowledge, application and analysis (AO1 + AO2) and 6 for evaluation (AO3).",
    student="""A current account deficit means the value of imports of goods and services is greater than exports. {1|It can be caused by a strong exchange rate, high incomes so people buy more imports, or poor quality exports. A deficit is a problem because the country has to borrow from abroad, so it builds up debt, and the exchange rate may fall as people sell the currency.}

One policy is to raise income tax so that people have less disposable income and spend less on imports. {2|This is expenditure-switching because it switches spending away from imports.} It reduces the deficit but {3|unemployment would increase and the economy would not grow, so the government would not meet its objectives}.

Another policy is a depreciation of the exchange rate. This makes exports cheaper abroad and imports more expensive at home, so the quantity of exports rises and the quantity of imports falls. If the Marshall-Lerner condition is met, which is that the sum of the price elasticities of demand for exports and imports is greater than one, the current account improves. In the short run the deficit may get worse first, because demand is inelastic, and then it improves over time. This is the J-curve.

A government could also use a tariff on imports. {4|A tariff raises the price of imports so demand falls.} Other countries may retaliate.

{5|Imported goods would be more expensive, which causes cost-push inflation and lowers the standard of living. Inflation can also make wages rise, which reduces the competitiveness of exports.} Overall, expenditure-switching policies are effective if they are done well but it depends.""",
    diag="A J-curve: the current account balance on the vertical axis (with the zero line marked) and time on the horizontal axis. Mark the time of the depreciation, the dip where the deficit gets worse, and the point where the balance rises above its starting level.",
    blocks=[[
        ("K", "Expenditure-switching policies change the relative price of imports and domestic goods so that spending moves from imports to domestic output, for example a depreciation, tariffs, quotas or subsidies for exporters."),
        ("K", "A current account deficit exists when the value of imports of goods and services, plus net income and transfers, is greater than the value of exports."),
        ("N", "A depreciation lowers the price of exports in foreign currency and raises the price of imports in the domestic currency."),
        ("N", "The quantity of exports demanded is likely to rise and the quantity of imports demanded is likely to fall."),
        ("N", "If the sum of the price elasticities of demand for exports and imports is greater than one (the Marshall-Lerner condition), export revenue rises by more than import spending, so the deficit narrows."),
        ("N", "In the short run demand is likely to be inelastic because contracts and habits are fixed, so import spending rises and the deficit may widen first. Over time elasticities rise and the balance improves, which is the J-curve."),
        ],
        {"dg": "jcurve", "cap": "The J-curve: after a depreciation the balance falls first (inelastic demand), then rises above the starting level once elasticities have risen and the Marshall-Lerner condition is met."},
        [
        ("N", "A tariff on imports raises their price in the home market, so quantity demanded of imports falls and some demand is likely to switch to domestic producers, whose output may rise."),
        ("A", "A tariff on imported cars, for example, could move buyers to home-made cars if these are close substitutes, but only if home producers can supply enough."),
        ],
        [
        ("E", "Retaliation is likely to cut the effect. If trading partners impose their own tariffs, exports fall and the gain is lost, and tariffs may break trade agreements."),
        ("E", "A depreciation raises the cost of imported fuel and materials, so it may cause cost-push inflation. If wages rise in response, the price advantage of the depreciation is lost."),
        ("E", "Effectiveness depends on elasticity. If the country mainly imports necessities or capital goods with no domestic substitutes, import demand is inelastic and switching will do little."),
        ("E", "Expenditure-reducing policy, such as higher taxes, is more certain to cut imports, but it lowers growth and raises unemployment. Switching avoids this, which is its advantage if it works."),
        ("E", "Overall, switching policies are likely to be moderately effective in the long run, if elasticities are high enough and domestic supply can respond, but not in the short run. The most significant factor is the elasticity of demand for imports and exports, together with the time allowed."),
    ]],
    aim="16 to 18 / 20", score=10,
    split="Knowledge, application and analysis about 7 / 14 (Level 2), evaluation about 3 / 6 (Level 1)",
    earned=[("K", "Defines a current account deficit and states the Marshall-Lerner condition correctly."),
            ("N", "Good chain for depreciation, with the J-curve and the reason for it."),
            ("A", "Tariffs and retaliation are real and relevant."),
            ("E", "Imported inflation and its effect on competitiveness is a genuine evaluative point.")],
    missed=["The causes and costs of a deficit are not what the question asks. None of this paragraph is about the effectiveness of the policies, so it earns no marks and costs time.",
            "Raising income tax is expenditure-reducing: it cuts total spending, including on domestic goods. Switching moves spending from imports to home goods without cutting total spending. This is the key distinction, and it is wrong here.",
            "Unemployment and growth belong to expenditure-reducing policy, which was not asked about. The student is evaluating the wrong policy.",
            "A tariff chain stops at one step. What happens to domestic producers, to home prices, and to the quantity of imports bought?",
            "Imported inflation is a good point, but it is a paragraph on its own. It is not linked back to a depreciation, so the examiner has to guess which policy is being evaluated."],
    absent=["The J-curve is described but the diagram is not drawn or labelled.",
            "The conclusion \"it depends\" does not say on what, and does not weigh switching against reducing policy.",
            "No time horizon: the answer is different in the short run and the long run."],
    changes=[("The opening paragraph on causes and costs is cut. The essay starts with the policy named in the question.", "Every sentence now earns marks for the question asked. The student has more time for the policies and the evaluation."),
             ("Expenditure-switching is defined first, and every policy used is one that switches spending.", "The correct term is the knowledge marks, and a policy chosen correctly keeps the chains on topic."),
             ("Expenditure-reducing policy appears once, as a contrast, in the evaluation.", "It is used to judge switching, which is on topic. As the main argument it was off topic."),
             ("The J-curve is drawn, labelled and used to support the short-run against long-run judgement.", "The question asks for a diagram. A diagram used in the argument earns more than one described but not drawn."),
             ("The final paragraph names the most significant factor, elasticity and time.", "A conclusion that says on what the answer depends and which factor matters most is a justified judgement.")]))

# ---------------------------------------------------------------- 6. it depends (20)
ESSAYS.append(dict(
    id="e6", tab="Takeovers (20)", title="Takeovers, prices and profits",
    focus="Evaluation that says \"it depends\" without saying on what.", focus_note="Many points are listed, but none is developed or tested against the statement.",
    cmd="Evaluate", marks=20,
    q="The growth of a firm using a takeover is desirable because it enables consumers to benefit from lower prices and the firm to gain additional profits. Evaluate this statement.",
    src="9708/41 May/June 2025, Question 3. A Level essays are marked out of 14 for knowledge, application and analysis (AO1 + AO2) and 6 for evaluation (AO3).",
    student="""A takeover is when one firm buys another firm. It is a type of external growth. It can be horizontal, vertical or conglomerate.

A takeover can lead to economies of scale. The firm is bigger so it can buy in bulk and get lower prices from suppliers. Average costs fall. {1|The firm could pass this on as lower prices to consumers} and also make higher profits because its costs are lower.

A takeover also reduces competition, so the firm has more market power. {2|It can raise prices and make more profit.}

However, a takeover may not always be desirable. {3|It depends on the firms involved. It depends on whether the firm has enough money. It depends on the market.} A takeover can also lead to {4|diseconomies of scale}. {5|The government may block it.}

{6|In conclusion, takeovers can be desirable but it depends on many factors, such as the size of the firm, the market and the government. So I think the statement is partly true.}""",
    diag=None,
    blocks=[[
        ("K", "A takeover is when one firm buys a controlling share in another firm. A horizontal takeover joins two firms at the same stage of production in the same market, so it also removes a competitor."),
        ("N", "The combined firm may gain economies of scale, such as bulk-buying, spreading fixed costs and sharing management, so long-run average cost is likely to fall."),
        ("N", "Lower costs allow a lower price, but they do not force one. The firm is likely to cut price only if rivals remain, or if a firm could enter the market, because it must then compete for customers."),
        ("N", "If the takeover removes a close rival, the firm's demand becomes less elastic and its market share rises. It may then raise the price while its costs fall, and consumers do not benefit."),
        ],
        [
        ("N", "Profit is revenue minus cost. Lower unit costs raise the profit on each unit, and market power can raise revenue, so profit is likely to rise if both effects happen."),
        ("E", "The price paid for the takeover is often a premium, and if it is financed by debt, interest costs reduce the profit. A firm that overpays may find that profit does not rise at all."),
        ("N", "Two organisations are hard to merge. Communication problems, clashing cultures and duplicated jobs may raise average cost (diseconomies of scale), so neither prices nor profits improve."),
        ],
        [
        ("E", "The statement needs both lower prices and higher profits. These happen together only if the cost saving is larger than the price cut, so the saving is shared. If the firm keeps all of it, profit rises and consumers do not benefit."),
        ("E", "A competition authority may block a takeover or set conditions, such as selling parts of the business, if it would leave consumers with few choices. That protects the consumer's side of the statement."),
        ("E", "Time also matters. In the short run, integration costs may raise costs, while the economies of scale may take years to come."),
        ("E", "Overall, a takeover is likely to be desirable to both consumers and the firm when it is horizontal, in a competitive market where rivals remain, and where the economies of scale are large. It is much less likely in a concentrated market such as airlines. The most significant factor is how much competition remains afterwards, because this decides whether cost savings are passed on."),
    ]],
    aim="16 to 18 / 20", score=9,
    split="Knowledge, application and analysis about 7 / 14 (Level 2), evaluation about 2 / 6 (Level 1)",
    earned=[("K", "Defines a takeover and names the three types."),
            ("N", "A valid chain for economies of scale: bulk buying, lower average cost."),
            ("N", "Sees that market power could allow higher prices, which is the main challenge to the statement."),
            ("E", "Names diseconomies of scale and government intervention as limits.")],
    missed=["The statement says consumers benefit from lower prices. The student assumes the saving is passed on, and never asks why the firm would do so.",
            "This directly contradicts the claim in point 1, and the student does not notice. The two points should be set against each other, with a condition that decides which happens.",
            "Three \"it depends\" sentences with no condition, no effect and no example. Depends on the firms in what way, and what difference does it make?",
            "Diseconomies of scale are named but not explained, so the examiner cannot see what causes them or what they do to the price or the profit.",
            "The government may block it, but what does that do to the statement? A competition authority protects consumers, which supports one side of the statement.",
            "The conclusion repeats \"depends on many factors\" and \"partly true\". It names no factor as most significant and does not say when the statement is true."],
    absent=["The two halves of the statement (lower prices, higher profits) are never tested separately.",
            "No example of a real takeover or industry.",
            "No point about timing or about the price paid for the takeover."],
    changes=[("The evaluation tests the two claims of the statement separately: lower prices, then higher profits.", "Evaluation aimed at the words of the question stays on topic and shows which part of the statement is weaker."),
             ("\"It depends\" is replaced by conditions: if rivals remain or entry is possible, then prices are likely to fall.", "A condition with a consequence is a developed evaluative point. A bare \"it depends\" is the lowest level of evaluation."),
             ("The contradiction between lower prices and higher prices is resolved by naming how much competition remains afterwards.", "Spotting that two points pull against each other, and saying what decides between them, is how an essay reaches the upper evaluation level."),
             ("Diseconomies of scale and the regulator are each explained and tied back to the statement.", "Each is now a link in a chain that ends on the question, instead of a single named factor."),
             ("The conclusion says when the statement is likely to be true and names the most significant factor.", "A justified judgement answers \"evaluate this statement\" instead of repeating that it depends.")]))


CSS = r'''
:root{
  --bg:#f5f3ee; --surface:#fff; --ink:#17212b; --muted:#566573; --line:#d9d4c7; --soft:#eef2f5;
  --accent:#2b5d7c; --accent-ink:#fff; --accent-soft:#e0ecf3;
  --good:#1d7a4c; --good-soft:#dff2e7; --bad:#b3372f; --bad-soft:#f9e2df; --warn:#a85d00; --warn-soft:#fbead2;
  --k:#1f5fa8; --a:#1d7a4c; --n:#7a3fa0; --e:#b25a00;
  --serif:"Iowan Old Style","Palatino Linotype",Palatino,Georgia,serif;
  --sans:-apple-system,BlinkMacSystemFont,"Segoe UI","Helvetica Neue",Arial,sans-serif;
}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){
  --bg:#12171c; --surface:#1b232b; --ink:#e8edf0; --muted:#9aa8b2; --line:#2e3a44; --soft:#202b34;
  --accent:#7fb6d6; --accent-ink:#0d1a23; --accent-soft:#1f3140;
  --good:#6ccb9b; --good-soft:#173a2a; --bad:#f0857d; --bad-soft:#3d1f1c; --warn:#f0b36a; --warn-soft:#3a2b14;
  --k:#7fb2ee; --a:#6ccb9b; --n:#c79be6; --e:#f0a95a; color-scheme:dark}}
:root[data-theme="dark"]{
  --bg:#12171c; --surface:#1b232b; --ink:#e8edf0; --muted:#9aa8b2; --line:#2e3a44; --soft:#202b34;
  --accent:#7fb6d6; --accent-ink:#0d1a23; --accent-soft:#1f3140;
  --good:#6ccb9b; --good-soft:#173a2a; --bad:#f0857d; --bad-soft:#3d1f1c; --warn:#f0b36a; --warn-soft:#3a2b14;
  --k:#7fb2ee; --a:#6ccb9b; --n:#c79be6; --e:#f0a95a; color-scheme:dark}
*{box-sizing:border-box}
html{scroll-padding-top:12px}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.6 var(--sans)}
.wrap{max-width:1320px;margin:0 auto;padding:22px 16px 90px}
h1,h2,h3,h4{font-family:var(--serif);line-height:1.18;margin:0;text-wrap:balance}
h1{font-size:clamp(1.7rem,5vw,2.5rem);letter-spacing:-.015em}
h2{font-size:1.45rem;margin:26px 0 10px}
h3{font-size:1.12rem;margin:18px 0 6px}
p{margin:0 0 .8em}
.eyebrow{font:700 .72rem var(--sans);letter-spacing:.12em;text-transform:uppercase;color:var(--accent);margin-bottom:6px}
.lead{color:var(--muted);font-size:1.08rem;max-width:72ch;margin-top:8px}
header.top{padding:6px 0 14px}
.tablist{display:flex;gap:4px;flex-wrap:wrap;margin:14px 0 18px;padding-bottom:10px;border-bottom:1px solid var(--line);position:sticky;top:0;background:var(--bg);z-index:5;padding-top:8px}
.tablist button{font:600 .9rem var(--sans);padding:8px 13px;border-radius:9px;border:1px solid var(--line);background:var(--surface);color:var(--muted);cursor:pointer}
.tablist button:hover{color:var(--ink)}
.tablist button[aria-selected="true"]{background:var(--accent);color:var(--accent-ink);border-color:var(--accent)}
.tablist button:focus-visible{outline:3px solid var(--accent);outline-offset:2px}
[role=tabpanel][hidden]{display:none}
.note{font-size:.88rem;color:var(--muted)}
.cmd{font:700 .72rem var(--sans);background:var(--warn-soft);color:var(--warn);padding:2px 8px;border-radius:99px;text-transform:uppercase;letter-spacing:.05em}
.mark{font:700 .72rem ui-monospace,"SF Mono",Menlo,Consolas,monospace;background:var(--accent-soft);color:var(--accent);padding:2px 8px;border-radius:99px}
.key{display:flex;gap:12px;flex-wrap:wrap;font-size:.82rem;margin:6px 0}
.key span{display:inline-flex;gap:5px;align-items:center}
.key i{width:12px;height:12px;border-radius:3px;display:inline-block}
.key .k i{background:var(--k)} .key .a i{background:var(--a)} .key .n i{background:var(--n)} .key .e i{background:var(--e)}
.qbox{background:var(--surface);border:1px solid var(--line);border-left:4px solid var(--accent);border-radius:0 10px 10px 0;padding:12px 16px;margin:10px 0 16px}
.qbox .qt{font-weight:600;margin:4px 0}
.focus{margin:0 0 6px;padding:8px 14px;background:var(--warn-soft);border-left:4px solid var(--warn);border-radius:0 8px 8px 0}
.focus b{color:var(--warn)} .focus span{color:var(--muted);font-size:.93rem}
.sbs{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:20px;align-items:start}
@media(max-width:900px){.sbs{grid-template-columns:1fr}}
.col h3{margin-top:4px}
.imp{border:1px solid var(--good);background:var(--surface);padding:12px 14px;border-radius:8px}
.imp b.h{display:block;font:700 .72rem var(--sans);letter-spacing:.06em;text-transform:uppercase;color:var(--good);margin-bottom:8px}
.chain-p{margin:0 0 18px}
.chain-p .st{display:flex;gap:8px;align-items:flex-start;border:1px solid var(--line);border-left-width:5px;border-radius:8px;padding:7px 10px;background:var(--bg);font-size:.95rem;line-height:1.5}
.chain-p .st.k{border-left-color:var(--k)} .chain-p .st.a{border-left-color:var(--a)} .chain-p .st.n{border-left-color:var(--n)} .chain-p .st.e{border-left-color:var(--e)}
.chain-p .no{flex:none;font:700 .72rem var(--sans);width:20px;height:20px;line-height:20px;text-align:center;border-radius:50%;background:var(--accent);color:var(--accent-ink);margin-top:2px}
.chain-p .tx{flex:1}
.chain-p .ty{flex:none;font:700 .62rem var(--sans);opacity:.7;margin-top:4px}
.chain-p .ar{text-align:center;color:var(--accent);font-weight:700;line-height:1.1;margin:1px 0}
.mk3{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:18px}
@media(max-width:900px){.mk3{grid-template-columns:1fr}}
.stu{border:1px dashed var(--line);background:var(--surface);padding:12px 16px;border-radius:8px}
.stu b.h{display:block;font:700 .72rem var(--sans);letter-spacing:.1em;text-transform:uppercase;color:var(--muted);margin-bottom:6px}
.stu p{margin:0 0 .8em}
.mkpanel{background:var(--surface);border:1px solid var(--line);border-radius:10px;padding:12px 16px}
.mkpanel .score{font:700 1.6rem var(--serif);margin:0}
.mkpanel h4{margin:14px 0 4px;font-size:.95rem}
.mkpanel ul,.mkpanel ol{margin:0;padding-left:20px;font-size:.92rem}
.mkpanel li{margin-bottom:5px}
.mkpanel .tg{font:700 .7rem var(--sans);padding:1px 6px;border-radius:99px;color:#fff;margin-right:4px}
.tg.K{background:var(--k)} .tg.A{background:var(--a)} .tg.N{background:var(--n)} .tg.E{background:var(--e)}
mark.hl{padding:1px 3px;border-radius:3px;color:inherit;background:var(--bad-soft);border-bottom:2px solid var(--bad)}
mark.hl[data-n]::after{content:attr(data-n);font:700 .64rem var(--sans);vertical-align:super;margin-left:2px;color:var(--bad)}
.diagbox{border:1px dashed var(--accent);background:var(--accent-soft);padding:10px 14px;border-radius:8px;margin:10px 0;font-size:.95rem}
table.tb{border-collapse:collapse;margin:10px 0;font-size:.95rem;width:100%}
table.tb th,table.tb td{border:1px solid var(--line);padding:7px 11px;text-align:left;vertical-align:top}
table.tb th{background:var(--soft)}
table.sum td:first-child{white-space:nowrap;font-weight:700}
.legend2{display:flex;gap:14px;flex-wrap:wrap;font-size:.85rem;margin:8px 0}
.legend2 i{display:inline-block;width:12px;height:12px;border-radius:3px;margin-right:5px;vertical-align:-1px}
.legend2 .miss i{background:var(--bad-soft);border-bottom:2px solid var(--bad)}
.dg{margin:14px 0;padding:10px;background:var(--surface);border:1px solid var(--line);border-radius:10px}
.dg svg{display:block;width:100%;height:auto}
.dg3{display:flex;flex-wrap:wrap;gap:8px}
.dg3 svg{flex:1 1 280px;min-width:0}
.dg figcaption{font-size:.88rem;color:var(--muted);margin-top:6px}
svg text{font-family:var(--sans);fill:var(--ink)}
svg .ax{stroke:var(--ink);stroke-width:2;fill:none}
svg .gr{stroke:var(--line);stroke-width:1;stroke-dasharray:3 4;fill:none}
svg .lbl{font-size:13px}
svg .sm{font-size:11.5px;fill:var(--muted)}
svg .bd{font-weight:700}
svg .c1{stroke:var(--accent);stroke-width:3.5;fill:none}
svg .c2{stroke:var(--bad);stroke-width:3.5;fill:none}
svg .c3{stroke:var(--good);stroke-width:3.5;fill:none}
svg .c4{stroke:var(--warn);stroke-width:3.5;fill:none}
svg .f1{fill:var(--accent);opacity:.18} svg .f2{fill:var(--bad);opacity:.22} svg .f3{fill:var(--good);opacity:.22} svg .f4{fill:var(--warn);opacity:.22}
svg .t1{fill:var(--accent)} svg .t2{fill:var(--bad)} svg .t3{fill:var(--good)} svg .t4{fill:var(--warn)}
svg .dot1{fill:var(--accent)} svg .dot2{fill:var(--bad)} svg .dot3{fill:var(--good)} svg .dot4{fill:var(--warn)}
@media (max-width:640px){.tablist{position:static}}
@media print{.tablist{display:none}[role=tabpanel][hidden]{display:block}}
@media (prefers-reduced-motion:reduce){*{transition:none!important;animation:none!important}}
/* keep within a phone screen */
@media(max-width:520px){table.tb.sum{display:block;overflow-x:auto}}
'''

JS = r'''
const $ = (s, e = document) => e.querySelector(s), $$ = (s, e = document) => [...e.querySelectorAll(s)];
function initTabs() {
  const list = $(".tablist"), tabs = $$("[role=tab]", list), panels = tabs.map((t) => $("#" + t.dataset.p));
  const show = (i, focus) => {
    tabs.forEach((t, k) => { t.setAttribute("aria-selected", k === i); t.tabIndex = k === i ? 0 : -1; panels[k].hidden = k !== i; });
    if (focus) tabs[i].focus();
    try { history.replaceState(null, "", "#" + tabs[i].dataset.p); } catch (e) {}
  };
  tabs.forEach((t, i) => {
    t.addEventListener("click", () => { show(i); window.scrollTo(0, 0); });
    t.addEventListener("keydown", (e) => {
      if (e.key === "ArrowRight") { e.preventDefault(); show((i + 1) % tabs.length, true); }
      if (e.key === "ArrowLeft") { e.preventDefault(); show((i + tabs.length - 1) % tabs.length, true); }
    });
  });
  const start = tabs.findIndex((t) => "#" + t.dataset.p === location.hash);
  show(start < 0 ? 0 : start);
}
const at = (o) => Object.entries(o || {}).map(([k, v]) => ` ${k}="${v}"`).join("");
const SV = {
  line: (x1, y1, x2, y2, c = "ax", o) => `<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" class="${c}"${at(o)}/>`,
  text: (x, y, t, c = "lbl", o) => `<text x="${x}" y="${y}" class="${c}"${at(o)}>${t}</text>`,
  circle: (x, y, r, c = "dot1", o) => `<circle cx="${x}" cy="${y}" r="${r}" class="${c}"${at(o)}/>`,
  rect: (x, y, w, h, c = "f1", o) => `<rect x="${x}" y="${y}" width="${Math.max(0, w)}" height="${Math.max(0, h)}" class="${c}"${at(o)}/>`,
  path: (d, c = "c1", o) => `<path d="${d}" class="${c}"${at(o)}/>`,
};
const ptsPath = (pts) => pts.map((p, i) => (i ? "L" : "M") + p[0].toFixed(1) + " " + p[1].toFixed(1)).join(" ");

/* Axes-and-curves helper: Plot({xmax,ymax,xl,yl}) returns mapping and drawing functions that build SVG strings. */
function Plot(o) {
  const W = o.W || 640, H = o.H || 360, l = o.l || 66, r = o.r || 36, t = o.t || 26, b = o.b || 50;
  const X = (x) => l + (x / o.xmax) * (W - l - r), Y = (y) => H - b - (y / o.ymax) * (H - t - b);
  const P = { W, H, X, Y };
  P.axes = () => SV.line(X(0), Y(o.ymax), X(0), Y(0)) + SV.line(X(0), Y(0), X(o.xmax), Y(0))
    + SV.text(X(0) + 8, t - 6, o.yl || "Price (£)", "sm") + SV.text(X(o.xmax), Y(0) + 34, o.xl || "Quantity", "sm", { "text-anchor": "end" });
  P.curve = (f, cls = "c1", x0 = 0, x1 = o.xmax, extra) => {
    const pts = [];
    for (let i = 0; i <= 80; i++) { const x = x0 + (x1 - x0) * i / 80, y = f(x); if (isFinite(y) && y >= -0.001 && y <= o.ymax) pts.push([X(x), Y(y)]); }
    return pts.length > 1 ? SV.path(ptsPath(pts), cls, extra) : "";
  };
  P.seg = (xa, ya, xb, yb, cls = "c1", extra) => SV.line(X(xa), Y(ya), X(xb), Y(yb), cls, extra);
  P.label = (x, y, txt, cls = "lbl bd t1", anchor = "start") => SV.text(X(x) + 4, Y(y) + 4, txt, cls, { "text-anchor": anchor });
  P.dot = (x, y, cls = "dot1", r = 6) => SV.circle(X(x), Y(y), r, cls);
  P.tx = (x, txt, cls = "sm") => SV.text(X(x), Y(0) + 18, txt, cls, { "text-anchor": "middle" });
  P.ty = (y, txt, cls = "sm") => SV.text(X(0) - 8, Y(y) + 4, txt, cls, { "text-anchor": "end" });
  P.rect = (xa, ya, xb, yb, cls = "f1") => SV.rect(X(xa), Y(yb), X(xb) - X(xa), Y(ya) - Y(yb), cls);
  return P;
}
const svgWrap = (P, inner) => `<svg viewBox="0 0 ${P.W} ${P.H}" role="img">${inner}</svg>`;
const solve = (f, g, a, b) => { for (let i = 0; i < 60; i++) { const m = (a + b) / 2; if ((f(a) - g(a)) * (f(m) - g(m)) <= 0) b = m; else a = m; } return (a + b) / 2; };

/* Indirect tax: D = 22 - 0.2Q, S = 4 + 0.1Q, tax 3 per unit. P1 = 10 at Q1 = 60; P2 = 12 at Q2 = 50; producer keeps 9. */
function tax(el) {
  const P = Plot({ xmax: 100, ymax: 26, xl: "Quantity", yl: "Price (£)" });
  const D = (q) => 22 - 0.2 * q, S = (q) => 4 + 0.1 * q, St = (q) => 7 + 0.1 * q;
  let s = P.axes();
  s += P.rect(0, 10, 50, 12, "f2") + P.rect(0, 9, 50, 10, "f3");
  s += P.curve(D, "c1", 0, 100) + P.label(98, D(98) + 1.6, "D", "lbl bd t1", "end");
  s += P.curve(S, "c3", 0, 100) + P.label(98, S(98) - 2, "S", "lbl bd t3", "end");
  s += P.curve(St, "c4", 0, 100) + P.label(98, St(98) + 1.2, "S + tax", "lbl bd t4", "end");
  s += P.seg(60, 0, 60, 10, "gr") + P.seg(0, 10, 60, 10, "gr") + P.seg(50, 0, 50, 12, "gr") + P.seg(0, 12, 50, 12, "gr") + P.seg(0, 9, 50, 9, "gr");
  s += P.dot(60, 10, "dot3", 5) + P.dot(50, 12, "dot4", 6) + P.dot(50, 9, "dot3", 4);
  s += P.ty(12, "P₂") + P.ty(10, "P₁") + P.ty(9, "Pp") + P.tx(60, "Q₁") + P.tx(50, "Q₂");
  s += SV.text(P.X(4), P.Y(12) - 6, "Consumer's share (P₁ to P₂)", "sm bd t2") + SV.text(P.X(4), P.Y(9) + 15, "Producer's share (Pp to P₁)", "sm bd t3");
  el.innerHTML = svgWrap(P, s);
}

/* AD/AS: SRAS(Y) = 5 + 6 (Y/100)^4. Two equal shifts of AD, one in the flat part, one near full capacity. */
function adas(el) {
  const S = (y) => 5 + 6 * Math.pow(y / 100, 4);
  const panel = (a0, a1, title) => {
    const P = Plot({ xmax: 140, ymax: 22, xl: "Real GDP (Y)", yl: "Price level", W: 420, H: 340, l: 54, r: 20 });
    const A = (c) => (y) => c - 0.2 * y;
    const y0 = solve(A(a0), S, 1, 139), y1 = solve(A(a1), S, 1, 139), p0 = S(y0), p1 = S(y1);
    let s = P.axes() + SV.text(P.X(0) + 110, 24, title, "lbl bd");
    s += P.curve(S, "c3", 0, 140) + P.label(138, 20.8, "SRAS", "lbl bd t3", "end");
    s += P.curve(A(a0), "c1", 0, 100) + P.label(Math.max(2, (a0 - 20) / 0.2), A(a0)(Math.max(2, (a0 - 20) / 0.2)) - 1.2, "AD₁", "lbl bd t1", "start");
    s += P.curve(A(a1), "c2", 0, 140) + P.label(Math.max(4, (a1 - 20) / 0.2), A(a1)(Math.max(4, (a1 - 20) / 0.2)) + 0.8, "AD₂", "lbl bd t2", "start");
    s += P.seg(y0, 0, y0, p0, "gr") + P.seg(0, p0, y0, p0, "gr") + P.seg(y1, 0, y1, p1, "gr") + P.seg(0, p1, y1, p1, "gr");
    s += P.dot(y0, p0, "dot1", 5) + P.dot(y1, p1, "dot2", 5);
    s += P.ty(p0, "P₁") + P.ty(p1, "P₂") + P.tx(y0, "Y₁") + P.tx(y1, "Y₂");
    return `<svg viewBox="0 0 420 340" role="img">${s}</svg>`;
  };
  el.classList.add("dg3");
  el.innerHTML = panel(13, 21, "Spare capacity") + panel(30, 34, "Near full capacity");
}

/* J-curve: balance b(t) = -10 - 6 (t/1.2) e^(1 - t/1.2) + 12 (1 - e^(-t/4)); plotted with the zero line at 16. */
function jcurve(el) {
  const P = Plot({ xmax: 10, ymax: 24, xl: "Time after depreciation", yl: "Current account balance" });
  const b = (t) => -10 - 6 * (t / 1.2) * Math.exp(1 - t / 1.2) + 12 * (1 - Math.exp(-t / 4)), Z = 16;
  let s = P.axes() + P.seg(0, Z, 10, Z, "gr");
  s += SV.text(P.X(0) - 8, P.Y(Z) + 4, "0", "sm", { "text-anchor": "end" }) + SV.text(P.X(0) - 8, P.Y(Z - 10) + 4, "−10", "sm", { "text-anchor": "end" });
  s += P.curve((t) => b(t) + Z, "c1", 0, 10) + P.dot(0, Z - 10, "dot2", 6);
  s += SV.text(P.X(0.25), P.Y(Z - 10) + 24, "Depreciation", "sm bd t2");
  s += P.dot(1.2, b(1.2) + Z, "dot2", 5) + SV.text(P.X(1.5), P.Y(b(1.2) + Z) + 20, "Deficit widens first", "sm bd t2");
  s += SV.text(P.X(6.4), P.Y(b(8) + Z) - 16, "Balance improves as elasticities rise", "sm bd t3");
  el.innerHTML = svgWrap(P, s);
}

const DG = { tax, adas, jcurve };
$$("[data-dg]").forEach((el) => DG[el.dataset.dg](el));
initTabs();
'''


def main():
    tabs = "\n".join(f'  <button role="tab" data-p="{e["id"]}">{esc(e["tab"])}</button>' for e in ESSAYS)
    rows = "".join(f'<tr><td>{esc(e["tab"])}</td><td>{esc(e["focus"])}</td><td>{e["score"]} / {e["marks"]}</td></tr>' for e in ESSAYS)
    body = "\n".join(essay(e) for e in ESSAYS)
    page = f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Marked Essays and Improvements: CIE A-Level Economics</title>
<style>{CSS}</style></head>
<body>
<div class="wrap">
<header class="top">
  <div class="eyebrow">CIE A-Level Economics · 9708 · Exam preparation</div>
  <h1>Marked Essays and Improvements</h1>
  <p class="lead">Six essays on real 9708 questions, with answers written to show the weaknesses examiners report most often. For each one: the question, the student answer beside an improved version broken into its chain of steps, then the marking and why each change earns more. Every essay fixes a different problem.</p>
  <div class="legend2"><span class="miss"><i></i>Mark missed in the student answer (the number matches the marking below)</span></div>
  <div class="key"><span class="k"><i></i>Knowledge (K)</span><span class="a"><i></i>Application (A)</span><span class="n"><i></i>Analysis (N)</span><span class="e"><i></i>Evaluation (E)</span><span class="note">(step colours in the improved versions)</span></div>
  <p class="note">The questions are from past 9708 papers. The student answers are fictional. Marks are estimates against the Cambridge level descriptors and are not official: knowledge, application and analysis (AO1 and AO2) together, then evaluation (AO3). The 8-mark parts split about 3, 3 and 2, the 12-mark parts 8 and 4, and the 20-mark essays 14 and 6.</p>
  <table class="tb sum"><tr><th>Essay</th><th>What the improvement fixes</th><th>Student mark</th></tr>{rows}</table>
</header>

<nav class="tablist" role="tablist" aria-label="Essays">
{tabs}
</nav>
{body}
</div>
<script>{JS}</script>
</body></html>
'''
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    open(OUT, "w").write(page)
    print("wrote", os.path.normpath(OUT), len(page))


# ---------------------------------------------------------------- free sampler
# One worked example of each kind of exam help, open to everyone, with previews of the Full-tier exam pages.
SAMPLER = os.path.join(os.path.dirname(__file__), "..", "..", "artifacts_src", "exam-technique-sampler", "index.html")

SAMPLE_Q = {"src": "S24/42 Q5", "text": None,
            "trap": "There is no limit word. The focus is the likely impact on the standard of living, which has a material side (income, goods) and a non-material side (health, education, working conditions), and 'likely' asks for a qualified judgement. The context is a low-income country only. No diagram is demanded.",
            "c": [["Evaluate", "cmd"], [" ", None], ["the likely impact of", "foc"], [" ", None], ["globalisation", "con"], [" on ", None],
                  ["a low-income country's", "ctx"], [" ", None], ["standard of living.", "foc"], [" ", None], ["[20]", "mrk"]]}

LOCKED = [
    ("1 · Understanding the exam", [
        ("a-level-paper4-essay", "Paper 4: The 20-Mark Essay", "How the 14 and 6 marks are earned, fifteen real questions to tag in five types, paragraphs at each level, four full model essays and 76 past questions with planning prompts."),
        ("a-level-paper4-data-response", "Paper 4 Section A: Data Response", "How each part is marked, using the data, and three full reworded questions."),
        ("a-level-paper3-mcq-technique", "Paper 3 Multiple Choice", "A four-step method, seven question types and twelve past questions by type."),
        ("a-level-ao-guide", "AO1, AO2 and AO3: What Each Mark Rewards", "What knowledge, analysis and evaluation look like in a sentence, with a tagging task."),
        ("a-level-ao3-evaluation", "AO3 Evaluation: How the 6 Marks Are Earned", "The evaluation table explained, the levers, Condition-If-Then, and how to write a judgement."),
    ]),
    ("2 · Skills clinic", [
        ("a-level-econ-skills-clinic", "Exam Skills Clinic: Eight Fixes", "The eight mistakes examiners report most, each with weak, secure and top answers and practice."),
    ]),
    ("3 · Marking and feedback", [
        ("a-level-marked-essays", "Marked Essays and Improvements", "Six essays on real 9708 questions (8, 12 and 20 marks), each marked, each with an improved version that fixes a different weakness."),
        ("paper4-worked-essays-9-1", "Two Paper 4 Essays on 9.1, Marked in Depth", "A 13-mark and a 20-mark essay with plans, diagrams and where every mark comes from."),
    ]),
]

SAMPLER_CSS = r'''
.tg-learn{list-style:none;padding:0;margin:0 0 12px}
.tg-learn li{border:1px solid var(--line);border-left:5px solid var(--rc);border-radius:0 10px 10px 0;background:var(--surface);padding:9px 14px;margin-bottom:8px}
.tg-learn li b{color:var(--rc)}
.r-cmd{--rc:#1f5fa8}.r-con{--rc:#7a3fa0}.r-mrk{--rc:#5b6470}.r-lim{--rc:#b3372f}.r-stk{--rc:#0f7b7b}.r-foc{--rc:#b25a00}.r-ctx{--rc:#1d7a4c}
.tg-box{background:var(--surface);border:1px solid var(--line);border-radius:12px;padding:14px 16px}
.tg-tools{display:flex;gap:6px;flex-wrap:wrap;margin:8px 0}
.tg-tools button{font:700 .82rem var(--sans);padding:6px 11px;border-radius:8px;border:2px solid var(--line);background:var(--surface);color:var(--ink);cursor:pointer}
.tg-tools button.on{color:#fff;border-color:transparent;background:var(--rc)}
.tg-def{font-size:.9rem;color:var(--muted);margin:0 0 8px} .tg-def b{color:var(--rc)}
.tg-q{padding:14px 16px;border:1px solid var(--line);border-radius:12px;background:var(--bg);line-height:2.1;font-size:1.02rem}
.tg-q .ch{cursor:pointer;border-radius:6px;padding:2px 3px;border-bottom:2px dotted var(--line)}
.tg-q .ch[data-r]{color:#fff;border-bottom-color:transparent;background:var(--rc)}
.tg-q .ch.no{opacity:.55;text-decoration:line-through}
.tg-q .ch.miss{outline:2px dashed var(--bad);color:var(--ink);background:var(--bad-soft)}
.mk-b{display:inline-block;font:800 .78rem/20px var(--sans);width:20px;height:20px;text-align:center;border-radius:50%;color:#fff;margin:0 3px;vertical-align:1px}
.mk-b.ok{background:var(--good)} .mk-b.no{background:var(--bad)}
.tg-q .fix{display:inline-block;font:700 .74rem/1.3 var(--sans);padding:2px 7px;margin:0 4px 0 2px;border-radius:99px;color:var(--bad);background:var(--bad-soft);border:1.5px solid var(--bad);vertical-align:1px;white-space:nowrap}
.tg-q .fix i{display:inline-block;width:9px;height:9px;border-radius:2px;background:var(--rc);margin-right:4px}
.b{font:700 .9rem var(--sans);padding:8px 14px;border-radius:9px;border:1px solid var(--line);background:var(--surface);color:var(--ink);cursor:pointer}
.b.pri{background:var(--accent);color:var(--accent-ink);border-color:var(--accent)}
.lk{display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:12px}
.lk a{display:block;text-decoration:none;color:inherit;background:var(--surface);border:1px solid var(--line);border-radius:12px;padding:12px 16px}
.lk a:hover{border-color:var(--accent)}
.lk b{display:block;color:var(--accent);margin-bottom:4px} .lk span{font-size:.92rem;color:var(--muted)}
.lk .lock{float:right;font:700 .7rem var(--sans);color:var(--warn);background:var(--warn-soft);padding:2px 8px;border-radius:99px}
.lk-h{margin:18px 0 8px;font-size:1.05rem}
.cta{margin:16px 0;padding:14px 18px;border-radius:12px;background:var(--accent-soft);border:1px solid var(--accent)}
'''

SAMPLER_JS = r'''
(function () {
  const R = { cmd: "Command term", con: "Concept", mrk: "Marks", lim: "Limit word", stk: "Stakeholders", foc: "Focus of analysis", ctx: "Context" };
  const D = { cmd: "the verb that sets the job, with any instruction attached such as \"with the help of a diagram\".", con: "the economics being examined: a policy, a market, a concept.", mrk: "the number in brackets. It sets how deep the answer goes and which levels table is used.", lim: "a word that makes the claim absolute or comparative: always, only, all, most, best, equally, automatically, alone. Test it.", stk: "who is affected: consumers, producers, workers, firms, the government, society.", foc: "what to analyse about the concept: the likely impact of, the consequences of, whether or not, the effectiveness of, the extent to which.", ctx: "the setting: market structure, type of economy, time period, economic conditions." };
  const q = window.SAMPLE_Q, el = document.getElementById("tgQ");
  let tool = "cmd", tags = {};
  const draw = () => {
    el.innerHTML = `<p class="note" style="margin:0">${q.src}</p>
      <div class="tg-tools">${Object.keys(R).map((k) => `<button class="r-${k}${k === tool ? " on" : ""}" data-t="${k}">${R[k]}</button>`).join("")}</div>
      <p class="tg-def r-${tool}"><b>${R[tool]}:</b> ${D[tool]}</p>
      <div class="tg-q">${q.c.map((c, i) => `<span class="ch${tags[i] ? " r-" + tags[i] : ""}" ${tags[i] ? `data-r="${tags[i]}"` : ""} data-i="${i}" tabindex="0" role="button">${c[0]}</span>`).join("")}</div>
      <div class="row" style="margin-top:10px;display:flex;gap:8px"><button class="b pri" data-a="ck">Check</button><button class="b" data-a="rs">Reset</button></div><div class="tg-note" aria-live="polite" style="margin-top:8px"></div>`;
    el.querySelectorAll("[data-t]").forEach((b) => (b.onclick = () => { tool = b.dataset.t; draw(); }));
    el.querySelectorAll(".ch").forEach((s) => { const f = () => { const i = +s.dataset.i; tags[i] === tool ? delete tags[i] : (tags[i] = tool); draw(); }; s.onclick = f; s.onkeydown = (e) => (e.key === "Enter" || e.key === " ") && (e.preventDefault(), f()); });
    el.querySelector("[data-a=rs]").onclick = () => { tags = {}; draw(); };
    el.querySelector("[data-a=ck]").onclick = () => {
      let ok = 0, no = 0, miss = 0;
      el.querySelectorAll(".tg-q .mk-b, .tg-q .fix").forEach((x) => x.remove());
      el.querySelectorAll(".ch").forEach((s) => { const i = +s.dataset.i, e = q.c[i][1], g = tags[i]; s.classList.remove("ok", "no", "miss");
        const fix = (lead) => s.insertAdjacentHTML("afterend", `<span class="fix${e ? " r-" + e : ""}">${e ? "<i></i>" : ""}${lead} ${e ? R[e] : "no tag"}</span>`);
        if (g && g === e) { s.classList.add("ok"); s.insertAdjacentHTML("beforebegin", '<span class="mk-b ok" aria-label="correct">✓</span>'); ok++; }
        else if (g) { s.classList.add("no"); s.insertAdjacentHTML("beforebegin", '<span class="mk-b no" aria-label="wrong">✗</span>'); fix("should be:"); no++; }
        else if (e) { s.classList.add("miss"); fix("missed:"); miss++; } });
      el.querySelector(".tg-note").innerHTML = `<b>${ok} correct, ${no} wrong, ${miss} missed.</b> <span class="note"><b>The trap:</b> ${q.trap}</span>`;
    };
  };
  draw();
})();
'''


def sampler(c):
    """One free sampler page: decode a real question, one marked answer with an improved version, previews of the Full pages."""
    learn = "".join(f'<li class="r-{k}"><b>{t}.</b> {d}</li>' for k, t, d in c["learn"])
    # The previews follow the exam section's three chapters.
    cards = "".join(f'<h3 class="lk-h">{g}</h3><div class="lk">' + "".join(
        f'<a href="../{s}/"><span class="lock">Full plan</span><b>{esc(t)}</b><span>{esc(d)}</span></a>' for s, t, d in items) + "</div>"
        for g, items in c["locked"])
    out = os.path.join(os.path.dirname(__file__), "..", "..", "artifacts_src", c["slug"], "index.html")
    page = f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{c["title"]}</title>
<style>{CSS}{SAMPLER_CSS}</style></head>
<body>
<div class="wrap">
<header class="top">
  <div class="eyebrow">{c["eyebrow"]}</div>
  <h1>Exam Technique Sampler</h1>
  <p class="lead">{c["lead"]}</p>
  <p class="note">{c["note"]}</p>
</header>

<nav class="tablist" role="tablist" aria-label="Sampler">
  <button role="tab" data-p="read">1 · Read the question</button>
  <button role="tab" data-p="essay">2 · {c["essay_tab"]}</button>
  <button role="tab" data-p="full">3 · The full exam section</button>
</nav>

<section id="read" role="tabpanel" hidden>
  <h2>The seven things to find in every question</h2>
  <p>{c["learn_intro"]}</p>
  <ul class="tg-learn">{learn}</ul>
  <h2>Try it: tag a real question</h2>
  <p>Choose a tag, then click the parts of the question it applies to. Press Check to see what you found and what you missed.</p>
  <div class="tg-box"><div id="tgQ"></div></div>
  <p class="note">{c["more_tagging"]}</p>
</section>
{essay(dict(c["essay"], id="essay"))}
<section id="full" role="tabpanel" hidden>
  <h2>What the full exam section contains</h2>
  <p>{c["full_intro"]}</p>
  {cards}
  <div class="cta"><b>Full plan.</b> All the exam pages above, plus topic tests and the practice and exam-question tabs in every lesson. <a href="../../pricing/">See plans and prices</a>.</div>
</section>
</div>
<script>window.SAMPLE_Q = {json.dumps(c["q"])};
{JS}
{SAMPLER_JS}</script>
</body></html>
'''
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, "w").write(page)
    print("wrote", os.path.normpath(out), len(page))


A_LEVEL = dict(
    slug="exam-technique-sampler", title="Exam Technique Sampler: CIE A-Level Economics",
    eyebrow="CIE A-Level Economics · 9708 · Free sample",
    lead="A free taste of the exam section: one question to decode, and one 20-mark essay marked against the Cambridge levels, with an improved version that shows exactly what earns the extra marks. The full section has much more of each.",
    note="The question and essay title are from past 9708 papers. The student answer is fictional, and its mark is an estimate against the level descriptors, not an official mark.",
    essay_tab="A marked essay",
    learn_intro="Most lost marks start before the first sentence is written. Every Paper 4 question contains some of these seven things, and each one changes what the essay has to do.",
    learn=[("cmd", "Command term", "The verb that sets the job (evaluate, assess, discuss), with any instruction attached, such as \"with the help of a diagram\", which is a marked requirement."),
           ("con", "Concept", "The economics being examined: a policy, a market, an idea from the syllabus."),
           ("mrk", "Marks", "The number in brackets. [20] means 14 marks for knowledge, application and analysis and 6 for evaluation."),
           ("lim", "Limit word", "A word that makes the claim absolute or comparative: always, only, all, most, best, equally. Plan how you will test it."),
           ("stk", "Stakeholders", "Who is affected: consumers, producers, workers, firms, the government. Each needs its own analysis."),
           ("foc", "Focus of analysis", "What to analyse about the concept: the likely impact of, the consequences of, whether or not, the effectiveness of."),
           ("ctx", "Context", "The setting: market structure, type of economy, time period, economic conditions. Use it in every paragraph.")],
    more_tagging="The full 20-mark essay guide has fifteen questions to tag, grouped into five question types, each with its own trap.",
    q=SAMPLE_Q, essay=next(e for e in ESSAYS if e["id"] == "e6"),
    full_intro="Everything below is part of the Full plan for A-Level Economics. Each page uses real 9708 questions, and the marking follows the published level descriptors.",
    locked=LOCKED)

IG_ESSAY = dict(
    id="ig", tab="", title="Inflation and a country's firms",
    focus="One side developed, the other a list.", focus_note="The 'harm' side has a real chain; the 'not harm' side is two bare statements, so the answer cannot reach Level 3.",
    cmd="Discuss", marks=8,
    q="Discuss whether or not inflation will harm a country's firms.",
    src="0455/22 February/March 2025, Question 4(d). Marked by levels: Level 3 (6–8) is a reasoned discussion in which both sides are considered and developed, Level 2 (3–5) may lack depth or be one-sided, Level 1 (1–2) is a simple attempt using terms.",
    student="""Inflation is when prices go up. {1|Inflation is bad for firms because everything costs more.} Firms have to pay more for raw materials like oil and steel, so their costs of production rise. If they raise their prices, consumers may buy less of their products and their profits may fall. Workers may also ask for higher wages because their cost of living has risen, and if firms pay this their costs rise again.

Firms also have to change their prices often, {2|which is annoying}. Firms that export {3|will lose out to other countries}.

However, inflation might not harm firms. {4|Firms can sell at higher prices and make more money. They also pay back loans more easily.}

{5|In conclusion, inflation is bad for firms.}""",
    diag=None,
    blocks=[[
        ("K", "Inflation is a sustained rise in the general price level."),
        ("N", "If it is cost-push inflation, the prices of raw materials, fuel and components rise, so firms' costs of production increase."),
        ("N", "Firms that pass the higher costs on in their prices may see quantity demanded fall, especially if demand for their product is price elastic, so sales and profits could fall."),
        ("N", "Workers whose real wages are falling may press for pay rises, possibly through industrial action, which raises costs again and may disrupt output."),
        ("N", "If the country's inflation rate is higher than its trading partners', its exports become less internationally competitive, so export sales could fall."),
        ("N", "Changing price lists has menu costs, and uncertain future prices make it harder for firms to plan and invest."),
        ],
        [
        ("N", "However, if the inflation is demand-pull, it comes from rising spending, so firms' sales may be rising too, and revenue could rise faster than costs, raising profits."),
        ("N", "Firms that have borrowed gain, because inflation reduces the real value of their debts and the real burden of repaying them."),
        ("N", "If the country's inflation rate is lower than in rival countries, its products become relatively cheaper abroad, so exporters could become more internationally competitive."),
        ("E", "Low and stable inflation, such as about 2%, is also easier to predict, so firms can plan for it and are less likely to be harmed."),
        ],
        [
        ("E", "Whether inflation harms a country's firms therefore depends mainly on its cause and its rate. High, unstable or cost-push inflation is likely to harm most firms, especially exporters and firms with price-elastic demand, while low, stable, demand-pull inflation may even help firms that can raise prices and have debts."),
    ]],
    aim="7 to 8 / 8 (Level 3)", score=4,
    split="Level 2 (3–5): the analysis of harm is developed, but the other side is two bare statements, so the discussion is one-sided",
    earned=[("K", "Knows that inflation raises firms' costs and that higher wage demands follow a higher cost of living."),
            ("N", "A developed chain on the harm side: raw material prices, costs of production, higher prices, lower sales and profits."),
            ("N", "Sees a wage-price link: workers ask for more, so costs rise again."),
            ("E", "Recognises there is another side, which is what lifts the answer out of Level 1.")],
    missed=["\"Prices go up\" and \"everything costs more\" are not the definition. Inflation is a sustained rise in the general price level.",
            "This is menu costs, named in the mark scheme. \"Annoying\" earns nothing; the term and its effect on costs do.",
            "\"Lose out\" needs the condition and the chain: if inflation is higher than in rival countries, exports become less internationally competitive, so export sales fall.",
            "Two good ideas with no development. Why would sales rise (demand-pull)? Why are loans easier to repay (the real value of debt falls)? Without the steps, this side cannot be credited as developed.",
            "The conclusion ignores the other side it has just raised and gives no reason. It does not say when inflation would or would not harm firms."],
    absent=["No distinction between cost-push and demand-pull inflation, which is what decides the answer.",
            "Nothing on how high or how stable the inflation is.",
            "No comparison with inflation in other countries."],
    changes=[("The 'not harm' side gets three developed reasons: demand-pull sales, the real value of debt, and lower inflation than rivals.", "Level 3 needs both sides considered and developed. Bare statements on one side hold the answer in Level 2."),
             ("Everyday phrases become terms: general price level, cost-push, menu costs, internationally competitive, real value of debts.", "The descriptor rewards accurate use of economic terminology, and these are the words in the mark scheme."),
             ("Export competitiveness depends on inflation compared with trading partners, used on both sides.", "A condition that can push the answer either way is exactly the thoughtful evaluation Level 3 describes."),
             ("The ending says what the answer depends on (cause and rate) and which firms are most affected.", "A reasoned ending answers 'whether or not' instead of repeating one side.")])

IG_LOCKED = [
    ("1 · Understanding the exam", [
        ("ig-econ-paper2-guide", "Paper 2: Structured Questions", "The 80-mark paper from 2027: Section A and B, how each part is marked, levels of response and timing."),
        ("ig-econ-paper1-guide", "Paper 1: Multiple Choice", "The 40-question paper: method, common traps and timed practice."),
        ("ig-ao1-knowledge", "AO1 Knowledge and Understanding", "Definitions, formulas and terminology: what AO1 tests and the command words that signal it."),
        ("ig-ao2-analysis", "AO2 Analysis: Chains of Reasoning and Context", "Building developed chains for Explain and Analyse questions, applied to data, context and diagrams."),
        ("ig-ao3-evaluation", "AO3 Evaluation: Long-Answer Technique", "The levels table decoded, five question stems, eight evaluation levers, 144 past questions sorted and three model answers."),
    ]),
    ("2 · Skills clinic", [
        ("ig-econ-skills-clinic", "Exam Skills Clinic: Eight Fixes", "The eight mistakes that cost most marks, with weak, secure and top answers and practice."),
        ("ig-fiscal-evaluation", "Fiscal Policy: Evaluation Technique", "Seven fiscal policy levers, ten past questions and four colour-coded model answers."),
    ]),
    ("3 · Marking and feedback", [
        ("ig-econ-exam-bank", "Exam Questions by Topic", "Every exam-style question from the lessons, grouped by syllabus topic, with mark scheme points."),
    ]),
]

IGCSE = dict(
    slug="ig-exam-technique-sampler", title="Exam Technique Sampler: Cambridge IGCSE Economics",
    eyebrow="Cambridge IGCSE Economics · 0455 · Free sample",
    lead="A free taste of the exam section: one question to decode, and one 8-mark Discuss answer marked against the Cambridge levels, with an improved version that shows exactly what earns the extra marks. The full section has much more of each.",
    note="Both questions are from past 0455 papers. The student answer is fictional, and its mark is an estimate against the level descriptors, not an official mark.",
    essay_tab="A marked answer",
    learn_intro="Most lost marks start before the first sentence is written. Every Paper 2 question contains some of these seven things, and each one changes what the answer has to do.",
    learn=[("cmd", "Command term", "The verb that sets the job: define, explain, analyse, discuss. Discuss means both sides, developed."),
           ("con", "Concept", "The economics being examined: a policy, a market, an idea from the syllabus."),
           ("mrk", "Marks", "The number in brackets. [8] on a Discuss question means it is marked by levels, so both sides must be developed."),
           ("lim", "Limit word", "A word that makes the claim absolute or comparative: always, only, all, most, best. Plan how you will test it."),
           ("stk", "Stakeholders", "Who is affected: consumers, producers, workers, firms, the government."),
           ("foc", "Focus of analysis", "What to analyse: the effect of, the consequences of, whether or not, how far."),
           ("ctx", "Context", "The setting: type of economy, market, time period, economic conditions. Use it in every point.")],
    more_tagging="The full exam section has the levels table decoded, five Discuss question stems and 144 past questions sorted by type.",
    q={"src": "0455/22 October/November 2024", "text": None,
       "trap": "There is no limit word. 'Whether or not' is the focus, so both sides earn marks: reasons workers may stay unemployed (skills that no longer match, a recession, being unable to move, age) and reasons they may not (retraining, a growing economy, other jobs nearby). The stakeholders are workers who lose their jobs. 'For a long time' is the context: a short frictional spell between jobs is not long-term unemployment. No diagram is demanded.",
       "c": [["Discuss", "cmd"], [" ", None], ["whether or not", "foc"], [" ", None], ["workers who lose their jobs", "stk"], [" are likely to ", None],
             ["stay unemployed", "con"], [" ", None], ["for a long time.", "ctx"], [" ", None], ["[8]", "mrk"]]},
    essay=IG_ESSAY,
    full_intro="Everything below is part of the Full plan for IGCSE Economics. Each page uses real 0455 questions, and the marking follows the published mark schemes.",
    locked=IG_LOCKED)

main()
sampler(A_LEVEL)
sampler(IGCSE)
