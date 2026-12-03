"""Chapter 7 resource: WHILE ... DO ... ENDWHILE loops (slug ig-cs-while-loops)."""
from lp7k import *

PS1 = ["Number ← 3", "WHILE Number > 0 DO", "    OUTPUT Number", "    Number ← Number - 1", "ENDWHILE", 'OUTPUT "Go!"']
PY1 = ["number = 3", "while number > 0:", "    print(number)", "    number = number - 1", 'print("Go!")']
PS2 = ["INPUT Age", "WHILE Age < 0 OR Age > 120 DO", '    OUTPUT "Invalid"', "    INPUT Age", "ENDWHILE", 'OUTPUT "Accepted"']
PY2 = ["age = int(input())", "while age < 0 or age > 120:", '    print("Invalid")', "    age = int(input())", 'print("Accepted")']
PS4 = ["Total ← 0", "INPUT Number", "WHILE Number <> -1 DO", "    Total ← Total + Number", "    INPUT Number", "ENDWHILE", "OUTPUT Total"]
PY4 = ["total = 0", "number = int(input())", "while number != -1:", "    total = total + number", "    number = int(input())", "print(total)"]

C1 = chart_pre(("proc", "Number ← 3"), "Number > 0 ?", ("io", "OUTPUT Number"), ("proc", "Number ← Number - 1"), ("io", 'OUTPUT "Go!"'))
C2 = chart_pre(("io", "INPUT Age"), "Age < 0 OR Age > 120 ?", ("io", 'OUTPUT "Invalid"'), ("io", "INPUT Age"), ("io", 'OUTPUT "Accepted"'), dw=250)


def anim1():
    r = FR(["Number"]); n = 3
    r.v["Number"] = n; r.f("a", "<b>Number ← 3</b>. The variable in the condition must have a value <b>before</b> the loop.", [0], [0], hl=["Number"])
    while True:
        if n <= 0: break
        r.p += 1
        r.f("d", f"The test comes <b>first</b>. Is {n} &gt; 0? TRUE, so go into the body.", [1], [1], cond=(f"{n} > 0", True))
        r.out.append(str(n)); r.f("b", f"<b>OUTPUT Number</b> shows {n}.", [2], [2])
        n -= 1; r.v["Number"] = n
        r.f("u", f"<b>Number ← Number - 1</b>. Number is now {n}. This line moves the condition towards FALSE. <b>ENDWHILE</b> sends us back to the test.", [3, 4], [3], hl=["Number"])
    r.p = 0
    r.f("d", "Is 0 &gt; 0? <b>FALSE</b>, so the body is skipped and the program jumps past ENDWHILE.", [1], [1], cond=("0 > 0", False))
    r.out.append("Go!"); r.f("e", "<b>OUTPUT \"Go!\"</b>. The body ran 3 times. The test was made 4 times: one more than the passes.", [5], [4], note="3 passes, 4 tests", nc="t3")
    return r.js()


def anim_val(q):
    r = FR(["Age"]); k = 0
    age = q[0]; r.v["Age"] = age
    r.f("a", f"<b>INPUT Age</b> happens <b>before</b> the loop, so the condition has something to test. The user types {age}.", [0], [0], hl=["Age"], inp=q[1:])
    k = 1
    while age < 0 or age > 120:
        r.p += 1
        r.f("d", f"Is {age} outside 0 to 120? <b>TRUE</b>, so the value is invalid and the body runs.", [1], [1], cond=(f"{age} < 0 OR {age} > 120", True), inp=q[k:])
        r.out.append("Invalid"); r.f("b", '<b>OUTPUT "Invalid"</b> tells the user what went wrong.', [2], [2], inp=q[k:])
        age = q[k]; k += 1; r.v["Age"] = age
        r.f("u", f"<b>INPUT Age</b> again, inside the loop. The user types {age}. Back to the test.", [3, 4], [3], hl=["Age"], inp=q[k:])
    r.p = 0
    r.f("d", f"Is {age} outside 0 to 120? <b>FALSE</b>, so the loop is skipped" + (" without running the body even once." if len(q) == 1 else "."), [1], [1], cond=(f"{age} < 0 OR {age} > 120", False), inp=[])
    r.out.append("Accepted")
    r.f("e", "<b>OUTPUT \"Accepted\"</b>. " + ("The first value was valid, so the body ran <b>0 times</b>. Only a WHILE loop can do that." if len(q) == 1 else f"The body ran {len(q) - 1} times, once for each invalid value."),
        [5], [4], note=f"{len(q) - 1} passes", nc="t3", inp=[])
    return r.js()


def anim4():
    r = R(["Number", "Total"]); q = [5, 8, 2, -1]
    r.v["Total"] = 0; r.f("<b>Total ← 0</b>.", [0], [0], hl=["Total"], inp=list(q))
    r.v["Number"] = q[0]; r.f(f"<b>INPUT Number</b> before the loop reads the first value, {q[0]}.", [1], [1], hl=["Number"], inp=q[1:])
    t = 0
    for k in range(len(q)):
        n = q[k]
        if n == -1: break
        r.f(f"Is {n} &lt;&gt; -1? TRUE, so this is real data.", [2], [2], cond=(f"{n} <> -1", True), inp=q[k + 1:])
        t += n; r.v["Total"] = t; r.f(f"<b>Total ← Total + Number</b>: {t - n} + {n} = {t}.", [3], [3], hl=["Total"], inp=q[k + 1:])
        r.v["Number"] = q[k + 1]; r.f(f"<b>INPUT Number</b> at the <b>end</b> of the body reads the next value, {q[k + 1]}.", [4], [4], hl=["Number"], inp=q[k + 2:])
    r.f("Is -1 &lt;&gt; -1? FALSE. The <b>rogue value</b> -1 stops the loop and is never added.", [2], [2], cond=("-1 <> -1", False), inp=[])
    r.out.append(str(t)); r.f(f"<b>OUTPUT Total</b>: {t}. If -1 had been typed first, the body would have run 0 times and the output would be 0.", [6], [5], note="3 values added", nc="t3", inp=[])
    return r.js()


learn = anat(
    '<span class="a1">WHILE</span> <span class="a2">Number &gt; 0</span> <span class="a1">DO</span>\n'
    '    <span class="a4">OUTPUT Number</span>\n'
    '    <span class="a3">Number ← Number - 1</span>\n'
    '<span class="a1">ENDWHILE</span>',
    [("a1", "WHILE ... DO ... ENDWHILE", "are the keywords. DO ends the first line; ENDWHILE closes the loop."),
     ("a2", "The condition", "is tested <b>before</b> every pass. The loop keeps going while it is TRUE."),
     ("a4", "The body", "is indented and runs once each time the condition is TRUE."),
     ("a3", "The change", "Something in the body must change the condition, or the loop never ends.")]) + '''
  <h2>What a WHILE loop is</h2>
  <p>A WHILE loop is a <span class="kw">condition-controlled</span>, <span class="kw">pre-condition</span> loop. Before each pass it asks a question. TRUE means run the body and come back to ask again. FALSE means skip to the line after ENDWHILE. Because the question comes first, <b>the body may run zero times</b>.</p>
  <div id="cdA" class="code"></div>

  <h2>Three jobs: set up, test, change</h2>
  <div class="tw"><table class="t">
    <tr><th>Job</th><th>Where</th><th>Example</th><th>If you forget it</th></tr>
    <tr><td><b>Set up</b> the variable in the condition</td><td>before WHILE</td><td><code>Number ← 3</code> or <code>INPUT Age</code></td><td>the first test has nothing to compare</td></tr>
    <tr><td><b>Test</b> the condition</td><td>the WHILE line</td><td><code>WHILE Number &gt; 0 DO</code></td><td>(this is the loop)</td></tr>
    <tr><td><b>Change</b> the variable</td><td>inside the body</td><td><code>Number ← Number - 1</code> or <code>INPUT Age</code></td><td>an <b>infinite loop</b></td></tr>
  </table></div>
  <div class="tip"><b class="h">Two INPUTs is normal</b>When a WHILE loop works on input, there is one <code>INPUT</code> before the loop (so the first test has a value) and one at the <b>end</b> of the body (to get the next value). This is the pattern for validation and for rogue values.</div>

  <h2>Pattern 1 · Validation</h2>
  <p>Keep asking while the value is wrong. If the first value is fine, the error message never appears.</p>
  <div id="cdB" class="code"></div>

  <h2>Pattern 2 · Rogue value (sentinel)</h2>
  <p>A <span class="kw">rogue value</span> such as -1 is typed to say "no more data". It is tested before it is used, so it is never added to the total.</p>
  <div id="cdC" class="code"></div>

  <h2>Pattern 3 · Grow until a target</h2>
  <p>Repeat a calculation while the target has not been reached, counting the passes.</p>
  <div id="cdD" class="code"></div>

  <h2>WHILE can do a FOR loop's job</h2>
  <p>You can count with a WHILE loop, but you have to do FOR's work yourself: set the counter, test it, add 1. If the count is known, FOR is shorter and safer.</p>
  <div id="cdE" class="code"></div>

  <h2>Infinite loops</h2>
  <div class="warn"><b class="h">Three ways to never stop</b>1. Nothing in the body changes the condition (no <code>Number ← Number - 1</code>, no <code>INPUT</code>).<br>2. The change goes the wrong way (<code>Number ← Number + 1</code> while waiting for it to reach 0).<br>3. The condition can never become FALSE: <code>WHILE X &lt;&gt; 10</code> with X going 1, 3, 5 ... jumps past 10. Use <code>&lt;</code> or <code>&gt;</code> rather than <code>&lt;&gt;</code> when counting.</div>
'''

memorise = '''  <h2>Learn the shape</h2>
  <p>Say it: <b>"WHILE condition DO, body, change, ENDWHILE."</b> Remember the three jobs: <b>set up, test, change</b>.</p>
  <h2>1 · The countdown</h2>
  <p>Output 5, 4, 3, 2, 1.</p>
  <div id="rc1" class="card"></div>
  <h2>2 · Validation</h2>
  <p>Input a mark and keep asking while it is outside 0 to 100.</p>
  <div id="rc2" class="card"></div>
  <h2>3 · Rogue value</h2>
  <p>Add up numbers until -1 is typed.</p>
  <div id="rc3" class="card"></div>
  <h2>4 · Build it in order</h2>
  <div id="o1" class="card"></div>
  <div id="o2" class="card"></div>
'''

watch = '''  <h2>1 · A WHILE loop as a flowchart</h2>
  <p>The diamond (the test) is at the <b>top</b>, before the body. That is why a WHILE loop can skip its body completely.</p>
  <div id="aW1"></div>
  <h2>2 · Validation: two bad values, then a good one</h2>
  <div id="aW2"></div>
  <h2>3 · Validation: right first time</h2>
  <p>Same loop, but the first value is valid. Watch the body get skipped.</p>
  <div id="aW3"></div>
  <h2>4 · A rogue value ends the data</h2>
  <div id="aW4"></div>
'''

explore = '''  <h2>Lab 1 · Be the user: validation</h2>
  <p>The loop below is waiting for your input. Type ages, including some silly ones, and press Enter. Watch which lines run.</p>
  <div class="card"><div id="vcode"></div>
    <div class="inrow"><label for="vin"><b>INPUT Age</b></label><input id="vin" type="number" style="width:7em"><button class="b pri" id="vgo">Enter</button><button class="b" id="vre">Restart</button></div>
    <div class="log" id="vlog" aria-live="polite"></div>
    <div class="readout"><div><small>Passes of the body</small><strong id="vn">0</strong></div><div><small>Status</small><strong id="vs" style="font-size:1rem">waiting</strong></div></div></div>

  <h2>Lab 2 · Rogue value</h2>
  <p>Type a list of numbers ending in -1. The trace table shows what the loop does. Try putting -1 first, or a number after the -1.</p>
  <div class="card"><div class="inrow"><label for="sin"><b>Inputs</b></label><input id="sin" value="5 8 2 -1" style="width:14em"></div><div id="stab"></div><div class="verdict" id="svd" aria-live="polite"></div></div>

  <h2>Lab 3 · Savings target</h2>
  <p>WHILE Money &lt; Target, add interest and count the years. Set the starting money above the target to see zero passes.</p>
  <div class="card"><div id="m1"></div><div id="m2"></div><div id="m3"></div><div id="mcode"></div><div id="mtab"></div><div class="verdict" id="mvd" aria-live="polite"></div></div>

  <h2>Lab 4 · Will it ever stop?</h2>
  <p>Pick a start, a condition and a change. The lab runs the loop for up to 25 passes.</p>
  <div class="card"><div id="i1"></div>
    <div class="inrow"><label for="icond"><b>WHILE</b></label><select id="icond"></select><b>DO</b></div>
    <div class="inrow"><label for="iupd"><b>Change in the body</b></label><select id="iupd"></select></div>
    <div class="chips" id="ichips"></div><div class="verdict" id="ivd" aria-live="polite"></div></div>
'''

practise = '''  <h2>1 · Fill the gaps</h2>
  <div id="g1" class="card"></div><div id="g2" class="card"></div><div id="g3" class="card"></div>
  <div id="g4" class="card"></div><div id="g5" class="card"></div><div id="g6" class="card"></div>
  <h2>2 · How many passes?</h2>
  <div id="c1"></div>
  <h2>3 · Predict the output</h2>
  <p>Type the output with spaces between values.</p>
  <div id="c2"></div>
  <h2>4 · Complete the trace tables</h2>
  <div id="tt1" class="card"></div>
  <div id="tt2" class="card"></div>
  <h2>5 · Spot the error</h2>
  <div id="qz1"></div>
  <h2>6 · When does it stop?</h2>
  <div id="mt1" class="card"></div>
  <h2>7 · Which loop?</h2>
  <div id="cl1" class="card"></div>
'''

real = '''  <h2>Why choose WHILE?</h2>
  <p>Use WHILE when you <b>do not know how many times</b> the loop will run, <b>and it might be zero</b>. The test at the top guards the body: if there is nothing to do, nothing happens.</p>
  <div class="why2">
    <div class="card"><h4>Data that might already be fine</h4><p>A value input before the loop is only re-asked while it is invalid. A valid first value means no error message at all.</p></div>
    <div class="card"><h4>A list that might be empty</h4><p>Numbers until -1: if -1 comes first there is no data, and the body must not run.</p></div>
    <div class="card"><h4>Keep going while something is true</h4><p>A game runs while lives &gt; 0; a heater runs while the room is below 20°C.</p></div>
    <div class="card"><h4>Not when it must run once</h4><p>A menu must be shown at least once. That suits REPEAT ... UNTIL better.</p></div>
  </div>
  <h2>A game loop</h2>
  <div id="cdG" class="code"></div>
  <h2>A heating controller</h2>
  <div id="cdH" class="code"></div>
''' + (rw("A supermarket checkout", "The till serves customers while there are people in the queue. If the queue is empty when it opens, nobody is served.", "WHILE QueueLength > 0 DO: the body may run zero times.")
       + rw("A thermostat", "The heating stays on while the room is colder than the setting, reading the sensor each time round.", "the sensor INPUT inside the body changes the condition.")
       + rw("A download", "A file downloads in chunks while there are bytes left to fetch. A file that is already saved needs no chunks.", "WHILE BytesLeft > 0 DO, with BytesLeft reduced each pass.")
       + rw("A vending machine", "It accepts coins while the money paid is less than the price.", "WHILE Paid < Price DO INPUT Coin, Paid ← Paid + Coin.")
       + rw("A video game", "The game keeps drawing frames while the player has lives left.", "WHILE Lives > 0 DO; losing a life inside the body moves the condition towards FALSE."))

ex = [
    eq(1, "Describe", 3, "Describe how a WHILE loop works.", "Where is the condition tested, and what happens when it is TRUE or FALSE?",
       mk(1, "The condition is tested before the body / at the start of each pass") + " " + mk(2, "the body repeats while the condition is TRUE / stops when FALSE") + " " + mk(3, "so the body may not run at all."),
       "Saying it stops when the condition is TRUE. That is REPEAT ... UNTIL."),
    eq(2, "Write", 4, "Write pseudocode using a WHILE loop to input an age and make sure it is between 11 and 18 inclusive. Output an error message for each invalid age.", "INPUT before the loop, and again inside it.",
       mk(1, "INPUT Age before the loop") + " " + mk(2, "WHILE Age < 11 OR Age > 18 DO") + " " + mk(3, "OUTPUT an error message inside the loop") + " " + mk(4, "INPUT Age inside the loop, then ENDWHILE")
       + ac(["INPUT Age", "WHILE Age < 11 OR Age > 18 DO", '    OUTPUT "Age must be 11 to 18"', "    INPUT Age", "ENDWHILE"]),
       "Using AND: an age cannot be below 11 and above 18 at once, so the loop never runs."),
    eq(3, "Complete", 4, "Complete a trace table for this algorithm and state the output.", "DIV gives the whole-number part of a division.",
       mk(1, "Number: 50, 25, 12, 6, 3") + " " + mk(2, "Count: 0, 1, 2, 3, 4") + " " + mk(3, "Loop stops when Number is 3 (3 > 5 is FALSE)") + " " + mk(4, "Output 4"),
       "Writing 12.5. DIV throws away the remainder.",
       pre=qc(["Number ← 50", "Count ← 0", "WHILE Number > 5 DO", "    Number ← Number DIV 2", "    Count ← Count + 1", "ENDWHILE", "OUTPUT Count"])),
    eq(4, "Write", 5, "Write pseudocode to input positive numbers until -1 is entered, then output the total and how many numbers were entered. -1 must not be counted.", "Rogue value pattern: INPUT before the loop and at the end of the body.",
       mk(1, "Total ← 0 and Count ← 0 before the loop") + " " + mk(2, "INPUT Number before the loop") + " " + mk(3, "WHILE Number <> -1 DO") + " " + mk(4, "Total ← Total + Number and Count ← Count + 1, then INPUT Number, inside the loop") + " " + mk(5, "OUTPUT Total and Count after ENDWHILE")
       + ac(["Total ← 0", "Count ← 0", "INPUT Number", "WHILE Number <> -1 DO", "    Total ← Total + Number", "    Count ← Count + 1", "    INPUT Number", "ENDWHILE", "OUTPUT Total, Count"]),
       "Putting the INPUT at the top of the body, which adds -1 to the total."),
    eq(5, "Explain", 2, "This loop never stops. Explain why.", "Write down the values of X.",
       mk(1, "X takes the values 1, 3, 5, 7, 9, 11 ... (always odd)") + " " + mk(2, "so X is never equal to 10 and X <> 10 is always TRUE."),
       "Saying \"X never changes\". It does change, but jumps past 10.",
       pre=qc(["X ← 1", "WHILE X <> 10 DO", "    OUTPUT X", "    X ← X + 2", "ENDWHILE"])),
    eq(6, "Explain", 2, "A till processes customers in a queue. When it opens, the queue may be empty. Explain why a WHILE loop is more suitable than a REPEAT ... UNTIL loop.", "What happens to each loop when there are no customers?",
       mk(1, "WHILE tests the condition before the body, so with an empty queue the body runs zero times") + " " + mk(2, "REPEAT always runs the body at least once, so it would try to serve a customer who is not there."),
       "Only describing WHILE. \"More suitable than\" needs both loops mentioned."),
    eq(7, "Rewrite", 3, "Rewrite this FOR loop as a WHILE loop that gives the same output.", "Do FOR's three jobs yourself.",
       mk(1, "I ← 1 before the loop") + " " + mk(2, "WHILE I <= 5 DO ... ENDWHILE") + " " + mk(3, "I ← I + 1 inside the loop, after the OUTPUT")
       + ac(["I ← 1", "WHILE I <= 5 DO", "    OUTPUT I * I", "    I ← I + 1", "ENDWHILE"]),
       "Forgetting I ← I + 1, which makes an infinite loop.",
       pre=qc(["FOR I ← 1 TO 5", "    OUTPUT I * I", "NEXT I"])),
    eq(8, "Write", 4, "Savings earn 5% interest each year. Write pseudocode to input the savings and a target, then output how many years it takes to reach the target.", "The savings might already be at the target.",
       mk(1, "INPUT Savings and Target, Years ← 0") + " " + mk(2, "WHILE Savings < Target DO") + " " + mk(3, "Savings ← Savings * 1.05 and Years ← Years + 1 inside the loop") + " " + mk(4, "OUTPUT Years after ENDWHILE")
       + ac(["INPUT Savings", "INPUT Target", "Years ← 0", "WHILE Savings < Target DO", "    Savings ← Savings * 1.05", "    Years ← Years + 1", "ENDWHILE", "OUTPUT Years"]),
       "Using Savings + 5, which adds 5 units rather than 5%."),
]

tipshtml = tips([
    "<b>WHILE condition DO ... ENDWHILE.</b> DO on the first line, ENDWHILE at the end.",
    "<b>Tested first, so it may run zero times.</b> That is its job.",
    "<b>Repeats while TRUE, stops when FALSE.</b>",
    "<b>Set up, test, change.</b> Miss the change and it never ends.",
    "<b>Input loops need two INPUTs</b>: one before WHILE, one at the end of the body.",
    "<b>When counting, use &lt; or &gt;, not &lt;&gt;</b>, so a value that jumps past the target still stops the loop.",
])

page7("lp7b", "WHILE ... DO ... ENDWHILE Loops", "Pre-condition loops in pseudocode: test first, repeat while TRUE, and lots of practice.",
      "A <b>WHILE</b> loop tests its condition <b>before</b> each pass and repeats <b>while it is TRUE</b>. It is used when the number of repeats is not known, and the body might not need to run at all.",
      dict(learn=learn, memorise=memorise, watch=watch, explore=explore, practise=practise, real=real, exam="".join(ex), tips=tipshtml))

js = [f'''
const PS1 = {J(PS1)}, PY1 = {J(PY1)}, PS2 = {J(PS2)}, PY2 = {J(PY2)}, PS4 = {J(PS4)}, PY4 = {J(PY4)};
flow($("#aW1"), {{ label: "WHILE loop flowchart", pseudo: PS1, py: PY1, chart: {J(C1)}, frames: {anim1()} }});
flow($("#aW2"), {{ label: "WHILE validation", pseudo: PS2, py: PY2, chart: {J(C2)}, frames: {anim_val([150, -5, 16])} }});
flow($("#aW3"), {{ label: "WHILE validation, valid first time", pseudo: PS2, py: PY2, chart: {J(C2)}, frames: {anim_val([16])} }});
tr($("#aW4"), {{ label: "WHILE with a rogue value", title: "Rogue value -1", pseudo: PS4, py: PY4, frames: {anim4()} }});
Lib.codePanel($("#cdA"), {{ pseudo: PS1, py: PY1 }});
Lib.codePanel($("#cdB"), {{ pseudo: PS2, py: PY2 }});
Lib.codePanel($("#cdC"), {{ pseudo: PS4, py: PY4 }});
Lib.codePanel($("#cdD"), {{ pseudo: ["Population ← 1000", "Years ← 0", "WHILE Population < 2000 DO", "    Population ← Population * 1.1", "    Years ← Years + 1", "ENDWHILE", "OUTPUT Years"], py: ["population = 1000", "years = 0", "while population < 2000:", "    population = population * 1.1", "    years = years + 1", "print(years)"] }});
Lib.codePanel($("#cdE"), {{ pseudo: ["Count ← 1", "WHILE Count <= 10 DO", "    OUTPUT Count", "    Count ← Count + 1", "ENDWHILE"], py: ["count = 1", "while count <= 10:", "    print(count)", "    count = count + 1"] }});
Lib.codePanel($("#cdG"), {{ pseudo: ["Lives ← 3", "Score ← 0", "WHILE Lives > 0 DO", "    INPUT Hit", '    IF Hit = "Y"', "      THEN", "        Lives ← Lives - 1", "      ELSE", "        Score ← Score + 10", "    ENDIF", "ENDWHILE", 'OUTPUT "Game over. Score: ", Score'],
  py: ["lives = 3", "score = 0", "while lives > 0:", "    hit = input()", '    if hit == "Y":', "        lives = lives - 1", "    else:", "        score = score + 10", 'print("Game over. Score:", score)'] }});
Lib.codePanel($("#cdH"), {{ pseudo: ["INPUT Temperature", "WHILE Temperature < 20 DO", '    OUTPUT "Heater on"', "    INPUT Temperature", "ENDWHILE", 'OUTPUT "Heater off"'], py: ["temperature = float(input())", "while temperature < 20:", '    print("Heater on")', "    temperature = float(input())", 'print("Heater off")'] }});
''', r'''
/* ---------- Memorise ---------- */
recall($("#rc1"), { lines: ["Number ← [[3:5]]", "[[1:WHILE]] Number [[2:>]] [[3:0]] [[1:DO]]", "    [[3:OUTPUT]] Number", "    Number ← [[2:Number - 1]]", "[[1:ENDWHILE]]"] });
recall($("#rc2"), { lines: ["[[2:INPUT]] Mark", "[[1:WHILE]] Mark [[3:<]] 0 [[2:OR]] Mark [[3:>]] 100 [[1:DO]]", '    [[3:OUTPUT]] "Invalid"', "    [[2:INPUT]] [[3:Mark]]", "[[1:ENDWHILE]]"] });
recall($("#rc3"), { lines: ["Total ← [[2:0]]", "[[2:INPUT]] Number", "[[1:WHILE]] Number [[2:<>]] [[3:-1]] [[1:DO]]", "    Total ← [[3:Total + Number]]", "    [[2:INPUT]] [[3:Number]]", "[[1:ENDWHILE]]", "OUTPUT [[3:Total]]"] });
const N4 = "    ";
Lib.order($("#o1"), { prompt: "Put the validation loop in order.", items: ["INPUT Mark", "WHILE Mark < 0 OR Mark > 100 DO", N4 + 'OUTPUT "Invalid"', N4 + "INPUT Mark", "ENDWHILE", 'OUTPUT "Saved"'], done: "INPUT before, test, message, INPUT again, ENDWHILE." });
Lib.order($("#o2"), { prompt: "Put the rogue value loop in order.", items: ["Total ← 0", "INPUT Number", "WHILE Number <> -1 DO", N4 + "Total ← Total + Number", N4 + "INPUT Number", "ENDWHILE", "OUTPUT Total"], done: "The INPUT inside the loop is the last line of the body." });

/* ---------- Explore ---------- */
(() => {
  const cp = Lib.codePanel($("#vcode"), { pseudo: ["INPUT Age", "WHILE Age < 0 OR Age > 120 DO", '    OUTPUT "Invalid"', "    INPUT Age", "ENDWHILE", 'OUTPUT "Accepted"'], py: ["age = int(input())", "while age < 0 or age > 120:", '    print("Invalid")', "    age = int(input())", 'print("Accepted")'] });
  let first, passes, done; const log = $("#vlog");
  const add = (h) => { log.innerHTML += h + "<br>"; log.scrollTop = log.scrollHeight; };
  const reset = () => { first = true; passes = 0; done = false; log.innerHTML = '<span class="dim">Line 1: INPUT Age is waiting for you.</span><br>'; $("#vn").textContent = 0; $("#vs").textContent = "waiting at line 1"; cp.hl([0], [0]); $("#vin").value = ""; };
  const go = () => {
    const v = $("#vin").value.trim(); if (done || v === "" || isNaN(+v)) return; const a = +v; $("#vin").value = "";
    if (!first) { passes++; $("#vn").textContent = passes; }
    add(`${first ? "Line 1" : "Line 4"}: INPUT Age ← <b>${a}</b>`); first = false;
    const bad = a < 0 || a > 120;
    add(`Line 2: ${a} < 0 OR ${a} > 120 is <b class="${bad ? "bad" : "good"}">${bad ? "TRUE" : "FALSE"}</b>`);
    if (bad) { add('<span class="bad">Line 3: OUTPUT "Invalid"</span>'); add('<span class="dim">Line 4: INPUT Age is waiting...</span>'); $("#vs").textContent = "waiting at line 4"; cp.hl([2, 3], [2, 3]); }
    else { add('<span class="good">Line 6: OUTPUT "Accepted". The loop is over.</span>'); $("#vs").textContent = passes ? `finished after ${passes} pass${passes > 1 ? "es" : ""}` : "finished: 0 passes"; done = true; cp.hl([5], [4]); }
  };
  $("#vgo").onclick = go; $("#vin").addEventListener("keydown", (e) => e.key === "Enter" && go()); $("#vre").onclick = reset; reset();
})();
(() => {
  const upd = () => {
    const q = $("#sin").value.trim().split(/[\s,]+/).filter(Boolean).map(Number).filter((x) => !isNaN(x)).slice(0, 15);
    let rows = [], t = 0, k = 0, n = q[k];
    rows.push(["", "0", n === undefined ? "?" : n, ""]);
    while (n !== undefined && n !== -1) { t += n; k++; n = q[k]; rows.push([`${t - q[k - 1]} + ${q[k - 1]}`, t, n === undefined ? "?" : n, ""]); }
    const ended = n === -1; if (ended) rows.push(["", "", "", t]);
    $("#stab").innerHTML = `<div class="tw"><table class="t"><tr><th>Working</th><th>Total</th><th>Number</th><th>OUTPUT</th></tr>${rows.map((r) => `<tr>${r.map((c) => `<td>${c}</td>`).join("")}</tr>`).join("")}</table></div>`;
    const ignored = ended ? q.length - k - 1 : 0;
    $("#svd").innerHTML = !ended ? "There is no -1, so the loop would wait for more input forever. Add -1 to the end." : k === 0 ? "-1 came first, so the condition was FALSE straight away: <b>0 passes</b>, output 0." : `<b>${k}</b> pass${k > 1 ? "es" : ""}. -1 was tested but never added.${ignored ? ` The ${ignored} value${ignored > 1 ? "s" : ""} after -1 ${ignored > 1 ? "were" : "was"} never read.` : ""}`;
  };
  $("#sin").addEventListener("input", upd); upd();
})();
(() => {
  let a, b, c;
  const upd = () => {
    if (!a || !b || !c) return; let m = a.get(), y = 0; const tg = b.get(), r = c.get(), rows = [];
    while (m < tg && y < 60) { const o = m; m = m * (1 + r / 100); y++; rows.push([y, o.toFixed(2), m.toFixed(2)]); }
    Lib.codePanel($("#mcode"), { pseudo: [`Money ← ${a.get()}`, "Years ← 0", `WHILE Money < ${tg} DO`, `    Money ← Money * ${(1 + r / 100).toFixed(2)}`, "    Years ← Years + 1", "ENDWHILE", "OUTPUT Years"], py: [`money = ${a.get()}`, "years = 0", `while money < ${tg}:`, `    money = money * ${(1 + r / 100).toFixed(2)}`, "    years = years + 1", "print(years)"] });
    $("#mtab").innerHTML = rows.length ? `<div class="tw"><table class="t"><tr><th>Pass (Years)</th><th>Money before</th><th>Money after</th></tr>${rows.slice(0, 12).map((x) => `<tr><td>${x[0]}</td><td>${x[1]}</td><td>${x[2]}</td></tr>`).join("")}${rows.length > 12 ? `<tr><td colspan="3">... ${rows.length - 12} more rows</td></tr>` : ""}</table></div>` : "";
    $("#mvd").innerHTML = rows.length ? `Money &lt; ${tg} was TRUE for <b>${y}</b> passes. Output: <b>${y}</b>.` : `${a.get()} &lt; ${tg} is FALSE at the start, so the body runs <b>0 times</b>. Output: 0.`;
  };
  a = Lib.slider($("#m1"), { id: "ms", label: "Starting money ", min: 50, max: 1000, step: 50, value: 100, onInput: upd });
  b = Lib.slider($("#m2"), { id: "mt", label: "Target ", min: 100, max: 1000, step: 50, value: 200, onInput: upd });
  c = Lib.slider($("#m3"), { id: "mr", label: "Interest % per year ", min: 5, max: 50, step: 5, value: 10, onInput: upd });
  upd();
})();
(() => {
  const C = [["Number <> 0", (n) => n !== 0], ["Number > 0", (n) => n > 0], ["Number <> 10", (n) => n !== 10], ["Number < 10", (n) => n < 10]];
  const U = [["Number ← Number - 1", (n) => n - 1], ["Number ← Number + 1", (n) => n + 1], ["Number ← Number - 2", (n) => n - 2], ["Number ← Number + 2", (n) => n + 2], ["(nothing changes Number)", (n) => n]];
  $("#icond").innerHTML = C.map((c, i) => `<option value="${i}">${c[0]}</option>`).join("");
  $("#iupd").innerHTML = U.map((c, i) => `<option value="${i}">${c[0]}</option>`).join("");
  let a;
  const upd = () => {
    if (!a) return; let n = a.get(); const c = C[+$("#icond").value], u = U[+$("#iupd").value], v = [];
    while (c[1](n) && v.length < 25) { v.push(n); n = u[1](n); }
    const inf = v.length >= 25 && c[1](n);
    $("#ichips").innerHTML = v.map((x) => `<span>${x}</span>`).join("") + (inf ? "<span>…</span>" : "");
    $("#ivd").innerHTML = !v.length ? `${c[0].replace("Number", a.get())} is FALSE at the start: <b>0 passes</b>.` : inf ? `<b>Infinite loop.</b> ${u[1](5) === 5 ? "Nothing in the body changes Number." : "Number keeps changing but the condition never becomes FALSE: either it moves the wrong way or it jumps past the stopping value."}` : `Stops after <b>${v.length}</b> pass${v.length > 1 ? "es" : ""}, when Number is ${n}.`;
    $("#ivd").style.borderColor = inf ? "var(--bad)" : "";
  };
  a = Lib.slider($("#i1"), { id: "is", label: "Number ← ", min: 0, max: 12, value: 5, onInput: upd });
  $("#icond").onchange = upd; $("#iupd").onchange = upd; upd();
})();

/* ---------- Practise ---------- */
gaps($("#g1"), { prompt: "a) Output 5, 4, 3, 2, 1.", lines: ["Number ← [[5]]", "[[WHILE]] Number > 0 [[DO]]", "    OUTPUT Number", "    Number ← Number [[-]] 1", "[[ENDWHILE]]"] });
gaps($("#g2"), { prompt: "b) Keep asking while the mark is outside 0 to 100.", lines: ["INPUT Mark", "WHILE Mark < 0 [[OR]] Mark > [[100]] DO", '    OUTPUT "Error"', "    [[INPUT]] [[Mark]]", "ENDWHILE"] });
gaps($("#g3"), { prompt: "c) Total numbers until -1 is entered.", lines: ["Total ← 0", "INPUT Num", "WHILE Num [[<>]] -1 DO", "    Total ← [[Total + Num|Total+Num|Num + Total]]", "    [[INPUT Num]]", "ENDWHILE", "OUTPUT Total"] });
gaps($("#g4"), { prompt: "d) How many times can 1 be doubled before it passes 1000?", lines: ["Value ← 1", "Times ← [[0]]", "WHILE Value [[<=|<]] 1000 DO", "    Value ← Value * [[2]]", "    Times ← [[Times + 1|Times+1]]", "ENDWHILE", "OUTPUT Times"] });
gaps($("#g5"), { prompt: "e) A WHILE loop that outputs 1 to 10.", lines: ["Count ← [[1]]", "WHILE Count [[<=]] 10 DO", "    OUTPUT Count", "    Count ← [[Count + 1|Count+1]]", "ENDWHILE"] });
gaps($("#g6"), { prompt: "f) A game that runs while the player has lives.", lines: ["Lives ← 3", "WHILE Lives [[>|<>]] 0 DO", "    INPUT Hit", '    IF Hit = "Y"', "      THEN", "        Lives ← [[Lives - 1|Lives-1]]", "    ENDIF", "[[ENDWHILE]]", 'OUTPUT "Game over"'] });
const cq = (l) => `<span class="cq">${l.map(Lib.esc).join("\n")}</span>`;
Lib.calc($("#c1"), { qs: [
  { q: cq(["N ← 10", "WHILE N > 0 DO", "    N ← N - 2", "ENDWHILE"]), a: 5, hint: "List N at each test.", sol: "Tests: 10, 8, 6, 4, 2 are TRUE; 0 is FALSE. 5 passes." },
  { q: cq(["N ← 0", "WHILE N > 0 DO", "    N ← N - 1", "ENDWHILE"]), a: 0, hint: "Test it once.", sol: "0 > 0 is FALSE straight away: 0 passes." },
  { q: cq(["N ← 1", "WHILE N < 100 DO", "    N ← N * 3", "ENDWHILE"]), a: 5, hint: "1, 3, 9 ...", sol: "1, 3, 9, 27, 81 pass the test; 243 does not. 5 passes." },
  { q: cq(["N ← 20", "WHILE N >= 5 DO", "    N ← N - 5", "ENDWHILE"]), a: 4, hint: ">= includes 5.", sol: "20, 15, 10, 5 pass; 0 does not. 4 passes." },
  { q: cq(["X ← 64", "WHILE X > 1 DO", "    X ← X DIV 2", "ENDWHILE"]), a: 6, hint: "Halve until 1.", sol: "64, 32, 16, 8, 4, 2 pass; 1 does not. 6 passes." },
  { q: "The rogue value loop from Learn gets the inputs 4, 7, -1. How many passes?", a: 2, hint: "-1 is not processed.", sol: "4 and 7 are processed: 2 passes." },
  { q: "The same loop gets -1 as the very first input. How many passes?", a: 0, hint: "Where is the test?", sol: "-1 <> -1 is FALSE at the first test: 0 passes." }] });
Lib.calc($("#c2"), { qs: [
  { q: cq(["N ← 1", "WHILE N < 20 DO", "    OUTPUT N", "    N ← N * 2", "ENDWHILE"]), t: ["124816", "1,2,4,8,16"], ph: "output", hint: "Double each time.", sol: "1 2 4 8 16. 32 fails the test." },
  { q: cq(["N ← 5", "WHILE N > 5 DO", "    OUTPUT N", "    N ← N - 1", "ENDWHILE", 'OUTPUT "Done"']), t: ["DONE"], ph: "output", hint: "Is 5 > 5?", sol: "Done. The body never runs." },
  { q: cq(["X ← 10", "Y ← 0", "WHILE X > Y DO", "    X ← X - 2", "    Y ← Y + 1", "ENDWHILE", "OUTPUT X, Y"]), t: ["24", "2,4"], ph: "output", hint: "Track both: (10,0), (8,1) ...", sol: "(8,1), (6,2), (4,3), (2,4). 2 > 4 is FALSE. Output 2 4." },
  { q: cq(["Total ← 0", "N ← 1", "WHILE Total < 10 DO", "    Total ← Total + N", "    N ← N + 1", "ENDWHILE", "OUTPUT N"]), a: 5, hint: "Total goes 1, 3, 6, 10.", sol: "Total 10 stops the loop. N was increased 4 times: 5." },
  { q: cq(["N ← 3", "WHILE N <> 0 DO", "    OUTPUT N", "    N ← N - 1", "ENDWHILE"]), t: ["321", "3,2,1"], ph: "output", hint: "0 is not output.", sol: "3 2 1" },
  { q: cq(["Count ← 0", "N ← 100", "WHILE N >= 10 DO", "    N ← N - 30", "    Count ← Count + 1", "ENDWHILE", "OUTPUT Count, N"]), t: ["4-20", "4,-20"], ph: "output", hint: "10 >= 10 is TRUE.", sol: "100 → 70 → 40 → 10 → -20. Output 4 -20." }] });
ttab($("#tt1"), { prompt: "a) Complete the trace table.", code: ["Number ← 1", "Count ← 0", "WHILE Number < 50 DO", "    Number ← Number * 3", "    Count ← Count + 1", "ENDWHILE", "OUTPUT Count, Number"], cols: ["Number", "Count", "OUTPUT"],
  rows: [["=1", "=0", ""], ["3", "1", ""], ["9", "2", ""], ["27", "3", ""], ["81", "4", ""], ["", "", "4, 81|4 81|4,81"]], done: "81 < 50 is FALSE, so the loop stops with Number at 81." });
ttab($("#tt2"), { prompt: "b) The inputs are 6, 3, 9, -1.", code: ["Total ← 0", "Count ← 0", "INPUT Num", "WHILE Num <> -1 DO", "    Total ← Total + Num", "    Count ← Count + 1", "    INPUT Num", "ENDWHILE", "OUTPUT Total / Count"], cols: ["Total", "Count", "Num", "OUTPUT"],
  rows: [["=0", "=0", "=6", ""], ["6", "1", "3", ""], ["9", "2", "9", ""], ["18", "3", "-1", ""], ["", "", "", "6"]], done: "18 / 3 = 6. The -1 is never counted." });
Lib.quiz($("#qz1"), { qs: [
  { q: "Why does this never stop?" + cq(["N ← 5", "WHILE N > 0 DO", "    OUTPUT N", "ENDWHILE"]), opts: ["Nothing in the body changes N", "The condition should be N >= 0", "OUTPUT cannot go in a loop", "N should start at 0"], a: 0, why: "N stays 5, so N > 0 is always TRUE." },
  { q: "What is missing?" + cq(["WHILE Count < 10", "    Count ← Count + 1", "ENDWHILE"]), opts: ["DO at the end of the WHILE line", "THEN after the condition", "NEXT Count", "UNTIL"], a: 0, why: "The first line is WHILE condition DO." },
  { q: "What is wrong?" + cq(["WHILE Age < 0 OR Age > 120 DO", '    OUTPUT "Invalid"', "    INPUT Age", "ENDWHILE"]), opts: ["Age has no value at the first test: INPUT Age is needed before WHILE", "OR should be AND", "The loop needs ENDIF", "Nothing"], a: 0, why: "The condition is tested before the body, so Age must be input first." },
  { q: "Why does this never stop?" + cq(["INPUT Num", "WHILE Num <> -1 DO", "    Total ← Total + Num", "ENDWHILE"]), opts: ["There is no INPUT Num inside the loop", "-1 cannot be a rogue value", "Total should be output inside", "<> should be ="], a: 0, why: "Num never changes after the first input." },
  { q: "This should count down from 5. What is wrong?" + cq(["N ← 5", "WHILE N > 0 DO", "    OUTPUT N", "    N ← N + 1", "ENDWHILE"]), opts: ["N goes up, away from 0: it should be N ← N - 1", "N should start at 0", "> should be <", "Nothing"], a: 0, why: "The change must move the condition towards FALSE." },
  { q: "Which line ends a WHILE loop?", opts: ["ENDWHILE", "NEXT", "UNTIL", "ENDIF"], a: 0, why: "NEXT ends FOR, UNTIL ends REPEAT, ENDIF ends IF." }] });
Lib.match($("#mt1"), { prompt: "Match each WHILE line to when the loop stops.", pairs: [["WHILE Num <> -1 DO", "when -1 is entered"], ["WHILE Lives > 0 DO", "when Lives reaches 0"], ["WHILE Total < 100 DO", "when Total reaches 100 or more"], ["WHILE Guess <> Secret DO", "when the guess is right"], ["WHILE Age < 0 OR Age > 120 DO", "when Age is from 0 to 120"]], done: "WHILE stops when its condition becomes FALSE." });
Lib.classify($("#cl1"), { prompt: "Which loop fits best?", buckets: [{ label: "WHILE (might run 0 times)" }, { label: "FOR (count known)" }, { label: "REPEAT (at least once)" }], items: [
  { text: "Serve customers while the queue is not empty", b: 0 }, { text: "Add numbers until -1, which might be typed first", b: 0 }, { text: "Heat the room while it is below 20°C", b: 0 }, { text: "Keep the game running while Lives > 0", b: 0 },
  { text: "Output 20 lines", b: 1 }, { text: "Read exactly 12 monthly totals", b: 1 },
  { text: "Show a menu, until the user picks Quit", b: 2 }, { text: "Roll a dice until it shows 6", b: 2 }],
  done: "Unknown count and possibly zero: WHILE." });
Lib.cards($("#fc1"), { cards: [
  ["Condition-controlled loop", "A loop that repeats depending on a condition, not a set count. WHILE and REPEAT are both condition-controlled."],
  ["Pre-condition loop", "A loop that tests its condition before the body: WHILE. It may run zero times."],
  ["WHILE ... DO", "Starts the loop. The condition between them is tested before every pass."],
  ["ENDWHILE", "Ends the body and sends the program back to the WHILE test."],
  ["Rogue value (sentinel)", "A special value, such as -1, that means \"no more data\" and stops the loop."],
  ["Validation loop", "Keeps asking for input while it is invalid."],
  ["Infinite loop", "A loop that never ends because its condition never becomes FALSE."],
  ["Zero passes", "What happens in a WHILE loop when the condition is FALSE at the first test."]] });
''']
write_js7("lp7b", js)
