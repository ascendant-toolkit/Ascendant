"""Builds the IGCSE Economics Paper 1 and Paper 2 guides, based on the 2027 syllabus and specimen materials.
Run: python3 tools/artifact-kit/mk_ig8.py"""
from igtext import *

# =========================================================== Paper 1
learn = '''
  <div class="card big"><h3>The big idea</h3>
  <p><b>Paper 1 is multiple choice: 40 questions in 1 hour, for 40 marks.</b> From the 2027 exams it is longer than before (it used to have 30 questions in 45 minutes). It can test <b>any part of the syllabus</b>, so wide, accurate revision matters.</p></div>

  <h2>Paper 1 at a glance</h2>
  <div class="tw"><table class="t">
    <tr><th>Feature</th><th>From 2027</th></tr>
    <tr><td><b>Questions and marks</b></td><td>40 questions, 1 mark each, all compulsory</td></tr>
    <tr><td><b>Time</b></td><td>1 hour: 1.5 minutes a question on average</td></tr>
    <tr><td><b>Options</b></td><td>Four, A to D, with one correct answer</td></tr>
    <tr><td><b>Skills</b></td><td>AO1 knowledge and understanding 50%, AO2 analysis 50%. No evaluation marks</td></tr>
    <tr><td><b>Content</b></td><td>All six topics, including calculations and diagrams</td></tr>
    <tr><td><b>Equipment</b></td><td>Soft pencil (B or HB), clean eraser, calculator allowed</td></tr>
    <tr><td><b>Answers</b></td><td>On a separate multiple choice answer sheet</td></tr>
  </table></div>

  <h2>A method for every question</h2>
  <ol>
    <li><b>Read the last line first</b> to see exactly what is asked, then read the whole question.</li>
    <li><b>Mark the key words</b>: <i>not</i>, <i>most likely</i>, <i>certain to</i>, <i>increase</i>, <i>decrease</i>.</li>
    <li><b>Predict the answer</b> before reading the options.</li>
    <li><b>Cross out</b> options that are wrong, and compare any two that remain.</li>
    <li><b>Check</b> calculations and diagram shifts, then shade the matching row.</li>
  </ol>

  <h2>Common traps</h2>
  <div class="tw"><table class="t">
    <tr><th>Trap</th><th>How to avoid it</th></tr>
    <tr><td>Turning a formula upside down, for example price change divided by quantity change</td><td>Write the formula first: PED = % change in quantity demanded ÷ % change in price</td></tr>
    <tr><td>Using 0.5 instead of 50 for a percentage change</td><td>Work both changes in the same units</td></tr>
    <tr><td>Confusing a movement along a curve with a shift</td><td>A change in the good's own price moves along; other causes shift</td></tr>
    <tr><td>Choosing a true statement that does not answer the question</td><td>Check it against the exact words asked</td></tr>
    <tr><td>Ignoring information in the stem</td><td>Details such as "low price" or "large output" may rule options out</td></tr>
    <tr><td>Mixing up close terms</td><td>External cost and social cost; deficit and debt; appreciation and depreciation</td></tr>
  </table></div>
  <p class="note">Marks are not taken away for a wrong answer, so answer all 40.</p>
'''
steppers = [
  ("Working through one question", "--accent", ["Read what is being asked", "Underline words such as not or most likely", "Predict the answer before the options", "Cross out options that are wrong", "Compare what remains and shade one letter"]),
  ("A calculation question", "--good", ["Price falls 10% and quantity demanded rises 50%", "Write PED = % change in Qd ÷ % change in P", "Substitute: +50 ÷ −10", "PED = −5, so demand is price elastic", "Match the sign and size to an option"]),
  ("Two passes in one hour", "--warn", ["First pass: answer what you can, about 1 minute each", "Circle hard questions in the question paper", "Check your answer sheet row numbers", "Second pass: return to the circled questions", "Guess any left over: leave no blanks"]),
]
lab1 = dict(title="Am I on pace?", intro="Set the question you have reached and the minutes used. The aim shown keeps 5 minutes to check.", rl=["Questions left", "Minutes left", "Minutes per question left"],
  sliders=[("Questions completed", 0, 40, 1, 20, "v"), ("Minutes used", 0, 60, 1, 30, "v")],
  fn="const q = 40 - v[0], m = 60 - v[1], per = q ? m / q : 0, due = Math.min(40, v[1] * 40 / 55); return { r: [q, m, q ? per.toFixed(2) : '0'], t: q === 0 ? 'All answered. Use the time left to check your sheet and calculations.' : v[0] >= due ? 'On pace. Keep going and leave hard questions for the second pass.' : 'Behind pace. Move on from any question that takes more than 2 minutes.', bars: [['Done', v[0], '--good'], ['Target by now', Math.round(due), '--accent'], ['Left', q, '--warn']] };")
lab2 = dict(title="Question types", intro="Pick a question type to see how to tackle it.", h1="Do this", h2="Watch for",
  items=[("Definition", "Say the definition in your head, then find the option that matches it", "Options that are examples, not definitions"), ("Calculation", "Write the formula, work it out, then look at the options", "Inverted formulas and wrong units"), ("Diagram", "Name the axes and curves, then trace the change", "Shift or movement; left or right"), ("Table of data", "Read headings and units before the figures", "Percentage change against change in amount"), ("Which is not", "Tick the three that fit; the one left is the answer", "Answering the opposite question"), ("Most likely", "Rank the options by the strongest direct link", "Possible but indirect effects")])
cl = [
  ("Is each habit <b>helpful</b> or <b>risky</b> in Paper 1?", ["Helpful", "Risky"], [("Crossing out wrong options", 0), ("Spending 6 minutes on one question", 1), ("Writing the formula before calculating", 0), ("Leaving blanks to avoid losing marks", 1), ("Checking row numbers on the answer sheet", 0), ("Choosing the first option that sounds true", 1)], "Method beats speed."),
]
match = [["AO1", "Knowledge and understanding"], ["AO2", "Analysis"], ["Stem", "The part of the question before the options"], ["Distractor", "A wrong option written to look possible"], ["Elimination", "Removing options that cannot be correct"], ["Second pass", "Returning to questions you left"]]
order = ("Put the steps in order for a <b>diagram question</b>.", ["Read the question and the axis labels", "Identify what has changed", "Decide which curve is affected", "Trace the new equilibrium", "Match it to an option"], "Work from the diagram to the option.")
calcs = [("Price rises by 20% and quantity demanded falls by 10%. What is PED? Include the sign.", -0.5, "−10 ÷ 20 = <b>−0.5</b>.", None, 0.01), ("Fixed cost is $200, variable cost is $600 and output is 100 units. What is average total cost ($)?", 8, "(200 + 600) ÷ 100 = <b>$8</b>.", None, None), ("A government spends $90bn and receives $82bn. What is the budget deficit ($bn)?", 8, "90 − 82 = <b>$8bn</b>.", None, None), ("Exports of goods are $60bn and imports of goods are $75bn. What is the balance of trade in goods ($bn)?", -15, "60 − 75 = <b>−$15bn</b>.", None, None)]
mcq = [
  ("Which is a macroeconomic aim added to the syllabus from 2027?", ["Environmental sustainability", "Profit maximisation", "Division of labour", "Higher advertising"], 0, "It is one of the six aims."),
  ("A firm cannot increase output when price rises. Its price elasticity of supply is:", ["0", "0.5", "1", "infinite"], 0, "Quantity supplied does not change: perfectly inelastic."),
  ("Which would most likely shift the demand curve for tea to the right?", ["A fall in the price of tea", "A rise in the price of coffee", "A fall in incomes when tea is a normal good", "A tax on tea"], 1, "Coffee is a substitute."),
  ("Which is a cause of cost-push inflation?", ["Higher energy costs", "A consumer spending boom", "A cut in income tax", "Higher government spending"], 0, "Costs of production rise."),
  ("A currency appreciates. What is most likely?", ["Imports become cheaper", "Exports become cheaper abroad", "Imports become dearer", "No prices can change"], 0, "Each unit buys more foreign currency."),
  ("Which is a supply-side policy measure?", ["Spending on infrastructure", "A higher interest rate", "A cut in the money supply", "A rise in the exchange rate"], 0, "It raises productive capacity."),
  ("Which would be counted in the labour force survey as unemployed?", ["A jobless person looking and available for work", "A retired worker", "A full-time student not seeking work", "A part-time shop assistant"], 0, "No job, looking and available."),
  ("A monopoly differs from a competitive market because it has:", ["One firm supplying the market", "Many small firms", "No barriers to entry", "Many close rivals"], 0, "A single supplier."),
]
cards = [("Paper 1", "Multiple choice: 40 questions, 1 hour, 40 marks."), ("Pace", "1.5 minutes a question on average."), ("Distractor", "A wrong option that looks possible."), ("PED formula", "% change in quantity demanded ÷ % change in price."), ("PES formula", "% change in quantity supplied ÷ % change in price."), ("ATC formula", "Total cost ÷ output."), ("Unemployment rate", "Unemployed ÷ labour force × 100."), ("Budget balance", "Government revenue minus government spending.")]
exam_qs = [
  Q(1, "Calculate", 1, "When the price of a good falls from $10 to $9, quantity demanded rises from 200 to 260. Which is PED: A −0.33, B −3, C +3, D −0.03?", "Percentage changes first.", "[K|Quantity rises 30% and price falls 10%,] [A|so PED = 30 ÷ −10 = −3. The answer is B. Option A turns the formula upside down.]"),
  Q(2, "Identify", 1, "Which is not a function of money: A medium of exchange, B store of value, C factor of production, D measure of value?", "'Not': find the three that fit.", "[K|A, B and D are functions of money.] [A|The answer is C.]"),
  Q(3, "Identify", 1, "A factory sells large amounts at low prices but pollutes a river used by farmers. Which cause of market failure is shown: A abuse of monopoly power, B external costs, C a public good, D a merit good?", "Use the details in the stem.", "[K|Pollution harms third parties.] [A|The low price and large output rule out abuse of monopoly power, so the answer is B.]"),
]
tips_ = [("Answer every question.", "A blank cannot score."), ("About 1.5 minutes each.", "Move on and return."), ("Write on the question paper.", "Sketch diagrams and show working."), ("Check the answer sheet.", "One shaded letter per row, in the right row."), ("Revise all six topics.", "Any sub-topic may appear.")]
real_items = [("Specimen paper", "Cambridge's 2027 specimen Paper 1 has 40 questions with a mark scheme. Sit it in one hour under exam conditions.", "Practise timing."), ("Calculation practice", "Elasticity, costs, revenue, budget, unemployment, inflation and current account sums are all possible.", "Formula first."), ("Past papers", "Papers before 2027 have 30 questions and may test topics that have since been removed. Skip those items.", "Check the Syllabus changes page.")]
review("ig-econ-paper1-guide", "z73", "Exam technique", "Paper 1: Multiple Choice", "The 40-question, one-hour paper from 2027: format, method, common traps and timed practice.", learn, steppers, lab1, lab2, cl, match, order, calcs, mcq, cards, exam_qs, tips_, ["Identify", "Calculate"], real_items)

# =========================================================== Paper 2
learn = '''
  <div class="card big"><h3>The big idea</h3>
  <p><b>Paper 2 is the structured written paper: 2 hours, 80 marks.</b> You answer <b>four questions</b>: the compulsory Question 1 and <b>three of the four</b> questions in Section B. Each is worth <b>20 marks</b>. From the 2027 exams the paper is shorter than before (it used to be 90 marks in 2 hours 15 minutes, with a 30-mark Question 1).</p></div>

  <h2>Paper 2 at a glance</h2>
  <div class="tw"><table class="t">
    <tr><th></th><th>Section A</th><th>Section B</th></tr>
    <tr><td><b>Questions</b></td><td>Question 1, compulsory</td><td>Choose 3 from Questions 2 to 5</td></tr>
    <tr><td><b>Marks</b></td><td>20</td><td>60 (20 each)</td></tr>
    <tr><td><b>Parts</b></td><td>(a) to (f)</td><td>(a) to (d)</td></tr>
    <tr><td><b>Source</b></td><td>Unseen information about a real economic situation, which you <b>must use</b></td><td>A short introduction, which you may use along with your own examples</td></tr>
    <tr><td><b>Suggested time</b></td><td>About 30 minutes</td><td>About 30 minutes a question</td></tr>
  </table></div>
  <p>Across the paper AO1 knowledge is 40%, AO2 analysis 45% and <b>AO3 evaluation 15%</b>. Calculators are allowed.</p>

  <h2>Section A: Question 1, as set out in the 2027 specimen</h2>
  <div class="tw"><table class="t">
    <tr><th>Part</th><th>Command and marks</th><th>How to earn them</th></tr>
    <tr><td><b>(a)</b></td><td>Calculate, 2</td><td>Show working; give the answer with its currency and units</td></tr>
    <tr><td><b>(b)</b></td><td>Identify, 2</td><td>Two items taken from the information; no explanation</td></tr>
    <tr><td><b>(c)</b></td><td>Explain, 2</td><td>One reason (1) and its development (1), from the information</td></tr>
    <tr><td><b>(d)</b></td><td>Draw, 4</td><td>Axes (1), original curves (1), shifted curve (1), both equilibria (1). No writing needed</td></tr>
    <tr><td><b>(e)</b></td><td>Analyse, 4</td><td>The expected relationship, evidence from the table, why it might hold, and any exception</td></tr>
    <tr><td><b>(f)</b></td><td>Discuss, 6</td><td>Reasons for and against; up to 4 marks on either side, so one side alone cannot score 6</td></tr>
  </table></div>
  <p class="note">The command words and diagram will change from paper to paper. Read each part and its marks.</p>

  <h2>Section B: parts (a) to (d)</h2>
  <div class="tw"><table class="t">
    <tr><th>Part</th><th>Marks</th><th>Typical task</th><th>How to earn them</th></tr>
    <tr><td><b>(a)</b></td><td>2</td><td>Define or identify</td><td>Two clear ideas, in one or two sentences</td></tr>
    <tr><td><b>(b)</b></td><td>4</td><td>Explain two things</td><td>For each: identify (1) and explain (1)</td></tr>
    <tr><td><b>(c)</b></td><td>6</td><td>Analyse</td><td>Developed chains of cause and effect; some questions ask for a diagram or two policies</td></tr>
    <tr><td><b>(d)</b></td><td>8</td><td>Discuss whether or not</td><td>Marked by levels: two developed sides using economics and the context</td></tr>
  </table></div>

  <h2>How part (d) is marked</h2>
  <div class="tw"><table class="t">
    <tr><th>Level</th><th>Marks</th><th>What the answer does</th></tr>
    <tr><td><b>3</b></td><td>6 to 8</td><td>Considers and develops two sides with clear, logical analysis and accurate terms; may point out that outcomes are uncertain</td></tr>
    <tr><td><b>2</b></td><td>3 to 5</td><td>Uses some analysis but lacks depth, or develops only one side</td></tr>
    <tr><td><b>1</b></td><td>1 to 2</td><td>Definitions or relevant statements that are not developed</td></tr>
  </table></div>
  <p class="note">A one-sided answer cannot go above 5. Full marks are possible without a conclusion, but a reasoned one may add evaluation that helps reach level 3.</p>
'''
steppers = [
  ("Choosing your three Section B questions", "--accent", ["Read all four questions, every part", "Start by looking at parts (c) and (d): 14 marks", "Rule out the one with your weakest topic", "Pick your strongest to answer first", "Note the time to finish each"]),
  ("A level 3 part (d)", "--good", ["Define or set up the issue briefly", "Why it may: a developed chain using the context", "A second point on the same side", "Why it may not: developed chains", "Judge: what the outcome depends on"]),
  ("A 4-mark diagram", "--warn", ["Label price and quantity axes", "Draw and label D1 and S1", "Shift the correct curve and label it", "Show P1, Q1 and P2, Q2", "Do not spend time writing an explanation"]),
]
lab1 = dict(title="Plan your two hours", intro="Set the marks for a part and the minutes you keep for reading and checking.", rl=["Time for this part", "Minutes per mark", "Writing time"],
  sliders=[("Marks for the part", 1, 20, 1, 8, "v"), ("Minutes for reading and checking", 0, 20, 5, 10, "v + ' min'")],
  fn="const w = 120 - v[1], per = w / 80, t = per * v[0]; return { r: [t.toFixed(1) + ' min', per.toFixed(2), w + ' min'], t: 'A ' + v[0] + '-mark part deserves about ' + t.toFixed(1) + ' minutes. A whole 20-mark question gets about ' + (per * 20).toFixed(0) + ' minutes.', bars: [['This part', t, '--accent', t.toFixed(1)], ['One question', per * 20, '--good', (per * 20).toFixed(0)], ['Reading and checking', v[1], '--warn']] };")
lab2 = dict(title="Weak and strong answers", intro="Pick a part to compare.", h1="Weak", h2="Stronger",
  items=[("Identify two (2)", "A long paragraph about one item", "Two items, one line each, in the first answers you give"), ("Explain two (4)", "Two reasons with nothing added", "Reason, then 'so' or 'because' and its effect, twice"), ("Draw (4)", "Curves with no labels", "Labelled axes, curves, shift and both equilibria"), ("Relationship (4)", "Copies the table figures", "States the expected link, quotes evidence, explains it and notes an exception"), ("Analyse (6)", "A list of effects", "A chain of linked steps for each point"), ("Discuss (8)", "Only one side, ending in an opinion", "Two developed sides and what the answer depends on")])
cl = [
  ("Which <b>level</b> would each part (d) answer most likely reach?", ["Level 1", "Level 2", "Level 3"], [("A definition and two unlinked statements", 0), ("One side developed in clear chains, nothing against", 1), ("Both sides developed using the context, with what it depends on", 2), ("A list of points with no explanation", 0), ("Two sides, but with little development", 1), ("Developed arguments for and against with accurate terms", 2)], "Two developed sides are needed for level 3."),
]
match = [["Define", "Give the precise meaning"], ["Identify", "Name or select"], ["Calculate", "Work out from figures"], ["Explain", "Say why or how, with support"], ["Analyse", "Examine in detail how parts are linked"], ["Discuss", "Write in depth, considering both sides"]]
order = ("Put the stages of a <b>2-hour Paper 2</b> in a sensible order.", ["Read the information for Question 1", "Answer Question 1 parts (a) to (f)", "Read all four Section B questions", "Answer your three chosen questions", "Check calculations, diagrams and question numbers"], "Question 1 first suits most candidates.")
calcs = [("A country's GDP is $300bn and agriculture's share is 12%. What is the value of agricultural output ($bn)?", 36, "300 × 12 ÷ 100 = <b>$36bn</b>.", None, None), ("How many marks are there for part (b), (c) and (d) of one Section B question together?", 18, "4 + 6 + 8 = <b>18</b>.", None, None), ("At 1.5 minutes a mark, how many minutes suit an 8-mark part?", 12, "8 × 1.5 = <b>12 minutes</b>.", None, None)]
mcq = [("How many questions do you answer in Paper 2?", ["Three", "Four", "Five", "Two"], 1, "Question 1 and three from Section B."), ("Question 1 is worth:", ["30 marks", "20 marks", "10 marks", "40 marks"], 1, "20 marks from 2027."), ("In Section A you:", ["Must use the information provided", "Should ignore the data", "Choose one of two extracts", "Write one essay"], 0, "Answers are based on it."), ("A one-sided part (d) answer can score at most:", ["8", "7", "5", "2"], 2, "Level 2 tops out at 5."), ("In a 'draw' part, written analysis:", ["Earns no marks", "Earns half the marks", "Replaces labels", "Is compulsory"], 0, "The marks are for the diagram."), ("If a question asks for two reasons and you give five, the examiner:", ["Picks your best two", "Considers only the first three", "Marks all five", "Gives zero"], 1, "Put your best answers first.")]
cards = [("Paper 2", "2 hours, 80 marks, four questions answered."), ("Section A", "Question 1, compulsory, 20 marks, based on unseen information."), ("Section B", "Three questions from four, 20 marks each."), ("Part (d)", "8-mark Discuss, marked by levels."), ("Question 1(f)", "In the specimen: a 6-mark Discuss marked point by point."), ("AO3", "Evaluation: 15% of Paper 2."), ("List rule", "Only the first three suggestions are considered when two are asked for.")]
exam_qs = [
  Q(1, "Calculate", 2, "A country's GDP is $150bn. The tertiary sector produces 60% of it. Calculate the value of tertiary sector output. Show your working.", "Working, answer, currency and 'bn'.", "[K|$150bn × 60 ÷ 100] [A|= $90bn.]"),
  Q(2, "Explain", 4, "Explain two reasons why saving may increase.", "Identify (1) and explain (1), twice.", "[K|A rise in the interest rate.] [N|The reward for saving is higher, so households may save more.] [K|A fall in confidence.] [N|People who fear losing their jobs could save as a precaution.]"),
  Q(3, "Discuss", 8, "Discuss whether or not a government should subsidise public transport.", "Both sides, developed, then what it depends on.", "[K|A subsidy is a payment that lowers a producer's costs.] [N|It may lower fares, so more people could travel by bus or train and less often by car.] [N|Congestion and emissions might fall, which would reduce external costs.] [N|Cheaper travel may also help low-income workers reach jobs.] [N|However, the money has an opportunity cost and could have been spent on healthcare or education.] [N|Operators protected by subsidy may become inefficient, and if demand is price inelastic few drivers may switch.] [E|Overall, it is more likely to be worthwhile in crowded cities with good routes and where fares are the main barrier. Where services are poor, improving them may matter more than lowering price.]"),
]
tips_ = [("Let the marks set the length.", "About 1.5 minutes a mark."), ("Put your best points first.", "Extra items in list answers may be ignored."), ("Use the information in Question 1.", "Quote it."), ("Two sides in every Discuss.", "Develop both."), ("Do not just reverse an argument.", "'It may rise because incomes rise' and 'it may fall because incomes fall' count once.")]
real_items = [("Specimen Question 1", "The 2027 specimen uses information on Algeria, covering sector output, tomatoes, migration and a carbon tax.", "Expect one real country and mixed topics."), ("Specimen Section B", "The four questions each draw on several topics, such as trade, markets, saving and exchange rates.", "Revise across topics."), ("Past papers", "Papers before 2027 have a 30-mark Question 1 and some removed content. Section B practice remains useful.", "Check the Syllabus changes page.")]
review("ig-econ-paper2-guide", "z74", "Exam technique", "Paper 2: Structured Questions", "The two-hour, 80-mark paper from 2027: Section A and B, marks for each part, levels of response and timing.", learn, steppers, lab1, lab2, cl, match, order, calcs, mcq, cards, exam_qs, tips_, ["Define", "Calculate", "Explain", "Discuss"], real_items)
