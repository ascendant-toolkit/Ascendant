"""Chapter 7 resource: FOR ... TO ... NEXT loops (slug ig-cs-for-loops)."""
from lp7k import *

PS1 = ["FOR Count ← 1 TO 4", "    OUTPUT Count * 2", "NEXT Count", 'OUTPUT "Done"']
PY1 = ["for count in range(1, 5):", "    print(count * 2)", 'print("Done")']
PS2 = ["Total ← 0", "FOR Count ← 1 TO 5", "    INPUT Number", "    Total ← Total + Number", "NEXT Count", "OUTPUT Total / 5"]
PY2 = ["total = 0", "for count in range(1, 6):", "    number = int(input())", "    total = total + number", "print(total / 5)"]
PS3 = ["FOR Count ← 10 TO 1 STEP -3", "    OUTPUT Count", "NEXT Count", 'OUTPUT "Lift off"']
PY3 = ["for count in range(10, 0, -3):", "    print(count)", 'print("Lift off")']

CHART = {"nodes": [
    {"id": "a", "k": "proc", "x": 190, "y": 30, "w": 180, "h": 40, "t": "Count ← 1"},
    {"id": "d", "k": "dec", "x": 190, "y": 125, "w": 190, "h": 74, "t": "Count <= 4 ?"},
    {"id": "b", "k": "io", "x": 190, "y": 222, "w": 190, "h": 40, "t": "OUTPUT Count * 2"},
    {"id": "u", "k": "proc", "x": 190, "y": 292, "w": 190, "h": 40, "t": "Count ← Count + 1"},
    {"id": "e", "k": "io", "x": 335, "y": 368, "w": 150, "h": 38, "t": 'OUTPUT "Done"'}],
    "lines": [[190, 50, 190, 88, "d"], [190, 162, 190, 202, "d"], [190, 242, 190, 272, "d"],
              [95, 292, 40, 292], [40, 292, 40, 125], [40, 125, 95, 125, "r"],
              [285, 125, 335, 125], [335, 125, 335, 349, "d"]],
    "labels": [[214, 186, "Yes"], [310, 115, "No"], [66, 282, "NEXT"]]}


def anim1():
    r = FR(["Count"])
    r.v["Count"] = 1
    r.f("a", "<b>FOR Count ← 1 TO 4</b> starts by setting the counter to the <b>start value</b>, 1. You never write this line yourself: FOR does it.", [0], [0], hl=["Count"])
    for c in range(1, 5):
        r.p = c
        r.f("d", f"Pass {c}. FOR checks for you: is Count still inside 1 TO 4? <b>{c} &lt;= 4</b>, so the body runs.", [0], [0], cond=(f"{c} <= 4", True))
        r.out.append(str(c * 2))
        r.f("b", f"The body: <b>OUTPUT Count * 2</b> shows {c} × 2 = <b>{c * 2}</b>.", [1], [1])
        r.v["Count"] = c + 1
        r.f("u", f"<b>NEXT Count</b> adds 1 to the counter for you. Count is now <b>{c + 1}</b>. Back up to the test.", [2], [0], hl=["Count"])
    r.p = 0
    r.f("d", "Count is 5. <b>5 &lt;= 4</b> is FALSE: the counter has gone past the end value, so the loop stops after exactly <b>4 passes</b>.", [0], [0], cond=("5 <= 4", False))
    r.out.append("Done")
    r.f("e", "The program carries on with the line after NEXT. The body ran 4 times because <b>4 − 1 + 1 = 4</b>.", [3], [2], note="4 passes", nc="t3")
    return r.js()


def anim2():
    r = R(["Count", "Number", "Total"]); q = [4, 7, 3, 9, 2]
    r.v["Total"] = 0; r.f("<b>Total ← 0</b>. A running total must start at 0, <b>before</b> the loop.", [0], [0], hl=["Total"], inp=list(q))
    t = 0
    for i, n in enumerate(q, 1):
        r.v["Count"] = i; r.f(f"Pass {i}: Count is <b>{i}</b>.", [1], [1], hl=["Count"], inp=q[i - 1:])
        r.v["Number"] = n; r.f(f"<b>INPUT Number</b>: {n} is typed in.", [2], [2], hl=["Number"], inp=q[i:])
        t += n; r.v["Total"] = t; r.f(f"<b>Total ← Total + Number</b>: {t - n} + {n} = <b>{t}</b>.", [3], [3], hl=["Total"], inp=q[i:])
    r.out.append(str(t / 5)); r.f(f"Count reached 5, the end value, so the loop is over. <b>OUTPUT Total / 5</b> = {t} / 5 = <b>{t / 5}</b>, the average.", [5], [4], note="5 inputs read, one per pass", nc="t3", inp=[])
    return r.js()


def anim3():
    r = R(["Count"])
    r.f("<b>STEP -3</b> makes the counter go <b>down</b> by 3 each time. The start (10) is bigger than the end (1).", [0], [0])
    for c in range(10, 0, -3):
        r.v["Count"] = c; r.out.append(str(c)); r.f(f"Count is <b>{c}</b>. OUTPUT {c}.", [1], [1], hl=["Count"])
        nxt = c - 3
        r.f(f"NEXT Count: {c} − 3 = <b>{nxt}</b>. " + ("Still not past 1, so go round again." if nxt >= 1 else f"{nxt} is past the end value 1, so the loop stops."), [2], [0], hl=["Count"], note=f"next value {nxt}", nc="t1" if nxt >= 1 else "t2")
    r.out.append("Lift off"); r.f("The body ran 4 times: 10, 7, 4, 1. With a step, count the values rather than using End − Start + 1.", [3], [2], note="4 passes", nc="t3")
    return r.js()


learn = anat(
    '<span class="a1">FOR</span> <span class="a2">Count</span> ← <span class="a3">1</span> <span class="a1">TO</span> <span class="a3">10</span>\n'
    '    <span class="a4">OUTPUT Count</span>\n'
    '<span class="a1">NEXT</span> <span class="a2">Count</span>',
    [("a1", "FOR ... TO ... NEXT", "are the three keywords. Every FOR loop has all three."),
     ("a2", "The counter", "(loop variable) is set and changed by the loop itself. The name after NEXT must match the name after FOR."),
     ("a3", "Start and end values", "Count takes every value from 1 up to and including 10."),
     ("a4", "The body", "is indented. It runs once for every value of the counter, so 10 times here.")]) + '''
  <h2>What a FOR loop is</h2>
  <p>A FOR loop is a <span class="kw">count-controlled loop</span>. You decide how many times it repeats <b>before it starts</b>. The <span class="kw">counter</span> begins at the start value, and each time <b>NEXT</b> is reached it goes up by 1 and the loop goes back to the top. When the counter passes the end value, the loop stops and the program carries on after NEXT.</p>
  <div id="cdA" class="code"></div>

  <h2>How many times?</h2>
  <div class="tw"><table class="t">
    <tr><th>Loop</th><th>Counter values</th><th>Passes</th></tr>
    <tr><td><code>FOR I ← 1 TO 10</code></td><td>1, 2, ... 10</td><td>10 − 1 + 1 = <b>10</b></td></tr>
    <tr><td><code>FOR I ← 0 TO 10</code></td><td>0, 1, ... 10</td><td>10 − 0 + 1 = <b>11</b></td></tr>
    <tr><td><code>FOR I ← 5 TO 8</code></td><td>5, 6, 7, 8</td><td>8 − 5 + 1 = <b>4</b></td></tr>
    <tr><td><code>FOR I ← 6 TO 2</code></td><td>none</td><td><b>0</b>: the start is already past the end</td></tr>
  </table></div>
  <div class="tip"><b class="h">The +1</b>Without a STEP, passes = End − Start + 1. Students often forget the +1: 1 TO 10 is 10 passes, but 0 TO 10 is 11.</div>

  <h2>STEP: jumps other than 1</h2>
  <p><b>STEP</b> goes at the end of the FOR line and sets how much the counter changes each time. A <b>negative step counts down</b>, and then the start must be bigger than the end.</p>
  <div id="cdB" class="code"></div>
  <div id="cdC" class="code"></div>
  <div class="warn"><b class="h">Counting down needs STEP -1</b><code>FOR Count ← 10 TO 1</code> on its own runs <b>zero</b> times, because 10 is already past 1 when counting up. Write <code>FOR Count ← 10 TO 1 STEP -1</code>.</div>

  <h2>Using the counter inside the body</h2>
  <p>The counter is a normal variable you can read inside the loop. That is how you make times tables, squares or numbered lines.</p>
  <div id="cdD" class="code"></div>
  <div class="warn"><b class="h">Read it, never change it</b>Do not write <code>Count ← Count + 1</code> inside a FOR loop. NEXT already does that, so the loop would skip values.</div>

  <h2>FOR with INPUT and a total</h2>
  <p>Put the <b>INPUT inside the loop</b> to read one value per pass. Set totals and counts to 0 <b>before</b> the loop, and output the result <b>after</b> NEXT.</p>
  <div id="cdE" class="code"></div>

  <h2>Pseudocode and Python side by side</h2>
  <div class="tw"><table class="t">
    <tr><th>Pseudocode</th><th>Python</th><th>Why the numbers differ</th></tr>
    <tr><td><code>FOR I ← 1 TO 10</code></td><td><code>for i in range(1, 11):</code></td><td>range stops <b>before</b> its end, so add 1</td></tr>
    <tr><td><code>FOR I ← 0 TO 20 STEP 5</code></td><td><code>for i in range(0, 21, 5):</code></td><td>the step is the third number</td></tr>
    <tr><td><code>FOR I ← 10 TO 1 STEP -1</code></td><td><code>for i in range(10, 0, -1):</code></td><td>counting down, subtract 1 from the end</td></tr>
    <tr><td><code>NEXT I</code></td><td>(no line)</td><td>Python ends the loop when the indentation ends</td></tr>
  </table></div>
'''

memorise = '''  <h2>Learn the shape</h2>
  <p>Say it as you write it: <b>"FOR counter gets start TO end, body, NEXT counter."</b> Three keywords, one arrow, the counter name twice.</p>
  <h2>1 · Fill the structure, harder each level</h2>
  <p>Output the numbers 1 to 10. Start at level 1; each level blanks out more. Finish with the blank page.</p>
  <div id="rc1" class="card"></div>
  <h2>2 · The STEP version</h2>
  <p>Output 10, 8, 6, 4, 2, 0.</p>
  <div id="rc2" class="card"></div>
  <h2>3 · The totalling pattern</h2>
  <p>Input 8 numbers and output their total. Learn this one: it comes up again and again.</p>
  <div id="rc3" class="card"></div>
  <h2>4 · Build it in order</h2>
  <div id="o1" class="card"></div>
  <div id="o2" class="card"></div>
'''

watch = '''  <h2>1 · A FOR loop as a flowchart</h2>
  <p>The flowchart shows what FOR hides: the counter is set, tested before every pass, and increased by NEXT.</p>
  <div id="aF1"></div>
  <h2>2 · Reading 5 numbers and finding the average</h2>
  <div id="aF2"></div>
  <h2>3 · Counting down with STEP -3</h2>
  <div id="aF3"></div>
'''

explore = '''  <h2>Lab 1 · FOR loop explorer</h2>
  <p>Set the start, end and step. Watch the counter values and the number of passes. Try a start bigger than the end, then fix it with a negative step.</p>
  <div class="card"><div id="s1"></div><div id="s2"></div><div id="s3"></div><div id="fcode"></div>
    <div class="chips" id="fchips"></div>
    <div class="readout"><div><small>Passes</small><strong id="fn"></strong></div><div><small>Last value</small><strong id="fl"></strong></div></div>
    <div class="verdict" id="fvd" aria-live="polite"></div></div>

  <h2>Lab 2 · Hit the target</h2>
  <p>Each target is the output of <code>OUTPUT Count</code> in a FOR loop. Set the start, end and step to make it.</p>
  <div class="card"><div class="inrow"><label for="tsel"><b>Target</b></label><select id="tsel"></select></div>
    <div id="t1"></div><div id="t2"></div><div id="t3"></div><div id="tcode"></div>
    <div class="readout"><div><small>Target</small><strong id="tt" style="font-size:1rem"></strong></div><div><small>Your loop</small><strong id="ty" style="font-size:1rem"></strong></div></div>
    <div class="verdict" id="tvd" aria-live="polite"></div></div>

  <h2>Lab 3 · What the body does with the counter</h2>
  <p>Pick what is output on each pass and see the table the loop makes.</p>
  <div class="card"><div class="inrow"><label for="bsel"><b>OUTPUT</b></label><select id="bsel"></select></div><div id="b1"></div><div id="bcode"></div><div id="btab"></div></div>
'''

practise = '''  <h2>1 · Fill the gaps</h2>
  <div id="g1" class="card"></div><div id="g2" class="card"></div><div id="g3" class="card"></div>
  <div id="g4" class="card"></div><div id="g5" class="card"></div><div id="g6" class="card"></div>
  <h2>2 · How many passes?</h2>
  <div id="c1"></div>
  <h2>3 · Predict the output</h2>
  <p>Type the output with spaces between values. Spaces and capitals do not matter.</p>
  <div id="c2"></div>
  <h2>4 · Complete the trace tables</h2>
  <div id="tt1" class="card"></div>
  <div id="tt2" class="card"></div>
  <h2>5 · Spot the error</h2>
  <div id="qz1"></div>
  <h2>6 · Is FOR the right loop?</h2>
  <div id="cl1" class="card"></div>
  <h2>7 · Pseudocode to Python</h2>
  <div id="m1" class="card"></div>
'''

real = '''  <h2>When FOR is the right choice</h2>
  <p>Use FOR whenever the program <b>knows how many times</b> to repeat before the loop starts. That number can be fixed (12 months) or held in a variable (the number of students the user typed in), as long as it is known when the loop begins.</p>
  <div class="why2">
    <div class="card"><h4>A fixed number of inputs</h4><p>Read the marks for a class of 30. <code>FOR Student ← 1 TO 30</code></p></div>
    <div class="card"><h4>A table or a sequence</h4><p>Times tables, square numbers, a row of 20 stars: the counter makes each line.</p></div>
    <div class="card"><h4>Every item in a list</h4><p>Check each of the 7 days of rainfall in an array: <code>FOR Day ← 1 TO 7</code>.</p></div>
    <div class="card"><h4>Not for unknown counts</h4><p>"Until the password is right" or "until the user types −1" has no known count. Use WHILE or REPEAT.</p></div>
  </div>
''' + (rw("A class register", "The teacher's app shows each of the 28 names on the register in turn and records present or absent.", "FOR Student ← 1 TO 28, because the class size is known before the loop starts.")
       + rw("Printing certificates", "A school prints one certificate for each of the 150 students in a year group, with the student's number on it.", "the counter is used inside the body to print the number.")
       + rw("A times-table quiz", "A revision app asks exactly 10 questions, then shows the score.", "FOR Question ← 1 TO 10 with a counter of correct answers set to 0 before the loop.")
       + rw("Animation frames", "A 5-second animation at 60 frames a second draws 300 frames, one after another.", "FOR Frame ← 1 TO 300: the length is known in advance.")
       + rw("A countdown timer", "A rocket launch display counts 10, 9, 8 ... 1 and then shows Lift off.", "a negative STEP: FOR Second ← 10 TO 1 STEP -1."))

ex = [
    eq(1, "Explain", 2, "A program inputs 25 temperatures. Explain why a FOR loop is suitable.", "Say what is special about the number of repeats.",
       mk(1, "The number of repeats is known in advance / fixed at 25") + " " + mk(2, "so a count-controlled loop can repeat exactly 25 times, with the counter changed automatically."),
       "Saying \"FOR loops are easier\". Link the answer to the known number of repeats."),
    eq(2, "Write", 3, "Write pseudocode to output the 5 times table from 5 × 1 to 5 × 12, one line at a time, for example <code>5 x 3 = 15</code>.", "The counter supplies the number being multiplied.",
       mk(1, "FOR Count ← 1 TO 12") + " " + mk(2, "OUTPUT \"5 x \", Count, \" = \", 5 * Count") + " " + mk(3, "NEXT Count")
       + ac(["FOR Count ← 1 TO 12", '    OUTPUT "5 x ", Count, " = ", 5 * Count', "NEXT Count"]),
       "Writing 12 separate OUTPUT lines. The question expects a loop."),
    eq(3, "Complete", 4, "Complete a trace table for this algorithm and give the output.", "Total changes on every pass; OUTPUT is inside the loop here.",
       mk(1, "Count: 2, 4, 6, 8") + " " + mk(2, "Total: 0, 2, 6, 12, 20") + " " + mk(3, "Output on each pass") + " " + mk(4, "Output 2, 6, 12, 20"),
       "Missing the last pass. 8 is the end value and is included.",
       pre=qc(["Total ← 0", "FOR Count ← 2 TO 8 STEP 2", "    Total ← Total + Count", "    OUTPUT Total", "NEXT Count"])),
    eq(4, "Write", 5, "Write pseudocode to input 10 numbers, then output their total and their average.", "Total before, INPUT inside, outputs after.",
       mk(1, "Total ← 0 before the loop") + " " + mk(2, "FOR Count ← 1 TO 10 ... NEXT Count") + " " + mk(3, "INPUT Number inside the loop") + " " + mk(4, "Total ← Total + Number inside the loop") + " " + mk(5, "OUTPUT Total and Total / 10 after the loop")
       + ac(["Total ← 0", "FOR Count ← 1 TO 10", "    INPUT Number", "    Total ← Total + Number", "NEXT Count", "OUTPUT Total", "OUTPUT Total / 10"]),
       "Putting the averages inside the loop, so ten averages are output."),
    eq(5, "Identify", 4, "This algorithm should input 20 marks and output the average mark. Identify and correct the four errors.", "Check every line: assignment arrows, which variable is added, the counter name and the divisor.",
       mk(1, "Line 1: Total = 0 should be Total ← 0") + " " + mk(2, "Line 4: Total + Count should be Total + Mark") + " " + mk(3, "Line 5: NEXT Mark should be NEXT Count") + " " + mk(4, "Line 6: / 30 should be / 20"),
       "Correcting one error by adding another. Rewrite each line in full.",
       pre=qc(["Total = 0", "FOR Count ← 1 TO 20", "    INPUT Mark", "    Total ← Total + Count", "NEXT Mark", "OUTPUT Total / 30"])),
    eq(6, "Write", 3, "Write pseudocode using a FOR loop to output the even numbers from 20 down to 2.", "Counting down needs a negative STEP.",
       mk(1, "FOR Count ← 20 TO 2") + " " + mk(2, "STEP -2") + " " + mk(3, "OUTPUT Count ... NEXT Count")
       + ac(["FOR Count ← 20 TO 2 STEP -2", "    OUTPUT Count", "NEXT Count"]),
       "Leaving out STEP, so the loop runs zero times."),
    eq(7, "State", 2, "State how many times the body of <code>FOR X ← 5 TO 17 STEP 3</code> runs, and the values X takes.", "List the values; do not use End − Start + 1 with a step.",
       mk(1, "X takes 5, 8, 11, 14, 17") + " " + mk(2, "so the body runs 5 times."),
       "Using 17 − 5 + 1 = 13. That only works for a step of 1."),
    eq(8, "Write", 6, "Write pseudocode to input the heights of 30 students in cm. Count how many are taller than 150 cm and find the tallest height. Output both.", "Set the counter and the largest before the loop; IF statements go inside.",
       mk(1, "Count ← 0 and Tallest ← 0 before the loop") + " " + mk(2, "FOR Student ← 1 TO 30 ... NEXT") + " " + mk(3, "INPUT Height inside") + " " + mk(4, "IF Height > 150 THEN Count ← Count + 1") + " " + mk(5, "IF Height > Tallest THEN Tallest ← Height") + " " + mk(6, "OUTPUT Count and Tallest after the loop")
       + ac(["Count ← 0", "Tallest ← 0", "FOR Student ← 1 TO 30", "    INPUT Height", "    IF Height > 150", "      THEN", "        Count ← Count + 1", "    ENDIF", "    IF Height > Tallest", "      THEN", "        Tallest ← Height", "    ENDIF", "NEXT Student", "OUTPUT Count, Tallest"]),
       "Using one IF ... ELSE for both jobs. They are separate checks."),
    eq(9, "Explain", 2, "A program must keep asking for a password until the correct one is entered. Explain why a FOR loop is not suitable.", "What would the end value be?",
       mk(1, "The number of attempts is not known in advance") + " " + mk(2, "so a condition-controlled loop (REPEAT ... UNTIL or WHILE) is needed."),
       "Saying FOR loops cannot use INPUT. They can; the problem is the unknown count."),
]

tipshtml = tips([
    "<b>FOR ... TO ... NEXT.</b> Three keywords, and the counter name after FOR and after NEXT must match.",
    "<b>Passes = End − Start + 1</b> when there is no STEP. With a STEP, list the values.",
    "<b>Counting down needs a negative STEP.</b> FOR 10 TO 1 alone runs zero times.",
    "<b>Never change the counter inside the loop.</b> NEXT does it.",
    "<b>Totals and counts start at 0 before the loop.</b> Output the result after NEXT.",
    "<b>Use FOR only when the number of repeats is known when the loop starts.</b>",
])

page7("lp7a", "FOR ... TO ... NEXT Loops", "Count-controlled loops in pseudocode: the structure, the counter, STEP, and lots of practice.",
      "A <b>FOR</b> loop repeats a block a <b>known number of times</b>. A counter starts at one value, goes up (or down) on each pass, and the loop stops when the counter passes the end value.",
      dict(learn=learn, memorise=memorise, watch=watch, explore=explore, practise=practise, real=real, exam="".join(ex), tips=tipshtml))

js = [f'''
const PS1 = {J(PS1)}, PY1 = {J(PY1)}, PS2 = {J(PS2)}, PY2 = {J(PY2)}, PS3 = {J(PS3)}, PY3 = {J(PY3)};
flow($("#aF1"), {{ label: "FOR loop flowchart", pseudo: PS1, py: PY1, chart: {J(CHART)}, frames: {anim1()} }});
tr($("#aF2"), {{ label: "FOR loop with input", title: "Average of 5 numbers", pseudo: PS2, py: PY2, frames: {anim2()} }});
tr($("#aF3"), {{ label: "FOR loop with STEP -3", title: "STEP -3", pseudo: PS3, py: PY3, frames: {anim3()} }});
Lib.codePanel($("#cdA"), {{ pseudo: ["FOR Count ← 1 TO 10", "    OUTPUT Count", "NEXT Count"], py: ["for count in range(1, 11):", "    print(count)"] }});
Lib.codePanel($("#cdB"), {{ pseudo: ["FOR Count ← 0 TO 20 STEP 5", "    OUTPUT Count", "NEXT Count", "// 0 5 10 15 20"], py: ["for count in range(0, 21, 5):", "    print(count)", "# 0 5 10 15 20"] }});
Lib.codePanel($("#cdC"), {{ pseudo: ["FOR Count ← 5 TO 1 STEP -1", "    OUTPUT Count", "NEXT Count", "// 5 4 3 2 1"], py: ["for count in range(5, 0, -1):", "    print(count)", "# 5 4 3 2 1"] }});
Lib.codePanel($("#cdD"), {{ pseudo: ["FOR Row ← 1 TO 12", '    OUTPUT Row, " x 7 = ", Row * 7', "NEXT Row"], py: ["for row in range(1, 13):", '    print(row, "x 7 =", row * 7)'] }});
Lib.codePanel($("#cdE"), {{ pseudo: PS2, py: PY2 }});
''', f'''
/* ---------- Memorise ---------- */
recall($("#rc1"), {{ lines: ["[[1:FOR]] Count [[2:←]] [[3:1]] [[1:TO]] [[3:10]]", "    [[3:OUTPUT]] [[3:Count]]", "[[1:NEXT]] [[2:Count]]"] }});
recall($("#rc2"), {{ lines: ["[[1:FOR]] Count [[2:←]] [[3:10]] [[1:TO]] [[3:0]] [[1:STEP]] [[2:-2]]", "    [[3:OUTPUT]] Count", "[[1:NEXT]] [[2:Count]]"] }});
recall($("#rc3"), {{ lines: ["[[2:Total]] ← [[1:0]]", "[[3:FOR]] Count ← 1 [[3:TO]] [[1:8]]", "    [[2:INPUT]] Number", "    Total ← [[1:Total]] + [[2:Number]]", "[[3:NEXT]] [[3:Count]]", "[[2:OUTPUT]] [[1:Total]]"] }});
const N4 = "\\u00a0\\u00a0\\u00a0\\u00a0";
Lib.order($("#o1"), {{ prompt: "Put the lines in order to output the average of 10 numbers.", items: ["Total ← 0", "FOR Count ← 1 TO 10", N4 + "INPUT Number", N4 + "Total ← Total + Number", "NEXT Count", "OUTPUT Total / 10"], done: "Set up, loop, body, NEXT, then output." }});
Lib.order($("#o2"), {{ prompt: "Put the lines in order for a countdown from 5.", items: ['OUTPUT "Get ready"', "FOR Count ← 5 TO 1 STEP -1", N4 + "OUTPUT Count", "NEXT Count", 'OUTPUT "Go!"'], done: "A negative STEP counts down." }});
''', r'''
/* ---------- Explore ---------- */
const STEPS = [-3, -2, -1, 1, 2, 3];
const vals = (s, e, st) => { const v = []; if (st > 0) for (let i = s; i <= e && v.length < 60; i += st) v.push(i); else for (let i = s; i >= e && v.length < 60; i += st) v.push(i); return v; };
const hdr = (s, e, st) => `FOR Count ← ${s} TO ${e}${st !== 1 ? " STEP " + st : ""}`;
const pyr = (s, e, st) => `for count in range(${s}, ${e + (st > 0 ? 1 : -1)}${st !== 1 ? ", " + st : ""}):`;
(() => {
  let a, b, c;
  const upd = () => {
    if (!a || !b || !c) return; const s = a.get(), e = b.get(), st = STEPS[c.get()], v = vals(s, e, st);
    Lib.codePanel($("#fcode"), { pseudo: [hdr(s, e, st), "    OUTPUT Count", "NEXT Count"], py: [pyr(s, e, st), "    print(count)"] });
    $("#fchips").innerHTML = v.map((x) => `<span>${x}</span>`).join("") || "<em>no values: the body never runs</em>";
    $("#fn").textContent = v.length; $("#fl").textContent = v.length ? v[v.length - 1] : "–";
    $("#fvd").innerHTML = !v.length ? (st > 0 && s > e ? `Counting up from ${s} can never reach ${e}, so the body runs <b>0 times</b>. Try a negative step.` : `Counting down from ${s} can never reach ${e}, so the body runs <b>0 times</b>.`)
      : Math.abs(st) === 1 ? `Passes = |${e} − ${s}| + 1 = <b>${v.length}</b>.` : `With STEP ${st}, list the values: <b>${v.length}</b> passes.${v[v.length - 1] !== e ? ` The counter never equals ${e}; it stops at ${v[v.length - 1]} because the next value would go past.` : ""}`;
  };
  a = Lib.slider($("#s1"), { id: "fs", label: "Start ", min: -5, max: 20, value: 1, onInput: upd });
  b = Lib.slider($("#s2"), { id: "fe", label: "End ", min: -5, max: 20, value: 10, onInput: upd });
  c = Lib.slider($("#s3"), { id: "ft", label: "Step ", min: 0, max: 5, value: 3, fmt: (i) => STEPS[i], onInput: upd });
  upd();
})();
(() => {
  const T = ["1 2 3 4 5 6", "2 4 6 8 10", "10 9 8 7 6", "3 6 9 12 15", "0 5 10 15 20", "9 7 5 3 1", "20 17 14 11"];
  $("#tsel").innerHTML = T.map((t, i) => `<option value="${i}">${t}</option>`).join("");
  let a, b, c;
  const upd = () => {
    if (!a || !b || !c) return; const s = a.get(), e = b.get(), st = STEPS[c.get()], y = vals(s, e, st).join(" "), t = T[+$("#tsel").value];
    Lib.codePanel($("#tcode"), { pseudo: [hdr(s, e, st), "    OUTPUT Count", "NEXT Count"], py: [pyr(s, e, st), "    print(count)"] });
    $("#tt").textContent = t; $("#ty").textContent = y || "(nothing)";
    const ok = y === t; $("#tvd").innerHTML = ok ? "✓ Target hit. Pick another target." : "Not yet. Check the first value, the last value and the gap between values.";
    $("#tvd").style.borderColor = ok ? "var(--good)" : "";
  };
  a = Lib.slider($("#t1"), { id: "ts", label: "Start ", min: 0, max: 20, value: 1, onInput: upd });
  b = Lib.slider($("#t2"), { id: "te", label: "End ", min: 0, max: 20, value: 5, onInput: upd });
  c = Lib.slider($("#t3"), { id: "tst", label: "Step ", min: 0, max: 5, value: 3, fmt: (i) => STEPS[i], onInput: upd });
  $("#tsel").onchange = upd; upd();
})();
(() => {
  const E = [["Count", (c) => c, "count"], ["Count * 2", (c) => c * 2, "count * 2"], ["Count * Count", (c) => c * c, "count * count"], ["Count * 2 - 1", (c) => c * 2 - 1, "count * 2 - 1"], ["10 - Count", (c) => 10 - c, "10 - count"], ["Count MOD 3", (c) => c % 3, "count % 3"]];
  $("#bsel").innerHTML = E.map((e, i) => `<option value="${i}">${e[0]}</option>`).join("");
  let a;
  const upd = () => { if (!a) return; const n = a.get(), e = E[+$("#bsel").value];
    Lib.codePanel($("#bcode"), { pseudo: [`FOR Count ← 1 TO ${n}`, `    OUTPUT ${e[0]}`, "NEXT Count"], py: [`for count in range(1, ${n + 1}):`, `    print(${e[2]})`] });
    $("#btab").innerHTML = `<div class="tw"><table class="t"><tr><th>Count</th>${Array.from({ length: n }, (_, i) => `<td>${i + 1}</td>`).join("")}</tr><tr><th>Output</th>${Array.from({ length: n }, (_, i) => `<td><b>${e[1](i + 1)}</b></td>`).join("")}</tr></table></div>`; };
  a = Lib.slider($("#b1"), { id: "be", label: "End value ", min: 1, max: 12, value: 6, onInput: upd });
  $("#bsel").onchange = upd; upd();
})();
''', r'''
/* ---------- Practise ---------- */
gaps($("#g1"), { prompt: "a) Output the numbers 1 to 10.", lines: ["FOR [[Count]] ← 1 [[TO]] 10", "    OUTPUT Count", "[[NEXT]] Count"] });
gaps($("#g2"), { prompt: "b) Output 10, 8, 6, 4, 2, 0.", lines: ["FOR Count ← [[10]] TO [[0]] [[STEP]] [[-2]]", "    OUTPUT Count", "NEXT [[Count]]"] });
gaps($("#g3"), { prompt: "c) Input 8 numbers and output the total.", lines: ["Total ← [[0]]", "FOR Count ← 1 TO [[8]]", "    [[INPUT]] Number", "    Total ← [[Total]] + Number", "[[NEXT]] Count", "OUTPUT [[Total]]"] });
gaps($("#g4"), { prompt: "d) Output the 7 times table up to 7 × 12.", lines: ["FOR Row ← 1 TO [[12]]", '    OUTPUT "7 x ", [[Row]], " = ", [[7 * Row|Row * 7|7*Row|Row*7]]', "NEXT [[Row]]"] });
gaps($("#g5"), { prompt: "e) Output the square numbers 1, 4, 9, 16, 25.", lines: ["FOR N ← [[1]] TO [[5]]", "    OUTPUT [[N * N|N*N|N ^ 2|N^2]]", "NEXT N"] });
gaps($("#g6"), { prompt: "f) Input 30 marks and count how many are 50 or more.", lines: ["Passes ← 0", "FOR Student ← 1 TO [[30]]", "    INPUT Mark", "    IF Mark [[>=]] 50", "      THEN", "        Passes ← [[Passes + 1|Passes+1]]", "    [[ENDIF]]", "NEXT [[Student]]", "OUTPUT Passes"] });
const cq = (l) => `<span class="cq">${l.map(Lib.esc).join("\n")}</span>`;
Lib.calc($("#c1"), { qs: [
  { q: "FOR I ← 1 TO 10", a: 10, hint: "End − Start + 1.", sol: "10 − 1 + 1 = 10." },
  { q: "FOR I ← 0 TO 10", a: 11, hint: "0 counts as a value.", sol: "10 − 0 + 1 = 11." },
  { q: "FOR I ← 5 TO 12", a: 8, hint: "End − Start + 1.", sol: "12 − 5 + 1 = 8." },
  { q: "FOR I ← 1 TO 20 STEP 5", a: 4, hint: "List the values.", sol: "1, 6, 11, 16. The next would be 21, past 20. So 4." },
  { q: "FOR I ← 10 TO 1 STEP -1", a: 10, hint: "Counting down, same idea.", sol: "10, 9, ... 1 is 10 values." },
  { q: "FOR I ← 2 TO 2", a: 1, hint: "Start and end are the same.", sol: "Just 2, so 1 pass." },
  { q: "FOR I ← 7 TO 3", a: 0, hint: "No STEP means counting up.", sol: "7 is already past 3, so 0 passes." },
  { q: "FOR I ← 0 TO 100 STEP 10", a: 11, hint: "0, 10, 20 ...", sol: "0, 10, ... 100 is 11 values." },
  { q: "FOR I ← 3 TO 30 STEP 3", a: 10, hint: "3, 6, 9 ...", sol: "3 to 30 in threes is 10 values." }] });
Lib.calc($("#c2"), { qs: [
  { q: cq(["FOR X ← 1 TO 3", "    OUTPUT X * 10", "NEXT X"]), t: ["102030", "10,20,30"], ph: "output", hint: "X is 1, then 2, then 3.", sol: "10 20 30" },
  { q: cq(["FOR X ← 5 TO 1 STEP -2", "    OUTPUT X", "NEXT X"]), t: ["531", "5,3,1"], ph: "output", hint: "Start at 5 and take 2 off each time.", sol: "5 3 1" },
  { q: cq(["FOR X ← 1 TO 4", "    OUTPUT X MOD 2", "NEXT X"]), t: ["1010", "1,0,1,0"], ph: "output", hint: "MOD 2 gives the remainder after dividing by 2.", sol: "1 0 1 0" },
  { q: cq(["Total ← 0", "FOR X ← 1 TO 4", "    Total ← Total + X", "NEXT X", "OUTPUT Total"]), a: 10, hint: "1 + 2 + 3 + 4.", sol: "10. The OUTPUT is after NEXT, so only the final total is shown." },
  { q: cq(["FOR X ← 1 TO 3", '    OUTPUT "Hi"', "NEXT X"]), t: ["HIHIHI", "HI,HI,HI"], ph: "output", hint: "The body does not use X.", sol: "Hi Hi Hi" },
  { q: cq(["Answer ← 1", "FOR X ← 1 TO 4", "    Answer ← Answer * 2", "NEXT X", "OUTPUT Answer"]), a: 16, hint: "Double 1 four times.", sol: "1 → 2 → 4 → 8 → 16." },
  { q: cq(["FOR X ← 2 TO 10 STEP 4", "    OUTPUT X", "NEXT X"]), t: ["2610", "2,6,10"], ph: "output", hint: "2, then add 4.", sol: "2 6 10" },
  { q: cq(["FOR X ← 1 TO 6", "    IF X MOD 2 = 0", "      THEN", "        OUTPUT X", "    ENDIF", "NEXT X"]), t: ["246", "2,4,6"], ph: "output", hint: "Only even values are output.", sol: "2 4 6" },
  { q: cq(["Count ← 0", "FOR X ← 1 TO 20", "    IF X > 15", "      THEN", "        Count ← Count + 1", "    ENDIF", "NEXT X", "OUTPUT Count"]), a: 5, hint: "How many of 1 to 20 are above 15?", sol: "16, 17, 18, 19, 20: 5." }] });
ttab($("#tt1"), { prompt: "a) Fill in each row. Total starts at 0.", code: ["Total ← 0", "FOR Count ← 1 TO 4", "    Total ← Total + Count * 2", "NEXT Count", "OUTPUT Total"], cols: ["Count", "Total", "OUTPUT"],
  rows: [["", "=0", ""], ["1", "2", ""], ["2", "6", ""], ["3", "12", ""], ["4", "20", ""], ["", "", "20"]], done: "OUTPUT is after NEXT, so it happens once, at the end." });
ttab($("#tt2"), { prompt: "b) The inputs are 4, 9, 2, 11, 7. Only fill Big when it changes.", code: ["Big ← 0", "FOR Count ← 1 TO 5", "    INPUT Num", "    IF Num > Big", "      THEN", "        Big ← Num", "    ENDIF", "NEXT Count", "OUTPUT Big"], cols: ["Count", "Num", "Big", "OUTPUT"],
  rows: [["", "", "=0", ""], ["=1", "4", "4", ""], ["2", "9", "9", ""], ["3", "2", "", ""], ["4", "11", "11", ""], ["5", "7", "", ""], ["", "", "", "11"]], done: "This is the largest-value pattern from 7.3." });
Lib.quiz($("#qz1"), { qs: [
  { q: "What is wrong?" + cq(["FOR Count ← 1 TO 10", "    OUTPUT Count", "NEXT Number"]), opts: ["NEXT must name the counter: NEXT Count", "TO should be UNTIL", "OUTPUT needs brackets", "Nothing"], a: 0, why: "The variable after NEXT must match the one after FOR." },
  { q: "What is wrong?" + cq(["FOR Count = 1 TO 5", "    OUTPUT Count", "NEXT Count"]), opts: ["= should be the assignment arrow ←", "5 should be 6", "Count should be lower case", "Nothing"], a: 0, why: "Pseudocode uses ← to give the counter its start value." },
  { q: "This should output 1 to 10. What is wrong?" + cq(["FOR Count ← 1 TO 9", "    OUTPUT Count", "NEXT Count"]), opts: ["The end value should be 10", "The start should be 0", "It needs STEP 1", "Nothing"], a: 0, why: "TO includes the end value, so 1 TO 10 outputs 1 to 10." },
  { q: "This should count down 10 to 1. What is wrong?" + cq(["FOR Count ← 10 TO 1", "    OUTPUT Count", "NEXT Count"]), opts: ["It needs STEP -1, otherwise it runs 0 times", "10 and 1 are the wrong way round", "NEXT should be ENDFOR", "Nothing"], a: 0, why: "Without a step the counter goes up, and 10 is already past 1." },
  { q: "This should total 5 inputs. What is wrong?" + cq(["FOR Count ← 1 TO 5", "    Total ← 0", "    INPUT Num", "    Total ← Total + Num", "NEXT Count"]), opts: ["Total ← 0 must go before the loop", "INPUT must go before the loop", "The loop should be 0 TO 5", "Nothing"], a: 0, why: "Inside the loop Total is reset to 0 on every pass." },
  { q: "Why does this only output 1, 3, 5?" + cq(["FOR Count ← 1 TO 6", "    OUTPUT Count", "    Count ← Count + 1", "NEXT Count"]), opts: ["The counter is changed inside the loop as well as by NEXT", "TO 6 should be TO 3", "OUTPUT is in the wrong place", "FOR always skips values"], a: 0, why: "Never change the counter yourself; NEXT already adds 1." }] });
Lib.classify($("#cl1"), { prompt: "Drag each task: is a FOR loop the right choice?", buckets: [{ label: "FOR fits (count known)" }, { label: "Not FOR (count unknown)" }], items: [
  { text: "Output the 9 times table up to 9 × 12", b: 0 }, { text: "Input the marks of 32 students", b: 0 }, { text: "Print 100 raffle tickets", b: 0 },
  { text: "Add up the numbers 1 to 1000", b: 0 }, { text: "Draw a row of 20 stars", b: 0 }, { text: "Check each of the 7 days of rainfall", b: 0 },
  { text: "Ask for a password until it is correct", b: 1 }, { text: "Add numbers until the user types −1", b: 1 }, { text: "Keep a game running while the player has lives", b: 1 }, { text: "Roll a dice until it lands on 6", b: 1 }],
  done: "If you can say the number of repeats before the loop starts, use FOR." });
Lib.match($("#m1"), { prompt: "Match each pseudocode loop to its Python range.", pairs: [["FOR I ← 1 TO 10", "range(1, 11)"], ["FOR I ← 0 TO 9", "range(0, 10)"], ["FOR I ← 2 TO 20 STEP 2", "range(2, 21, 2)"], ["FOR I ← 10 TO 1 STEP -1", "range(10, 0, -1)"], ["FOR I ← 5 TO 15 STEP 5", "range(5, 16, 5)"]], done: "Python's range stops before its end value." });
Lib.cards($("#fc1"), { cards: [
  ["Count-controlled loop", "A loop that repeats a set number of times, known before it starts. FOR is the count-controlled loop."],
  ["Counter (loop variable)", "The variable after FOR. The loop sets it to the start value and NEXT changes it on each pass."],
  ["Start value", "The first value the counter takes."],
  ["End value", "The last value the counter can take. It is included."],
  ["STEP", "How much the counter changes on each pass. A negative step counts down."],
  ["NEXT", "Ends the body, changes the counter and sends the program back to the top of the loop."],
  ["Body", "The indented lines inside the loop that are repeated."],
  ["Pass (iteration)", "One run through the body."]] });
''']
write_js7("lp7a", js)
