"""Builds the public IGCSE Economics 2027 syllabus changes page (compares the 2026 and 2027-29 0455 syllabuses).
Run: python3 tools/artifact-kit/mk_igchanges.py"""
from splitter import write

TABS = [("exams", "The exams"), ("added", "Added"), ("removed", "Removed"), ("numbers", "New numbering"), ("todo", "What to do")]
S = "<sup>*</sup>"   # found by comparing the two syllabuses; not spelled out in Cambridge's summary of changes

def table(head, rows):
    return '<div class="tw"><table class="t"><tr>' + "".join(f"<th>{h}</th>" for h in head) + "</tr>" + "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows) + "</table></div>"

def topic(title, rows, head):
    return f"<h2>{title}</h2>" + table(head, rows)

NOTE = f'<p class="note">{S} Found by comparing the 2026 and 2027 syllabuses. Cambridge’s own summary of changes does not list it, or not clearly. Check the syllabus itself before relying on any single line.</p>'
ADD = ["Added", "Syllabus", "What to learn"]
CUT = ["Removed or reduced", "Old number"]

exams = '''
  <div class="card big"><h3>The short version</h3>
  <p>The <b>0455 syllabus for exams in 2027, 2028 and 2029</b> is new. Paper 1 is longer, Paper 2 is shorter, evaluation carries less weight, <b>environmental sustainability</b> is now a macroeconomic aim, and several older topics have gone.</p></div>
  <h2>The two papers</h2>
''' + table(["", "Up to 2026", "From 2027"], [
    ["<b>Paper 1</b> multiple choice", "30 questions, 45 minutes, 30 marks", "<b>40 questions, 1 hour, 40 marks</b>"],
    ["<b>Paper 2</b> structured", "2 hours 15 minutes, 90 marks", "<b>2 hours, 80 marks</b>"],
    ["Paper 2 Question 1", "30 marks, compulsory", "<b>20 marks</b>, compulsory, parts (a) to (f)"],
    ["Paper 2 Section B", "3 questions from 4, 20 marks each", "No change: 3 from 4, 20 marks each, parts (a) to (d)"],
]) + '<h2>Assessment objectives</h2>' + table(["Objective", "Whole qualification", "Paper 1", "Paper 2"], [
    ["AO1 Knowledge and understanding", "40% → <b>43%</b>", "50% (no change)", "35% → <b>40%</b>"],
    ["AO2 Analysis", "40% → <b>47%</b>", "50% (no change)", "35% → <b>45%</b>"],
    ["AO3 Evaluation", "20% → <b>10%</b>", "0% (no change)", "30% → <b>15%</b>"],
]) + '''
  <div class="tip"><b class="h">What this means</b>More marks now come from knowing the content precisely and building developed chains of analysis. Discuss questions still matter, but they carry a smaller share. See the Paper 1 and Paper 2 guides in the Exam technique section.</div>
'''

added = '''
  <div class="card big"><h3>The biggest addition: environmental sustainability</h3>
  <p>The 2026 syllabus did not mention the environment as an aim. The new one adds <b>environmental sustainability</b> as a sixth macroeconomic aim, names <b>economic growth versus environmental sustainability</b> as a conflict, and builds the theme into taxation, poverty, globalisation, trade restrictions and quotas. <a href="../ig-environmental-sustainability/">Open the environmental sustainability lesson</a>.</p></div>
''' + topic("Topics 1 and 2", [
    ["The concept of scarcity", "1.1.1", "Link scarcity to finite resources and infinite wants"],
    ["Perfectly inelastic, unitary and perfectly elastic", "2.6.2, 2.7.2", "Interpret all five elasticity values and draw the curves"],
    ["PED decisions by workers" + S, "2.6.5", "Add workers to consumers, firms and government"],
    ["Arguments for and against the mixed economy", "2.10.2", "Advantages and disadvantages"],
    ["Monopoly as a market failure term", "2.9.2", "Define it and link it to abuse of monopoly power"],
    ["Non-provision of public goods; restricted supply and higher prices under monopoly", "2.9.4", "Two more consequences of market failure"],
    ["Quotas, for example on natural resources" + S, "2.10.3", "Definition, advantages and disadvantages"],
], ADD) + topic("Topic 3 Microeconomic decision-makers", [
    ["Age and culture", "3.2.1", "Influences on spending, saving and borrowing"],
    ["National minimum wage diagrams", "3.3.2", "Draw and interpret"],
    ["Definitions of the types of merger", "3.4.2", "Horizontal, vertical and conglomerate"],
    ["Advantages and disadvantages of large firms" + S, "3.4.1", "Compare them with small firms"],
    ["Average total cost diagrams", "3.4.3", "Show economies and diseconomies of scale"],
    ["Investment and productivity", "3.5.3", "Effects of changes in investment"],
    ["Competitive markets", "3.7.1", "Characteristics, advantages and disadvantages"],
    ["Effect of having only one firm", "3.7.2", "Price, quality, choice and profit"],
], ADD) + topic("Topic 4 Government and the macroeconomy", [
    ["<b>Environmental sustainability</b> aim", "4.1.1", "Reasons for it and how success may be judged"],
    ["Conflict: growth and environmental sustainability", "4.1.1", "Chains of reasoning both ways"],
    ["Reasons for taxation set out", "4.2.3", "Revenue, demerit goods, imports, redistribution, total demand, environmental sustainability"],
    ["Impact of taxation on workers" + S, "4.2.3", "Alongside consumers, firms, government and economy"],
    ["Infrastructure spending", "4.4.2", "A supply-side measure"],
    ["Causes and consequences of recession", "4.5.4", "Total demand, quantity and quality of resources; effects by group"],
    ["Seasonal unemployment", "4.6.3", "A named type"],
    ["Effects of inflation on borrowers" + S, "4.7.4", "Savers, lenders and borrowers"],
], ADD) + topic("Topics 5 and 6", [
    ["Environmental causes of poverty" + S, "5.2.2", "For example drought, floods and soil damage"],
    ["Improved healthcare provision", "5.2.3", "A policy to reduce poverty"],
    ["Natural resources" + S, "5.4.1", "A difference in development between countries"],
    ["Definitions of specialisation by country and free trade", "6.1", "Learn both definitions"],
    ["Advantages and disadvantages of free trade" + S, "6.1.2", "Previously benefits only"],
    ["Causes and effects of changes in globalisation", "6.2.2", "Including the environment, migration and income distribution"],
    ["More reasons for trade restrictions", "6.2.5", "Current account deficit, tax revenue, demerit goods, environmental sustainability"],
    ["Advantages and disadvantages of restricting free trade", "6.2.6", "Weigh both sides"],
    ["Reasons for buying and selling currencies", "6.3.2", "Trade, speculation, intervention, income flows, remittances, investment"],
    ["Definitions of floating rate, appreciation and depreciation", "6.3.3", "Learn all three"],
], ADD) + NOTE

removed = topic("Topics 1 and 2", [
    ["Mobility of land, capital and enterprise (mobility of labour stays, in 3.3.4)", "1.2.2"],
    ["Microeconomics and macroeconomics" + S, "2.1"],
    ["Significance of price elasticity of supply" + S, "2.8.4"],
    ["Factor immobility as a cause of market failure" + S, "2.10.2"],
    ["Maximum and minimum price diagrams in foreign exchange markets" + S, "2.11.2"],
], CUT) + topic("Topic 3", [
    ["Differences between households and over time", "3.2.1"],
    ["Trade unions as a separate topic (bargaining power remains in wage determination)", "3.4"],
    ["Challenges facing small firms and reasons they exist" + S, "3.5.2"],
    ["Causes and forms of the growth of firms (mergers remain)", "3.5.3"],
], CUT) + topic("Topic 4", [
    ["The role of government", "4.1"],
    ["Conflict: economic growth and balance of payments stability" + S, "4.2.2"],
    ["Principles of taxation", "4.3.5"],
    ["Production possibility curves within recession and causes of growth", "4.6.3, 4.6.4"],
    ["Investment and technology as separately listed causes of growth", "4.6.4"],
    ["GDP per head within growth measurement (still in living standards, 5.1.1)" + S, "4.6.2"],
    ["Changing patterns and level of employment", "4.7.2"],
    ["Claimant count", "4.7.3"],
    ["Causes, consequences, measurement and policies for deflation (the definition stays)", "4.8"],
], CUT) + topic("Topics 5 and 6", [
    ["Components of real GDP" + S, "5.1.1"],
    ["Interpreting population pyramids", "5.3.3"],
    ["Entry or departure of multinationals as a listed cause of exchange rate changes" + S, "6.3.3"],
    ["The explicit link to price elasticity of demand in effects of exchange rate changes" + S, "6.3.4"],
    ["Fixed exchange rates, including comparison with floating rates", "6.3.1, 6.3.5"],
], CUT) + NOTE

numbers = '<p>Several sub-topics have new numbers. Older textbooks, notes and past-paper lists may use the old ones. This site uses the new numbers.</p>' + table(["Sub-topic", "2026", "From 2027"], [
    ["Role of markets in allocating resources", "2.2", "2.1"], ["Demand", "2.3", "2.2"], ["Supply", "2.4", "2.3"], ["Price determination", "2.5", "2.4"], ["Price changes", "2.6", "2.5"],
    ["Price elasticity of demand", "2.7", "2.6"], ["Price elasticity of supply", "2.8", "2.7"], ["Market economic system", "2.9", "2.8"], ["Market failure", "2.10", "2.9"], ["Mixed economic system", "2.11", "2.10"],
    ["Firms", "3.5", "3.4"], ["Firms and production", "3.6", "3.5"], ["Costs, revenue and objectives", "3.7", "3.6"], ["Types of markets", "3.8", "3.7"],
    ["Macroeconomic aims", "4.2", "4.1"], ["Fiscal policy", "4.3", "4.2"], ["Monetary policy", "4.4", "4.3"], ["Supply-side policy", "4.5", "4.4"], ["Economic growth", "4.6", "4.5"], ["Employment and unemployment", "4.7", "4.6"], ["Inflation", "4.8", "4.7"],
])

todo = '''
  <h2>If you are a student</h2>
  <ul>
    <li>Check which year you sit the exam. From <b>2027</b>, follow this syllabus.</li>
    <li>Learn the additions, starting with <a href="../ig-environmental-sustainability/">environmental sustainability</a> and the <a href="../macro-aims-explorer/">six macroeconomic aims</a>.</li>
    <li>Practise the new formats with the <a href="../ig-econ-paper1-guide/">Paper 1 guide</a> and <a href="../ig-econ-paper2-guide/">Paper 2 guide</a>.</li>
    <li>In past papers from 2026 and earlier, skip questions on removed topics.</li>
  </ul>
  <h2>If you are a teacher</h2>
  <ul>
    <li>Check textbooks and schemes of work against the removals and the new numbering.</li>
    <li>Rework mock papers to 40 multiple-choice questions and an 80-mark Paper 2.</li>
    <li>Shift practice time towards precise knowledge and developed analysis.</li>
    <li>Edit older Paper 2 questions before reuse: Question 1 is now 20 marks, and some mark schemes credit the removed growth and balance of payments conflict.</li>
    <li>Use the <b>2027 specimen papers and mark schemes</b> from Cambridge as the model.</li>
  </ul>
  <p class="note">This page is an independent summary and is not endorsed by Cambridge. The published syllabus and specimen materials are the authority.</p>
'''

secs = dict(exams=exams, added=added, removed=removed, numbers=numbers, todo=todo)
nav = "\n".join(f'  <button role="tab" data-p="{k}">{v}</button>' for k, v in TABS)
body = f'''<div class="wrap">
<header class="top">
  <div class="eyebrow">IGCSE Economics · 0455 · Syllabus changes</div>
  <h1>What Changes from 2027</h1>
  <p class="lead">New exam formats, new content and removed topics for the 2027 to 2029 syllabus, compared with 2026.</p>
</header>

<nav class="tablist" role="tablist" aria-label="Sections">
{nav}
</nav>
''' + "".join(f'\n<section id="{k}" role="tabpanel"{"" if i == 0 else " hidden"}>\n{secs[k]}\n</section>\n' for i, (k, _) in enumerate(TABS)) + "</div>\n"
write("syl27", body, "", "IGCSE Economics 0455: What Changes from 2027", "ig-econ-syllabus-changes")
