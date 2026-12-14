"""7.3 resource: counting (slug ig-cs-counting)."""
from smk import *

ex = Ex()
ex.head("Start here: one value at a time", "No arrays. Read a value, ask a question about it, and add 1 if the answer is yes.")
ex.add("Count the passes", "5 test marks. How many are 50 or more?",
       ["Passes ← 0", "FOR Student ← 1 TO 5", "    INPUT Mark", "    IF Mark >= 50", "      THEN", "        Passes ← Passes + 1", "    ENDIF", "NEXT Student", "OUTPUT Passes"],
       ["passes = 0", "for student in range(5):", "    mark = int(input())", "    if mark >= 50:", "        passes = passes + 1", "print(passes)"], [70, 45, 50, 33, 91])
ex.add("Hot days", "How many days this week were over 30 degrees?",
       ["HotDays ← 0", "FOR Day ← 1 TO 7", "    INPUT Temp", "    IF Temp > 30", "      THEN", "        HotDays ← HotDays + 1", "    ENDIF", "NEXT Day", "OUTPUT HotDays"],
       ["hot_days = 0", "for day in range(7):", "    temp = int(input())", "    if temp > 30:", "        hot_days = hot_days + 1", "print(hot_days)"], [29, 31, 33, 30, 28, 34, 27])
ex.add("Count the yes votes", "A class of 6 answers Y or N.",
       ["Yes ← 0", "FOR Person ← 1 TO 6", "    INPUT Answer", '    IF Answer = "Y"', "      THEN", "        Yes ← Yes + 1", "    ENDIF", "NEXT Person", "OUTPUT Yes"],
       ["yes = 0", "for person in range(6):", "    answer = input()", '    if answer == "Y":', "        yes = yes + 1", "print(yes)"], ["Y", "N", "Y", "Y", "N", "Y"])
ex.add("Count the even numbers", "MOD 2 gives the remainder after dividing by 2. Even numbers leave 0.",
       ["Evens ← 0", "FOR Count ← 1 TO 6", "    INPUT Number", "    IF MOD(Number, 2) = 0", "      THEN", "        Evens ← Evens + 1", "    ENDIF", "NEXT Count", "OUTPUT Evens"],
       ["evens = 0", "for count in range(6):", "    number = int(input())", "    if number % 2 == 0:", "        evens = evens + 1", "print(evens)"], [3, 8, 10, 7, 2, 5])
ex.head("A little more")
ex.add("Two counters", "Count the children (under 18) and the adults.",
       ["Children ← 0", "Adults ← 0", "FOR Visitor ← 1 TO 5", "    INPUT Age", "    IF Age < 18", "      THEN", "        Children ← Children + 1", "      ELSE", "        Adults ← Adults + 1", "    ENDIF", "NEXT Visitor", "OUTPUT Children, Adults"],
       ["children = 0", "adults = 0", "for visitor in range(5):", "    age = int(input())", "    if age < 18:", "        children = children + 1", "    else:", "        adults = adults + 1", "print(children, adults)"], [12, 40, 17, 18, 9])
ex.add("How many were typed?", "Keep reading names until END. Count how many there were.",
       ["Count ← 0", "INPUT Name", 'WHILE Name <> "END" DO', "    Count ← Count + 1", "    INPUT Name", "ENDWHILE", "OUTPUT Count"],
       ["count = 0", "name = input()", 'while name != "END":', "    count = count + 1", "    name = input()", "print(count)"], ["Anh", "Ben", "Chi", "END"])
ex.add("Count the attempts", "How many tries did it take to type the PIN 4321?",
       ["Tries ← 0", "REPEAT", "    INPUT PIN", "    Tries ← Tries + 1", "UNTIL PIN = 4321", "OUTPUT Tries"],
       ["tries = 0", "while True:", "    pin = int(input())", "    tries = tries + 1", "    if pin == 4321:", "        break", "print(tries)"], [1111, 1234, 4321])
ex.head("Next step: counting in an array")
ex.add("Low stock", "Stock[1:5] holds how many of each item are left. Count the items below 10.",
       ["DECLARE Stock : ARRAY[1:5] OF INTEGER", "Stock ← [14, 3, 22, 9, 30]", "Low ← 0", "FOR Index ← 1 TO 5", "    IF Stock[Index] < 10", "      THEN", "        Low ← Low + 1", "    ENDIF", "NEXT Index", "OUTPUT Low"],
       ["stock = [14, 3, 22, 9, 30]", "low = 0", "for index in range(5):", "    if stock[index] < 10:", "        low = low + 1", "print(low)"])

PS = ex_ps = ["Passes ← 0", "FOR Student ← 1 TO 5", "    INPUT Mark", "    IF Mark >= 50", "      THEN", "        Passes ← Passes + 1", "    ENDIF", "NEXT Student", "OUTPUT Passes"]
PY = ["passes = 0", "for student in range(5):", "    mark = int(input())", "    if mark >= 50:", "        passes = passes + 1", "print(passes)"]


def a1():
    r = R(["Passes", "Student", "Mark"]); q = [70, 45, 50, 33, 91]; c = 0
    r.v["Passes"] = 0; r.f("<b>Passes starts at 0</b>.", [0], [0], hl=["Passes"], inp=q)
    for i, m in enumerate(q, 1):
        r.v["Student"], r.v["Mark"] = i, m
        r.f(f"<b>INPUT Mark</b> reads {m}.", [2], [2], hl=["Mark"], inp=q[i:])
        ok = m >= 50
        r.f(f"Is {m} at least 50?", [3], [3], inp=q[i:], cond=[f"{m} >= 50", ok])
        if ok:
            c += 1; r.v["Passes"] = c
            r.f(f"Yes, so <b>add 1</b>. Passes is now <b>{c}</b>.", [5], [4], hl=["Passes"], inp=q[i:])
    r.out.append(str(c)); r.f(f"<b>OUTPUT Passes</b> shows {c}.", [8], [5], inp=[])
    return r.js()


learn = anat(
    '<span class="a1">Passes ← 0</span>\n<span class="a2">FOR Student ← 1 TO 5</span>\n    INPUT Mark\n    <span class="a3">IF Mark >= 50</span>\n      THEN\n        <span class="a4">Passes ← Passes + 1</span>\n    ENDIF\n<span class="a2">NEXT Student</span>\n<span class="a5">OUTPUT Passes</span>',
    [("a1", "Start at 0", "before the loop."), ("a2", "Loop", "once for each value."), ("a3", "Ask a question", "about the value."),
     ("a4", "Add 1", "only when the answer is yes."), ("a5", "Output", "after the loop.")]) + '''
  <h2>Counting or totalling?</h2>
  <div class="tw"><table class="t"><tr><th></th><th>Counting</th><th>Totalling</th></tr>
    <tr><td>Question</td><td>How many?</td><td>How much altogether?</td></tr>
    <tr><td>Key line</td><td><code>Count ← Count + 1</code></td><td><code>Total ← Total + Mark</code></td></tr>
    <tr><td>Marks 70, 45, 50</td><td>3 marks</td><td>165</td></tr></table></div>
  <div class="tip"><b class="h">Check the boundary</b>"50 or more" is <code>&gt;= 50</code>. "Over 50" or "more than 50" is <code>&gt; 50</code>.</div>
'''

watch = '''  <h2>Counting passes</h2>
  <div id="a1"></div>
'''
memorise = '''  <h2>Learn the shape</h2>
  <p><b>"Zero, loop, input, IF, add one, output."</b></p>
  <div id="rc1" class="card"></div>
  <div id="o1" class="card"></div>
'''
explore = '''  <h2>Counter lab</h2>
  <p>Type some numbers, choose a test and see which ones are counted.</p>
  <div class="card"><div class="inrow"><input id="li" value="12 55 50 49 80 7" aria-label="Numbers"></div>
  <div class="inrow"><label>Count if number <select id="lop"><option>&gt;=</option><option>&gt;</option><option>&lt;</option><option>&lt;=</option><option>=</option></select></label><input id="lv" value="50" aria-label="Test value" style="width:6em"></div><div id="lt"></div></div>
'''
practise = '''  <h2>1 · Fill the gaps</h2>
  <div id="g1" class="card"></div><div id="g2" class="card"></div>
  <h2>2 · What is the count?</h2>
  <div id="c1"></div>
  <h2>3 · Trace table</h2>
  <div id="tt1" class="card"></div>
  <h2>4 · Spot the error</h2>
  <div id="qz1"></div>
'''
real = (rw("Election", "Each vote for a candidate adds 1 to that candidate's count.", "one counter per candidate, all starting at 0.")
        + rw("Car park", "A barrier counts each car that enters.", "Cars ← Cars + 1.")
        + rw("Quality check", "A factory counts the products that are too heavy.", "IF Weight > Limit THEN Count ← Count + 1.")
        + rw("Login security", "A system counts wrong password attempts and locks the account after 3.", "counting attempts inside a REPEAT or WHILE loop."))

exam = "".join([
    eq(1, "State", 2, "State the difference between counting and totalling.", "One adds 1.", mk(1, "Counting adds 1 each time something happens") + " " + mk(2, "totalling adds the values themselves."), "Giving only one half."),
    eq(2, "Write", 5, "Write pseudocode to input 20 ages and output how many are 65 or over.", "Zero, loop, input, IF, add one.",
       mk(1, "Count ← 0") + " " + mk(2, "FOR Person ← 1 TO 20") + " " + mk(3, "INPUT Age") + " " + mk(4, "IF Age >= 65 THEN Count ← Count + 1") + " " + mk(5, "OUTPUT Count after the loop")
       + ac(["Count ← 0", "FOR Person ← 1 TO 20", "    INPUT Age", "    IF Age >= 65", "      THEN", "        Count ← Count + 1", "    ENDIF", "NEXT Person", "OUTPUT Count"]),
       "Using > 65, which misses people aged exactly 65."),
    eq(3, "Identify", 2, "This should count the numbers below 0. Identify and correct two errors.", "Look at the start value and the key line.",
       mk(1, "Count ← 0 is needed instead of Count ← 1") + " " + mk(2, "Count ← Count + Number should be Count ← Count + 1"), "Changing the condition, which is already correct.",
       pre=qc(["Count ← 1", "FOR Item ← 1 TO 10", "    INPUT Number", "    IF Number < 0", "      THEN", "        Count ← Count + Number", "    ENDIF", "NEXT Item", "OUTPUT Count"])),
    eq(4, "Write", 6, "Write pseudocode to input 30 marks. Count the passes (50 or more) and the fails, and output both.", "Two counters.",
       mk(1, "Pass ← 0 and Fail ← 0") + " " + mk(2, "loop 30 times") + " " + mk(3, "INPUT Mark") + " " + mk(4, "IF Mark >= 50 THEN Pass ← Pass + 1") + " " + mk(5, "ELSE Fail ← Fail + 1") + " " + mk(6, "OUTPUT Pass, Fail after the loop")
       + ac(["Pass ← 0", "Fail ← 0", "FOR Count ← 1 TO 30", "    INPUT Mark", "    IF Mark >= 50", "      THEN", "        Pass ← Pass + 1", "      ELSE", "        Fail ← Fail + 1", "    ENDIF", "NEXT Count", "OUTPUT Pass, Fail"]),
       "Forgetting to set one of the counters to 0."),
])
tipshtml = tips(["<b>Count ← 0 before the loop.</b>", "<b>Count ← Count + 1</b> adds one, never the value.", "Use one counter for each thing you are counting.", "Read the wording: \"or more\" includes the boundary value.", "Output after the loop."])

js = [anim("a1", "Counting animation", "Counting passes", PS, PY, a1()), r'''
recall($("#rc1"), { lines: ["[[2:Count]] ← [[1:0]]", "[[1:FOR]] Item ← 1 [[1:TO]] 10", "    INPUT Number", "    [[2:IF]] Number > 100", "      [[2:THEN]]", "        Count ← [[1:Count]] + [[1:1]]", "    [[3:ENDIF]]", "[[1:NEXT]] [[3:Item]]", "[[2:OUTPUT]] [[3:Count]]"] });
const N4 = "    ";
Lib.order($("#o1"), { prompt: "Put the lines in order.", items: ["Count ← 0", "FOR Item ← 1 TO 10", N4 + "INPUT Number", N4 + "IF Number > 100", N4 + N4 + "THEN Count ← Count + 1", N4 + "ENDIF", "NEXT Item", "OUTPUT Count"], done: "Zero, loop, input, test, add one, output." });
(() => { const T = { ">=": (a, b) => a >= b, ">": (a, b) => a > b, "<": (a, b) => a < b, "<=": (a, b) => a <= b, "=": (a, b) => a === b };
  const go = () => { const a = nums($("#li").value), v = +$("#lv").value, op = $("#lop").value; let c = 0; $("#lt").innerHTML = `<div class="tw"><table class="t"><tr><th>Number</th><th>Test</th><th>Count</th></tr>${a.map((n) => { const y = T[op](n, v); if (y) c++; return `<tr><td>${n}</td><td>${n} ${Lib.esc(op)} ${v} is ${y ? "<b>TRUE</b>" : "FALSE"}</td><td>${c}</td></tr>`; }).join("")}</table></div><p><b>OUTPUT ${c}</b></p>`; };
  ["li", "lv", "lop"].forEach((i) => ($("#" + i).oninput = go)); go(); })();
gaps($("#g1"), { prompt: "a) Count the numbers over 100.", lines: ["Count ← [[0]]", "FOR Item ← 1 TO 10", "    INPUT Number", "    IF Number [[>]] 100", "      THEN", "        Count ← [[Count + 1|Count+1]]", "    [[ENDIF]]", "NEXT Item", "OUTPUT [[Count]]"] });
gaps($("#g2"), { prompt: "b) Count how many of 8 names are \"Sam\".", lines: ["Sams ← [[0]]", "FOR Person ← 1 TO [[8]]", "    [[INPUT]] Name", '    IF Name [[=]] "Sam"', "      THEN", "        Sams ← Sams + [[1]]", "    ENDIF", "NEXT Person", "OUTPUT Sams"] });
Lib.calc($("#c1"), { qs: [
  { q: "Count if >= 50. Inputs: 50, 49, 51, 80", a: 3, sol: "50, 51 and 80." },
  { q: "Count if > 50. Inputs: 50, 49, 51, 80", a: 2, sol: "51 and 80. 50 is not over 50." },
  { q: "Count if even. Inputs: 1, 2, 3, 4, 5, 6", a: 3, sol: "2, 4, 6." },
  { q: "Count if < 0. Inputs: -3, 0, 4, -1", a: 2, sol: "-3 and -1. 0 is not below 0." },
  { q: "Names typed: Lan, Huy, Mai, Tom, END. How many counted?", a: 4, sol: "END stops the loop and is not counted." }] });
ttab($("#tt1"), { prompt: "Inputs: 8, 15, 12, 4. Only fill Count when it changes.", code: ["Count ← 0", "FOR Item ← 1 TO 4", "    INPUT Number", "    IF Number > 10", "      THEN", "        Count ← Count + 1", "    ENDIF", "NEXT Item", "OUTPUT Count"], cols: ["Item", "Number", "Count", "OUTPUT"],
  rows: [["", "", "=0", ""], ["=1", "8", "", ""], ["=2", "15", "1", ""], ["=3", "12", "2", ""], ["=4", "4", "", ""], ["", "", "", "2"]], done: "Count only changes when the condition is TRUE." });
Lib.quiz($("#qz1"), { qs: [
  { q: "Count ← 1 before the loop. What goes wrong?", opts: ["The answer is one too big", "The answer is one too small", "Nothing", "The loop runs once less"], a: 0, why: "It has counted something that never happened." },
  { q: "Which line counts?", opts: ["Count ← Count + 1", "Count ← Count + Mark", "Count ← 1", "Mark ← Mark + 1"], a: 0, why: "Adding 1 each time." },
  { q: "Count ← 0 is inside the loop. The final count can only be…", opts: ["0 or 1", "Correct", "Always 0", "Too big"], a: 0, why: "It is reset on every pass." }] });
Lib.cards($("#fc1"), { cards: [["Counting", "Adding 1 to a count each time something happens."], ["Counter", "The variable that stores how many so far."], ["Condition", "A test that is TRUE or FALSE, such as Mark >= 50."], ["MOD", "The remainder after division. MOD(n, 2) = 0 means n is even."]] });
''']

page("sm2", "Counting", "Finding out how many, one at a time.",
     "Start a count at <b>0</b>. Each time something you are looking for turns up, <b>add 1</b>.",
     learn, ex, watch, memorise, explore, practise, real, exam, tipshtml, js)
