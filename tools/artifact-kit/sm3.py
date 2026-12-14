"""7.3 resource: maximum, minimum and average (slug ig-cs-max-min-average)."""
from smk import *


def loop(var, init, cond_op, out, n=5, item="Mark", turn="Student"):
    return [f"{var} ← {init}", f"FOR {turn} ← 1 TO {n}", f"    INPUT {item}", f"    IF {item} {cond_op} {var}", "      THEN", f"        {var} ← {item}", "    ENDIF", f"NEXT {turn}", out]


ex = Ex()
ex.head("Maximum", "Keep the biggest value seen so far. When a bigger one arrives, it takes over.")
ex.add("Highest test mark", "Marks are 0 to 100, so start at 0: any real mark will be at least that.",
       loop("Highest", 0, ">", "OUTPUT Highest"),
       ["highest = 0", "for student in range(5):", "    mark = int(input())", "    if mark > highest:", "        highest = mark", "print(highest)"], [62, 48, 90, 75, 33])
ex.add("Best long jump", "Distances in metres.",
       loop("Best", 0, ">", "OUTPUT Best", 4, "Jump", "Turn"),
       ["best = 0", "for turn in range(4):", "    jump = float(input())", "    if jump > best:", "        best = jump", "print(best)"], [3.2, 4.1, 3.9, 4.0])
ex.head("Minimum", "The same pattern with <code>&lt;</code>. Start high, so the first value beats it.")
ex.add("Lowest test mark", "Start at 100, the highest a mark can be.",
       loop("Lowest", 100, "<", "OUTPUT Lowest"),
       ["lowest = 100", "for student in range(5):", "    mark = int(input())", "    if mark < lowest:", "        lowest = mark", "print(lowest)"], [62, 48, 90, 75, 33])
ex.add("Cheapest shop", "Four shops sell the same bag. Find the lowest price.",
       loop("Cheapest", 1000000, "<", "OUTPUT Cheapest", 4, "Price", "Shop"),
       ["cheapest = 1000000", "for shop in range(4):", "    price = int(input())", "    if price < cheapest:", "        cheapest = price", "print(cheapest)"], [250, 199, 230, 215])
ex.head("When you do not know the range", "Take the <b>first value</b> as the starting maximum or minimum, then check the rest from the second one.")
ex.add("Coldest temperature", "Temperatures can be below zero, so read the first one before the loop.",
       ["INPUT Temp", "Coldest ← Temp", "FOR Day ← 2 TO 5", "    INPUT Temp", "    IF Temp < Coldest", "      THEN", "        Coldest ← Temp", "    ENDIF", "NEXT Day", "OUTPUT Coldest"],
       ["temp = int(input())", "coldest = temp", "for day in range(2, 6):", "    temp = int(input())", "    if temp < coldest:", "        coldest = temp", "print(coldest)"], [2, -4, 5, -9, 0])
ex.head("Average", "Average = total ÷ how many. It is totalling with one extra line <b>after</b> the loop.")
ex.add("Average mark", "5 marks.",
       ["Total ← 0", "FOR Student ← 1 TO 5", "    INPUT Mark", "    Total ← Total + Mark", "NEXT Student", "Average ← Total / 5", "OUTPUT Average"],
       ["total = 0", "for student in range(5):", "    mark = int(input())", "    total = total + mark", "average = total / 5", "print(average)"], [62, 48, 90, 75, 35])
ex.add("Average of as many as you like", "Count as you total, and finish with -1.",
       ["Total ← 0", "Count ← 0", "INPUT Time", "WHILE Time <> -1 DO", "    Total ← Total + Time", "    Count ← Count + 1", "    INPUT Time", "ENDWHILE", "OUTPUT Total / Count"],
       ["total = 0", "count = 0", "time = int(input())", "while time != -1:", "    total = total + time", "    count = count + 1", "    time = int(input())", "print(total / count)"], [20, 30, 25, -1])
ex.head("All three together")
ex.add("Highest, lowest and average", "One loop does every job.",
       ["Highest ← 0", "Lowest ← 100", "Total ← 0", "FOR Student ← 1 TO 4", "    INPUT Mark", "    Total ← Total + Mark", "    IF Mark > Highest", "      THEN", "        Highest ← Mark", "    ENDIF", "    IF Mark < Lowest", "      THEN", "        Lowest ← Mark", "    ENDIF", "NEXT Student", "OUTPUT Highest, Lowest, Total / 4"],
       ["highest = 0", "lowest = 100", "total = 0", "for student in range(4):", "    mark = int(input())", "    total = total + mark", "    if mark > highest:", "        highest = mark", "    if mark < lowest:", "        lowest = mark", "print(highest, lowest, total / 4)"], [55, 81, 40, 64])
ex.head("Next step: arrays")
ex.add("Who scored the most?", "Keep the name as well as the number.",
       ['Name ← ["Ana", "Bo", "Cy", "Dee"]', "Score ← [12, 31, 27, 8]", "Best ← Score[1]", "Winner ← Name[1]", "FOR Index ← 2 TO 4", "    IF Score[Index] > Best", "      THEN", "        Best ← Score[Index]", "        Winner ← Name[Index]", "    ENDIF", "NEXT Index", "OUTPUT Winner, Best"],
       ['name = ["Ana", "Bo", "Cy", "Dee"]', "score = [12, 31, 27, 8]", "best = score[0]", "winner = name[0]", "for index in range(1, 4):", "    if score[index] > best:", "        best = score[index]", "        winner = name[index]", "print(winner, best)"])

Q = [62, 48, 90, 33, 75]
PSM = loop("Highest", 0, ">", "OUTPUT Highest")
PYM = ["highest = 0", "for student in range(5):", "    mark = int(input())", "    if mark > highest:", "        highest = mark", "print(highest)"]
PSN = loop("Lowest", 100, "<", "OUTPUT Lowest")
PYN = ["lowest = 100", "for student in range(5):", "    mark = int(input())", "    if mark < lowest:", "        lowest = mark", "print(lowest)"]


def anim_mm(var, start, better, sign):
    r = R([var, "Mark"]); best = start
    r.v[var] = best; r.f(f"<b>{var} starts at {start}</b>.", [0], [0], hl=[var], inp=Q)
    for i, m in enumerate(Q, 1):
        r.v["Mark"] = m; r.f(f"<b>INPUT Mark</b> reads {m}.", [2], [2], hl=["Mark"], inp=Q[i:])
        ok = better(m, best)
        r.f(f"Is {m} {sign} {best}?", [3], [3], inp=Q[i:], cond=[f"{m} {sign} {best}", ok])
        if ok:
            best = m; r.v[var] = best; r.f(f"Yes: <b>{var} ← {m}</b>.", [5], [4], hl=[var], inp=Q[i:])
    r.out.append(str(best)); r.f(f"<b>OUTPUT {var}</b> shows {best}.", [8], [5], inp=[])
    return r.js()


def anim_av():
    r = R(["Total", "Mark", "Average"]); t = 0; q = [6, 9, 3, 10]
    r.v["Total"] = 0; r.f("<b>Total starts at 0</b>.", [0], [0], hl=["Total"], inp=q)
    for i, m in enumerate(q, 1):
        t += m; r.v["Mark"], r.v["Total"] = m, t
        r.f(f"Read {m} and add it. Total = <b>{t}</b>.", [2, 3], [2, 3], hl=["Total"], inp=q[i:])
    r.v["Average"] = t / 4; r.f(f"After the loop: <b>{t} / 4 = {t / 4}</b>.", [5], [4], hl=["Average"], inp=[])
    r.out.append(str(t / 4)); r.f("Output the average.", [6], [5], inp=[])
    return r.js()


learn = '''  <h2>Three methods</h2>
  <div class="tw"><table class="t"><tr><th>Method</th><th>Before the loop</th><th>Inside the loop</th><th>After the loop</th></tr>
    <tr><td><span class="kw">Maximum</span></td><td>Highest ← 0 (or the first value)</td><td>IF Value &gt; Highest THEN Highest ← Value</td><td>OUTPUT Highest</td></tr>
    <tr><td><span class="kw">Minimum</span></td><td>Lowest ← 100 (or the first value)</td><td>IF Value &lt; Lowest THEN Lowest ← Value</td><td>OUTPUT Lowest</td></tr>
    <tr><td><span class="kw">Average</span></td><td>Total ← 0</td><td>Total ← Total + Value</td><td>OUTPUT Total / how many</td></tr></table></div>
  <div class="tip"><b class="h">King of the hill</b>The maximum variable is like a champion. Each new value challenges it, and only a winner takes its place.</div>
  <div class="warn"><b class="h">Start values matter</b>If Lowest starts at 0, no mark can ever be smaller, so the output is 0. If all values might be negative, Highest must not start at 0. When unsure, use the first value.</div>
'''
watch = '''  <h2>1 · Maximum</h2><div id="a1"></div>
  <h2>2 · Minimum</h2><div id="a2"></div>
  <h2>3 · Average</h2><div id="a3"></div>
'''
memorise = '''  <h2>Learn the shapes</h2>
  <div id="rc1" class="card"></div><div id="rc2" class="card"></div><div id="rc3" class="card"></div>
'''
explore = '''  <h2>Max, min and average lab</h2>
  <p>Type any numbers. Watch when Highest and Lowest change.</p>
  <div class="card"><div class="inrow"><input id="li" value="45 72 30 88 51" aria-label="Numbers"></div><div id="lt"></div></div>
'''
practise = '''  <h2>1 · Fill the gaps</h2>
  <div id="g1" class="card"></div><div id="g2" class="card"></div>
  <h2>2 · Work it out</h2>
  <div id="c1"></div>
  <h2>3 · Trace table</h2>
  <div id="tt1" class="card"></div>
  <h2>4 · Spot the error</h2>
  <div id="qz1"></div>
'''
real = (rw("Weather station", "Records the highest and lowest temperature of the day.", "two variables updated in one loop.")
        + rw("Game high score", "A new score replaces the high score only if it is bigger.", "IF Score > HighScore THEN HighScore ← Score.")
        + rw("Price comparison", "A website finds the cheapest flight.", "minimum: start high or with the first price.")
        + rw("Report card", "A school works out each student's average mark.", "total first, divide after the loop."))
exam = "".join([
    eq(1, "Write", 4, "Write pseudocode to input 12 rainfall amounts and output the highest.", "Rainfall cannot be negative.",
       mk(1, "Highest ← 0") + " " + mk(2, "loop 12 times with INPUT Rain") + " " + mk(3, "IF Rain > Highest THEN Highest ← Rain") + " " + mk(4, "OUTPUT Highest after the loop")
       + ac(["Highest ← 0", "FOR Month ← 1 TO 12", "    INPUT Rain", "    IF Rain > Highest", "      THEN", "        Highest ← Rain", "    ENDIF", "NEXT Month", "OUTPUT Highest"]), "Writing Rain ← Highest, the wrong way round."),
    eq(2, "Explain", 2, "A student writes <code>Lowest ← 0</code> to find the lowest of 10 exam marks. Explain the problem.", "Can any mark be below 0?",
       mk(1, "No mark is less than 0, so the condition is never true") + " " + mk(2, "so 0 would be output instead of the real lowest mark."), "Saying only \"it is wrong\"."),
    eq(3, "Write", 4, "Write pseudocode to input 6 times and output the average.", "Divide after NEXT.",
       mk(1, "Total ← 0") + " " + mk(2, "loop 6 times with INPUT Time") + " " + mk(3, "Total ← Total + Time") + " " + mk(4, "OUTPUT Total / 6 after the loop")
       + ac(["Total ← 0", "FOR Run ← 1 TO 6", "    INPUT Time", "    Total ← Total + Time", "NEXT Run", "OUTPUT Total / 6"]), "Dividing inside the loop."),
    eq(4, "Write", 4, "The array Height[1:50] is already filled. Write pseudocode to output the smallest height.", "Use the first element as the starting value.",
       mk(1, "Lowest ← Height[1]") + " " + mk(2, "FOR Index ← 2 TO 50") + " " + mk(3, "IF Height[Index] < Lowest THEN Lowest ← Height[Index]") + " " + mk(4, "OUTPUT Lowest")
       + ac(["Lowest ← Height[1]", "FOR Index ← 2 TO 50", "    IF Height[Index] < Lowest", "      THEN", "        Lowest ← Height[Index]", "    ENDIF", "NEXT Index", "OUTPUT Lowest"]), "Using INPUT when the array already holds the data."),
])
tipshtml = tips(["<b>Maximum uses &gt;, minimum uses &lt;.</b>", "Start Highest low and Lowest high, or use the <b>first value</b> for both.", "<b>Average = total ÷ count</b>, after the loop.", "Update the maximum from the value, not the value from the maximum."])

js = [anim("a1", "Maximum animation", "Finding the highest", PSM, PYM, anim_mm("Highest", 0, lambda a, b: a > b, ">")),
      anim("a2", "Minimum animation", "Finding the lowest", PSN, PYN, anim_mm("Lowest", 100, lambda a, b: a < b, "<")),
      anim("a3", "Average animation", "Average of 4 marks", ["Total ← 0", "FOR Student ← 1 TO 4", "    INPUT Mark", "    Total ← Total + Mark", "NEXT Student", "Average ← Total / 4", "OUTPUT Average"],
           ["total = 0", "for student in range(4):", "    mark = int(input())", "    total = total + mark", "average = total / 4", "print(average)"], anim_av()),
      r'''
recall($("#rc1"), { prompt: "Maximum", lines: ["[[2:Highest]] ← [[1:0]]", "[[3:FOR]] Count ← 1 [[3:TO]] 10", "    INPUT Value", "    [[2:IF]] Value [[1:>]] Highest", "      THEN", "        [[2:Highest]] ← [[2:Value]]", "    [[3:ENDIF]]", "NEXT Count", "[[3:OUTPUT]] Highest"] });
recall($("#rc2"), { prompt: "Minimum (values 0 to 100)", lines: ["[[2:Lowest]] ← [[1:100]]", "FOR Count ← 1 TO 10", "    INPUT Value", "    [[2:IF]] Value [[1:<]] Lowest", "      THEN", "        [[2:Lowest]] ← [[2:Value]]", "    [[3:ENDIF]]", "NEXT Count", "OUTPUT Lowest"] });
recall($("#rc3"), { prompt: "Average", lines: ["[[2:Total]] ← [[1:0]]", "FOR Count ← 1 TO 10", "    INPUT Value", "    Total ← [[2:Total]] + [[2:Value]]", "NEXT Count", "OUTPUT [[1:Total]] [[1:/]] [[2:10]]"] });
(() => { const go = () => { const a = nums($("#li").value); if (!a.length) { $("#lt").innerHTML = ""; return; } let h = a[0], l = a[0], t = 0; $("#lt").innerHTML = `<div class="tw"><table class="t"><tr><th>Value</th><th>Highest</th><th>Lowest</th><th>Total</th></tr>${a.map((n) => { const nh = n > h, nl = n < l; if (nh) h = n; if (nl) l = n; t += n; return `<tr><td>${n}</td><td>${h}${nh ? " ↑ new" : ""}</td><td>${l}${nl ? " ↓ new" : ""}</td><td>${t}</td></tr>`; }).join("")}</table></div><p><b>Average</b> = ${t} / ${a.length} = <b>${Lib.fmtN(t / a.length, 2)}</b></p>`; }; $("#li").oninput = go; go(); })();
gaps($("#g1"), { prompt: "a) Fastest race time (the smallest number).", lines: ["Fastest ← [[1000]]", "FOR Runner ← 1 TO 8", "    INPUT Time", "    IF Time [[<]] Fastest", "      THEN", "        Fastest ← [[Time]]", "    ENDIF", "NEXT Runner", "OUTPUT [[Fastest]]"] });
gaps($("#g2"), { prompt: "b) Average of 20 ages.", lines: ["Total ← [[0]]", "FOR Person ← 1 TO [[20]]", "    INPUT Age", "    Total ← [[Total]] + [[Age]]", "NEXT Person", "Average ← Total / [[20]]", "OUTPUT Average"] });
Lib.calc($("#c1"), { qs: [
  { q: "Maximum of 4, 19, 7, 12", a: 19, sol: "19." },
  { q: "Minimum of 4, 19, 7, 12", a: 4, sol: "4." },
  { q: "Average of 4, 19, 7, 10", a: 10, sol: "40 ÷ 4 = 10." },
  { q: "Lowest ← 0 is used by mistake for the marks 45, 60, 72. What is output?", a: 0, sol: "No mark is below 0." },
  { q: "Highest ← 0 is used for the temperatures -8, -3, -5. What is output?", a: 0, sol: "No value beats 0. Start with the first value instead." }] });
ttab($("#tt1"), { prompt: "Inputs: 7, 3, 11, 9. Only fill a cell when the value changes.", code: ["Highest ← 0", "Lowest ← 100", "FOR Count ← 1 TO 4", "    INPUT Num", "    IF Num > Highest", "      THEN", "        Highest ← Num", "    ENDIF", "    IF Num < Lowest", "      THEN", "        Lowest ← Num", "    ENDIF", "NEXT Count", "OUTPUT Highest, Lowest"], cols: ["Num", "Highest", "Lowest", "OUTPUT"],
  rows: [["", "=0", "=100", ""], ["7", "7", "7", ""], ["3", "", "3", ""], ["11", "11", "", ""], ["9", "", "", ""], ["", "", "", "11 3|11, 3"]], done: "9 changes neither." });
Lib.quiz($("#qz1"), { qs: [
  { q: "IF Mark < Highest THEN Highest ← Mark. What is wrong?", opts: ["< should be >", "Highest ← Mark is backwards", "Nothing", "It needs ELSE"], a: 0, why: "A maximum needs a bigger value to replace it." },
  { q: "IF Price < Cheapest THEN Price ← Cheapest. What is wrong?", opts: ["It should be Cheapest ← Price", "< should be >", "Nothing", "Cheapest should be 0"], a: 0, why: "Store the new price in Cheapest." },
  { q: "Average ← Total / 10 is inside the loop. The result is…", opts: ["Worked out again every pass, and only needed once at the end", "Impossible", "Always 0", "The maximum"], a: 0, why: "Put it after NEXT." }] });
Lib.cards($("#fc1"), { cards: [["Maximum", "The largest value."], ["Minimum", "The smallest value."], ["Average", "The total divided by the number of values."], ["Initial value", "The value a variable has before the loop starts."]] });
''']

page("sm3", "Maximum, Minimum and Average", "Finding the biggest, the smallest and the typical value.",
     "For a <b>maximum</b> or <b>minimum</b>, remember the best value so far and replace it when a better one arrives. For an <b>average</b>, total first, then divide.",
     learn, ex, watch, memorise, explore, practise, real, exam, tipshtml, js)
