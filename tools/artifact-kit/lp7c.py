"""Chapter 7 resource: REPEAT ... UNTIL loops (slug ig-cs-repeat-until-loops)."""
from lp7k import *

PS1 = ["Tries ← 0", "REPEAT", "    INPUT Password", "    Tries ← Tries + 1", 'UNTIL Password = "open"', 'OUTPUT "Welcome"']
PY1 = ["tries = 0", "while True:", "    password = input()", "    tries = tries + 1", '    if password == "open":', "        break", 'print("Welcome")']
PS2 = ["Rolls ← 0", "REPEAT", "    Roll ← ROUND(RANDOM() * 5, 0) + 1", "    Rolls ← Rolls + 1", "UNTIL Roll = 6", "OUTPUT Rolls"]
PY2 = ["import random", "rolls = 0", "while True:", "    roll = random.randint(1, 6)", "    rolls = rolls + 1", "    if roll == 6:", "        break", "print(rolls)"]
PS3 = ["REPEAT", "    INPUT Mark", "    IF Mark < 0 OR Mark > 100", "      THEN", '        OUTPUT "Out of range"', "    ENDIF", "UNTIL Mark >= 0 AND Mark <= 100", 'OUTPUT "Saved: ", Mark']
PY3 = ["while True:", "    mark = int(input())", "    if mark < 0 or mark > 100:", '        print("Out of range")', "    else:", "        break", 'print("Saved:", mark)']

C1 = chart_post(("proc", "Tries ← 0"), ("io", "INPUT Password"), ("proc", "Tries ← Tries + 1"), 'Password = "open" ?', ("io", 'OUTPUT "Welcome"'), dw=230)
C2 = chart_post(("proc", "Rolls ← 0"), ("proc", "Roll ← random 1-6"), ("proc", "Rolls ← Rolls + 1"), "Roll = 6 ?", ("io", "OUTPUT Rolls"))


def anim_pw(q):
    r = FR(["Password", "Tries"]); r.v["Tries"] = 0
    r.f("a", "<b>Tries ← 0</b>. Then the word <b>REPEAT</b>: it marks the top of the loop but tests <b>nothing</b>.", [0, 1], [0, 1], hl=["Tries"], inp=list(q))
    for k, p in enumerate(q):
        r.p = k + 1
        r.v["Password"] = p
        r.f("b", f"Straight into the body. <b>INPUT Password</b>: the user types \"{p}\".", [2], [2], hl=["Password"], inp=q[k + 1:])
        r.v["Tries"] = k + 1
        r.f("c", f"<b>Tries ← Tries + 1</b>. Tries is {k + 1}.", [3], [3], hl=["Tries"], inp=q[k + 1:])
        ok = p == "open"
        r.f("d", f"Only now, at the <b>bottom</b>, is the condition tested. Is \"{p}\" = \"open\"? " + ("<b>TRUE</b>, so the loop stops." if ok else "<b>FALSE</b>, so go back up to REPEAT."),
            [4], [4, 5] if ok else [1], cond=(f'"{p}" = "open"', ok), inp=q[k + 1:])
    r.p = 0
    r.out.append("Welcome")
    r.f("e", "<b>OUTPUT \"Welcome\"</b>. " + (f"The body ran {len(q)} times." if len(q) > 1 else "Right first time, and the body <b>still ran once</b>. A REPEAT loop always does."), [5], [6], note=f"{len(q)} pass{'es' if len(q) > 1 else ''}", nc="t3", inp=[])
    return r.js()


def anim_dice(q):
    r = FR(["Roll", "Rolls"]); r.v["Rolls"] = 0
    r.f("a", "<b>Rolls ← 0</b>. We cannot test the dice before it has been rolled, so the test must go at the end.", [0, 1], [1, 2], hl=["Rolls"])
    for k, d in enumerate(q):
        r.p = k + 1
        r.v["Roll"] = d; r.f("b", f"Roll the dice: <b>{d}</b>.", [2], [3], hl=["Roll"])
        r.v["Rolls"] = k + 1; r.f("c", f"<b>Rolls ← Rolls + 1</b> = {k + 1}.", [3], [4], hl=["Rolls"])
        r.f("d", f"<b>UNTIL Roll = 6</b>. Is {d} = 6? " + ("TRUE: stop." if d == 6 else "FALSE: roll again."), [4], [5, 6] if d == 6 else [5], cond=(f"{d} = 6", d == 6))
    r.p = 0; r.out.append(str(len(q)))
    r.f("e", f"<b>OUTPUT Rolls</b>: {len(q)}. Run it again and the number of passes will be different. That is why this cannot be a FOR loop.", [5], [7], note=f"{len(q)} passes", nc="t3")
    return r.js()


def anim3():
    r = R(["Mark"]); q = [105, -3, 72]
    r.f("<b>REPEAT</b>: no test yet, go straight into the body. There is only <b>one</b> INPUT, inside the loop.", [0], [0], inp=list(q))
    for k, m in enumerate(q):
        r.v["Mark"] = m; r.f(f"<b>INPUT Mark</b>: {m}.", [1], [1], hl=["Mark"], inp=q[k + 1:])
        bad = m < 0 or m > 100
        if bad:
            r.out.append("Out of range"); r.f(f"{m} is outside 0 to 100, so the IF outputs <b>Out of range</b>.", [2, 3, 4], [2, 3], inp=q[k + 1:])
        r.f(f"<b>UNTIL Mark &gt;= 0 AND Mark &lt;= 100</b>. " + ("TRUE: the mark is valid, so stop." if not bad else "FALSE: go back to REPEAT."), [6], [4, 5] if not bad else [0],
            cond=(f"{m} >= 0 AND {m} <= 100", not bad), inp=q[k + 1:])
    r.out.append("Saved: 72"); r.f("<b>OUTPUT \"Saved: \", Mark</b>. Notice the UNTIL condition is the <b>valid</b> condition: it says when to stop.", [7], [6], note="3 passes", nc="t3", inp=[])
    return r.js()


learn = anat(
    '<span class="a1">REPEAT</span>\n'
    '    <span class="a4">INPUT Password</span>\n'
    '<span class="a1">UNTIL</span> <span class="a2">Password = "open"</span>',
    [("a1", "REPEAT ... UNTIL", "are the only keywords. There is no DO, no ENDREPEAT: the UNTIL line ends the loop."),
     ("a4", "The body", "runs first, before any test. So it always runs <b>at least once</b>."),
     ("a2", "The condition", "is tested at the <b>end</b> of each pass. It is the <b>stop</b> condition: the loop ends when it is TRUE.")]) + '''
  <h2>What a REPEAT loop is</h2>
  <p>REPEAT ... UNTIL is a <span class="kw">condition-controlled</span>, <span class="kw">post-condition</span> loop. The program walks straight into the body, runs it, then asks "has the stop condition happened yet?". FALSE sends it back to REPEAT. TRUE lets it carry on below UNTIL.</p>
  <div id="cdA" class="code"></div>

  <h2>WHILE and REPEAT side by side</h2>
  <div class="tw"><table class="t">
    <tr><th></th><th>WHILE ... DO ... ENDWHILE</th><th>REPEAT ... UNTIL</th></tr>
    <tr><td>Condition tested</td><td>at the <b>start</b></td><td>at the <b>end</b></td></tr>
    <tr><td>Fewest passes</td><td>0</td><td><b>1</b></td></tr>
    <tr><td>Keeps going when the condition is</td><td>TRUE</td><td><b>FALSE</b></td></tr>
    <tr><td>Stops when the condition is</td><td>FALSE</td><td><b>TRUE</b></td></tr>
    <tr><td>INPUTs for validation</td><td>two (before and inside)</td><td>one (inside)</td></tr>
  </table></div>

  <h2>Validation with REPEAT</h2>
  <p>Validation is the classic REPEAT job. You must ask at least once, and you can only check after you have asked. The UNTIL condition describes a <b>valid</b> value.</p>
  <div id="cdB" class="code"></div>
  <p>Add an IF inside the loop to give an error message only when the value is wrong:</p>
  <div id="cdC" class="code"></div>

  <h2>Reversing a condition</h2>
  <p>To swap a WHILE loop for a REPEAT loop (or back), the body stays the same but the condition is <b>reversed</b>, because WHILE says when to keep going and UNTIL says when to stop.</p>
  <div class="tw"><table class="t">
    <tr><th>WHILE (keep going)</th><th>UNTIL (stop)</th></tr>
    <tr><td><code>WHILE N &lt; 10</code></td><td><code>UNTIL N &gt;= 10</code></td></tr>
    <tr><td><code>WHILE N &gt; 0</code></td><td><code>UNTIL N &lt;= 0</code></td></tr>
    <tr><td><code>WHILE Guess &lt;&gt; Secret</code></td><td><code>UNTIL Guess = Secret</code></td></tr>
    <tr><td><code>WHILE Age &lt; 0 OR Age &gt; 120</code></td><td><code>UNTIL Age &gt;= 0 AND Age &lt;= 120</code></td></tr>
  </table></div>
  <div class="tip"><b class="h">OR becomes AND</b>When you reverse a condition with two parts, reverse each part <b>and</b> swap OR for AND (or AND for OR).</div>

  <h2>Python has no REPEAT</h2>
  <p>Python only has a pre-condition <code>while</code>. To run the body first, write <code>while True:</code> and <code>break</code> out when the stop condition is met. In the exam, write REPEAT ... UNTIL.</p>
  <div class="warn"><b class="h">Infinite REPEAT loops</b>The loop only ends when the UNTIL condition becomes TRUE. <code>UNTIL N = 10</code> with N going 1, 3, 5, 7, 9, 11 never stops. Use <code>UNTIL N &gt;= 10</code>.</div>
'''

memorise = '''  <h2>Learn the shape</h2>
  <p>Say it: <b>"REPEAT, body, UNTIL stop condition."</b> Two keywords. No DO. No END.</p>
  <h2>1 · Password</h2>
  <p>Keep asking for the password until it is "open".</p>
  <div id="rc1" class="card"></div>
  <h2>2 · Validation</h2>
  <p>Keep asking until the mark is from 0 to 100.</p>
  <div id="rc2" class="card"></div>
  <h2>3 · Count the attempts</h2>
  <p>A guessing game that counts the guesses until the secret number (7) is found.</p>
  <div id="rc3" class="card"></div>
  <h2>4 · Build it in order</h2>
  <div id="o1" class="card"></div>
  <div id="o2" class="card"></div>
'''

watch = '''  <h2>1 · A REPEAT loop as a flowchart</h2>
  <p>The diamond (the test) is at the <b>bottom</b>, after the body. Compare that with the WHILE flowchart, where it is at the top.</p>
  <div id="aR1"></div>
  <h2>2 · Right first time still means one pass</h2>
  <div id="aR2"></div>
  <h2>3 · Roll until a six</h2>
  <div id="aR3"></div>
  <h2>4 · Validation with an error message</h2>
  <div id="aR4"></div>
'''

explore = '''  <h2>Lab 1 · Roll until a six</h2>
  <p>Each run is one REPEAT loop. Run it a few times, then run it 1000 times to see the average number of passes.</p>
  <div class="card"><div class="row"><button class="b pri" id="d1">Run the loop once</button><button class="b" id="d1000">Run it 1000 times</button></div>
    <div class="chips" id="dchips"></div><div class="verdict" id="dvd" aria-live="polite">Press Run.</div></div>

  <h2>Lab 2 · Guess the number</h2>
  <p>The computer has picked a secret number from 1 to 50. The loop is waiting for your guess.</p>
  <div class="card"><div id="gcode"></div>
    <div class="inrow"><label for="gin"><b>INPUT Guess</b></label><input id="gin" type="number" style="width:7em"><button class="b pri" id="ggo">Enter</button><button class="b" id="gnew">New game</button></div>
    <div class="log" id="glog" aria-live="polite"></div></div>

  <h2>Lab 3 · A menu</h2>
  <p>A menu is always shown at least once. Click options; 4 is Quit.</p>
  <div class="card"><div id="ncode"></div>
    <div class="row"><button class="b" data-c="1">1 Play</button><button class="b" data-c="2">2 Scores</button><button class="b" data-c="3">3 Help</button><button class="b pri" data-c="4">4 Quit</button><button class="b" id="nre">Restart</button></div>
    <div class="log" id="nlog" aria-live="polite"></div></div>

  <h2>Lab 4 · WHILE or REPEAT?</h2>
  <p>Both loops output Number then add 1, and both should stop at 3. Change the starting value. Try 3 or more.</p>
  <div class="card"><div id="w1"></div><div class="tw"><table class="t"><tr><th></th><th>WHILE Number &lt; 3 DO</th><th>REPEAT ... UNTIL Number &gt;= 3</th></tr><tr><td>Passes</td><td id="wn"></td><td id="rn"></td></tr><tr><td>Output</td><td id="wo"></td><td id="ro"></td></tr></table></div><div class="verdict" id="wvd" aria-live="polite"></div></div>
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
  <h2>6 · Reverse the condition</h2>
  <div id="mt1" class="card"></div>
  <h2>7 · WHILE or REPEAT?</h2>
  <div id="cl1" class="card"></div>
'''

real = '''  <h2>Why choose REPEAT?</h2>
  <p>Use REPEAT ... UNTIL when you <b>do not know how many times</b> to repeat, <b>but the body must run at least once</b>. Usually that is because the thing you test does not exist until the body has made it: the input, the dice roll, the user's choice.</p>
  <div class="why2">
    <div class="card"><h4>Asking for input</h4><p>You cannot check a password, PIN or mark until it has been typed. Ask, then test.</p></div>
    <div class="card"><h4>Menus</h4><p>The menu must appear once so the user can choose. It repeats until they pick Quit.</p></div>
    <div class="card"><h4>Games of chance</h4><p>Roll, deal or spin first, then check if you have won.</p></div>
    <div class="card"><h4>Play again?</h4><p>A game is played once, then repeats until the answer is No.</p></div>
  </div>
  <h2>A menu</h2>
  <div id="cdM" class="code"></div>
  <h2>Play again?</h2>
  <div id="cdP" class="code"></div>
''' + (rw("A cash machine PIN", "The machine asks for your PIN, checks it, and asks again if it is wrong.", "REPEAT INPUT PIN UNTIL PIN = Stored. It must ask at least once.")
       + rw("A phone lock screen", "Each unlock attempt reads a code and checks it, until the code is right.", "the code only exists after the input, so the test goes at the end.")
       + rw("A game menu", "The main menu is drawn, the player picks, and it is shown again until they choose Exit.", "REPEAT ... UNTIL Choice = \"Exit\".")
       + rw("A board game", "On some squares you roll until you throw a six before you can move.", "a dice roll must happen before you can test it.")
       + rw("An online form", "If the email address is not in the right format, the form asks for it again until it is.", "validation: input inside the loop, valid condition after UNTIL."))

ex = [
    eq(1, "State", 2, "State two differences between a WHILE loop and a REPEAT ... UNTIL loop.", "Think about where the test is and how many times the body must run.",
       mk(1, "WHILE tests the condition at the start; REPEAT tests it at the end") + " " + mk(2, "a REPEAT loop always runs at least once; a WHILE loop may not run at all / WHILE repeats while TRUE, REPEAT repeats until TRUE."),
       "Describing only one of the loops. A difference names both."),
    eq(2, "Write", 4, "Write pseudocode to keep asking for a 4-digit PIN until 1234 is entered. Count the attempts and output the number of attempts.", "Set the counter before REPEAT.",
       mk(1, "Attempts ← 0 before the loop") + " " + mk(2, "REPEAT ... INPUT PIN inside the loop") + " " + mk(3, "Attempts ← Attempts + 1 inside the loop") + " " + mk(4, "UNTIL PIN = 1234, then OUTPUT Attempts")
       + ac(["Attempts ← 0", "REPEAT", "    INPUT PIN", "    Attempts ← Attempts + 1", "UNTIL PIN = 1234", "OUTPUT Attempts"]),
       "Writing UNTIL PIN <> 1234, which stops on the first wrong PIN."),
    eq(3, "Complete", 4, "Complete a trace table for this algorithm. The inputs are 8, 5, 4, 9, 3.", "The test is after each total is updated.",
       mk(1, "Num: 8, 5, 4, 9") + " " + mk(2, "Total: 0, 8, 13, 17, 26") + " " + mk(3, "Count: 0, 1, 2, 3, 4") + " " + mk(4, "Output 4 (3 is never input)"),
       "Reading all five inputs. The loop stops as soon as Total > 20.",
       pre=qc(["Total ← 0", "Count ← 0", "REPEAT", "    INPUT Num", "    Total ← Total + Num", "    Count ← Count + 1", "UNTIL Total > 20", "OUTPUT Count"])),
    eq(4, "Write", 5, "Write pseudocode for a menu. Output the options 1 Play, 2 Help, 3 Quit. Input a choice. Output \"Playing\" for 1 and \"Help\" for 2. Keep showing the menu until 3 is chosen.", "The menu must appear at least once.",
       mk(1, "REPEAT") + " " + mk(2, "OUTPUT the menu options") + " " + mk(3, "INPUT Choice") + " " + mk(4, "IF statements for 1 and 2 with the correct outputs") + " " + mk(5, "UNTIL Choice = 3")
       + ac(["REPEAT", '    OUTPUT "1 Play  2 Help  3 Quit"', "    INPUT Choice", "    IF Choice = 1", "      THEN", '        OUTPUT "Playing"', "    ENDIF", "    IF Choice = 2", "      THEN", '        OUTPUT "Help"', "    ENDIF", "UNTIL Choice = 3"]),
       "Putting OUTPUT of the menu before REPEAT, so it is only shown once."),
    eq(5, "Rewrite", 3, "Rewrite this algorithm using a REPEAT ... UNTIL loop so it does the same job.", "One INPUT inside; reverse the condition.",
       mk(1, "REPEAT ... UNTIL structure with INPUT Height inside") + " " + mk(2, "UNTIL Height >= 50 AND Height <= 250") + " " + mk(3, "only one INPUT statement")
       + ac(["REPEAT", "    INPUT Height", "UNTIL Height >= 50 AND Height <= 250"]),
       "Keeping OR in the reversed condition. OR becomes AND.",
       pre=qc(["INPUT Height", "WHILE Height < 50 OR Height > 250 DO", "    INPUT Height", "ENDWHILE"])),
    eq(6, "Explain", 2, "Explain why a REPEAT ... UNTIL loop is suitable for validating input.", "What must happen before the value can be checked?",
       mk(1, "The value must be input at least once / before it can be checked") + " " + mk(2, "REPEAT runs the body (the INPUT) first and tests the condition at the end."),
       "Saying \"it repeats until the input is right\" without saying why it must run at least once."),
    eq(7, "Identify", 3, "Identify the three errors in this guessing game and correct them.", "Check initialisation, the stop condition and how REPEAT ends.",
       mk(1, "Count is never given a start value: add Count ← 0 before REPEAT") + " " + mk(2, "UNTIL Guess <> Secret should be UNTIL Guess = Secret") + " " + mk(3, "ENDREPEAT must be removed: UNTIL ends the loop"),
       "Changing Guess ← 0, which is not an error: it is just not needed.",
       pre=qc(["Secret ← 37", "REPEAT", "    INPUT Guess", "    Count ← Count + 1", "UNTIL Guess <> Secret", "ENDREPEAT", "OUTPUT Count"])),
    eq(8, "Write", 5, "Write pseudocode for a game where Secret ← 37. The user guesses until they are right. After each wrong guess output \"Too high\" or \"Too low\". At the end output the number of guesses.", "Count before, IFs inside, UNTIL at the bottom.",
       mk(1, "Guesses ← 0 before the loop") + " " + mk(2, "REPEAT, INPUT Guess, Guesses ← Guesses + 1") + " " + mk(3, "IF Guess > Secret THEN OUTPUT \"Too high\"") + " " + mk(4, "IF Guess < Secret THEN OUTPUT \"Too low\"") + " " + mk(5, "UNTIL Guess = Secret, then OUTPUT Guesses")
       + ac(["Secret ← 37", "Guesses ← 0", "REPEAT", "    INPUT Guess", "    Guesses ← Guesses + 1", "    IF Guess > Secret", "      THEN", '        OUTPUT "Too high"', "    ENDIF", "    IF Guess < Secret", "      THEN", '        OUTPUT "Too low"', "    ENDIF", "UNTIL Guess = Secret", "OUTPUT Guesses"]),
       "Using ELSE for \"Too low\", which also prints it when the guess is right."),
]

tipshtml = tips([
    "<b>REPEAT ... UNTIL condition.</b> No DO and no ENDREPEAT.",
    "<b>Tested last, so it always runs at least once.</b>",
    "<b>UNTIL is the stop condition.</b> It stops when TRUE.",
    "<b>For validation, UNTIL describes a valid value</b>: UNTIL Mark &gt;= 0 AND Mark &lt;= 100.",
    "<b>WHILE to REPEAT: reverse the condition.</b> &lt; becomes &gt;=, = becomes &lt;&gt;, OR becomes AND.",
    "<b>Use REPEAT when the thing you test does not exist until the body runs</b>: an input, a roll, a choice.",
])

page7("lp7c", "REPEAT ... UNTIL Loops", "Post-condition loops in pseudocode: run first, test last, stop when TRUE, and lots of practice.",
      "A <b>REPEAT ... UNTIL</b> loop runs its body <b>first</b> and tests the condition at the <b>end</b>. It repeats until the condition becomes TRUE, so it always runs <b>at least once</b>.",
      dict(learn=learn, memorise=memorise, watch=watch, explore=explore, practise=practise, real=real, exam="".join(ex), tips=tipshtml))

js = [f'''
const PS1 = {J(PS1)}, PY1 = {J(PY1)}, PS2 = {J(PS2)}, PY2 = {J(PY2)}, PS3 = {J(PS3)}, PY3 = {J(PY3)};
flow($("#aR1"), {{ label: "REPEAT loop flowchart", pseudo: PS1, py: PY1, chart: {J(C1)}, frames: {anim_pw(["cat", "1234", "open"])} }});
flow($("#aR2"), {{ label: "REPEAT loop, right first time", pseudo: PS1, py: PY1, chart: {J(C1)}, frames: {anim_pw(["open"])} }});
flow($("#aR3"), {{ label: "Roll until a six", pseudo: PS2, py: PY2, chart: {J(C2)}, frames: {anim_dice([4, 2, 6])} }});
tr($("#aR4"), {{ label: "REPEAT validation", title: "Validation with a message", pseudo: PS3, py: PY3, frames: {anim3()} }});
Lib.codePanel($("#cdA"), {{ pseudo: PS1, py: PY1 }});
Lib.codePanel($("#cdB"), {{ pseudo: ["REPEAT", "    INPUT Mark", "UNTIL Mark >= 0 AND Mark <= 100"], py: ["while True:", "    mark = int(input())", "    if mark >= 0 and mark <= 100:", "        break"] }});
Lib.codePanel($("#cdC"), {{ pseudo: PS3, py: PY3 }});
Lib.codePanel($("#cdM"), {{ pseudo: ["REPEAT", '    OUTPUT "1 Play  2 Scores  3 Help  4 Quit"', "    INPUT Choice", "    IF Choice = 1", "      THEN", '        OUTPUT "Starting game"', "    ENDIF", "UNTIL Choice = 4", 'OUTPUT "Goodbye"'],
  py: ["while True:", '    print("1 Play  2 Scores  3 Help  4 Quit")', "    choice = int(input())", "    if choice == 1:", '        print("Starting game")', "    if choice == 4:", "        break", 'print("Goodbye")'] }});
Lib.codePanel($("#cdP"), {{ pseudo: ["REPEAT", '    OUTPUT "Playing a round..."', '    OUTPUT "Play again? (Y/N)"', "    INPUT Answer", 'UNTIL Answer = "N"'], py: ["while True:", '    print("Playing a round...")', '    print("Play again? (Y/N)")', "    answer = input()", '    if answer == "N":', "        break"] }});
''', r'''
/* ---------- Memorise ---------- */
recall($("#rc1"), { lines: ["[[1:REPEAT]]", "    [[2:INPUT]] [[3:Password]]", '[[1:UNTIL]] Password [[2:=]] [[3:"open"]]'] });
recall($("#rc2"), { lines: ["[[1:REPEAT]]", "    [[2:INPUT]] Mark", "[[1:UNTIL]] Mark [[3:>=]] 0 [[2:AND]] Mark [[3:<=]] 100"] });
recall($("#rc3"), { lines: ["Guesses ← [[2:0]]", "[[1:REPEAT]]", "    [[3:INPUT]] Guess", "    Guesses ← [[2:Guesses + 1]]", "[[1:UNTIL]] Guess [[2:=]] [[3:7]]", "[[3:OUTPUT]] Guesses"] });
const N4 = "    ";
Lib.order($("#o1"), { prompt: "Put the PIN loop in order.", items: ["Attempts ← 0", "REPEAT", N4 + "INPUT PIN", N4 + "Attempts ← Attempts + 1", "UNTIL PIN = 1234", "OUTPUT Attempts"], done: "Set up, REPEAT, body, UNTIL, then output." });
Lib.order($("#o2"), { prompt: "Put the validation with a message in order.", items: ["REPEAT", N4 + "INPUT Mark", N4 + "IF Mark < 0 OR Mark > 100", N4 + N4 + 'THEN OUTPUT "Out of range"', N4 + "ENDIF", "UNTIL Mark >= 0 AND Mark <= 100"], done: "The IF sits inside the loop, between REPEAT and UNTIL." });

/* ---------- Explore ---------- */
(() => {
  const once = () => { const r = []; let d; do { d = 1 + Math.floor(Math.random() * 6); r.push(d); } while (d !== 6 && r.length < 200); return r; };
  $("#d1").onclick = () => { const r = once(); $("#dchips").innerHTML = r.map((x) => `<span${x === 6 ? ' style="border-color:var(--good)"' : ""}>${x}</span>`).join("");
    $("#dvd").innerHTML = r.length === 1 ? "A six first time: <b>1 pass</b>. The body still had to run once to find out." : `<b>${r.length} passes</b>. The loop tested UNTIL Roll = 6 after every roll.`; };
  $("#d1000").onclick = () => { let s = 0, mx = 0, ones = 0; for (let i = 0; i < 1000; i++) { const n = once().length; s += n; mx = Math.max(mx, n); if (n === 1) ones++; }
    $("#dchips").innerHTML = ""; $("#dvd").innerHTML = `1000 runs: average <b>${(s / 1000).toFixed(1)}</b> passes, longest <b>${mx}</b>, and <b>${ones}</b> runs needed only 1 pass. No run had 0 passes: REPEAT always runs at least once.`; };
})();
(() => {
  const cp = Lib.codePanel($("#gcode"), { pseudo: ["Guesses ← 0", "REPEAT", "    INPUT Guess", "    Guesses ← Guesses + 1", "    IF Guess > Secret THEN OUTPUT \"Too high\" ENDIF", "    IF Guess < Secret THEN OUTPUT \"Too low\" ENDIF", "UNTIL Guess = Secret", 'OUTPUT "Got it in ", Guesses'],
    py: ["guesses = 0", "while True:", "    guess = int(input())", "    guesses = guesses + 1", '    if guess > secret: print("Too high")', '    if guess < secret: print("Too low")', "    if guess == secret: break", 'print("Got it in", guesses)'] });
  let secret, n, done; const log = $("#glog");
  const add = (h) => { log.innerHTML += h + "<br>"; log.scrollTop = log.scrollHeight; };
  const fresh = () => { secret = 1 + Math.floor(Math.random() * 50); n = 0; done = false; log.innerHTML = '<span class="dim">Guesses ← 0. REPEAT: into the body. INPUT Guess is waiting.</span><br>'; cp.hl([2], [2]); $("#gin").value = ""; };
  const go = () => { const v = $("#gin").value.trim(); if (done || v === "" || isNaN(+v)) return; const g = +v; $("#gin").value = ""; n++;
    const msg = g > secret ? '<span class="bad">Too high</span>' : g < secret ? '<span class="bad">Too low</span>' : "";
    add(`Pass ${n}: Guess ← <b>${g}</b>, Guesses ← ${n}${msg ? ". " + msg : ""}. UNTIL ${g} = Secret is <b class="${g === secret ? "good" : "bad"}">${g === secret ? "TRUE" : "FALSE"}</b>${g === secret ? "" : ": back to REPEAT"}.`);
    if (g === secret) { add(`<span class="good">OUTPUT "Got it in ${n}". The loop ran ${n} time${n > 1 ? "s" : ""}.</span>`); done = true; cp.hl([7], [7]); } else cp.hl([2], [2]); };
  $("#ggo").onclick = go; $("#gin").addEventListener("keydown", (e) => e.key === "Enter" && go()); $("#gnew").onclick = fresh; fresh();
})();
(() => {
  const cp = Lib.codePanel($("#ncode"), { pseudo: ["REPEAT", '    OUTPUT "1 Play  2 Scores  3 Help  4 Quit"', "    INPUT Choice", "UNTIL Choice = 4", 'OUTPUT "Goodbye"'], py: ["while True:", '    print("1 Play  2 Scores  3 Help  4 Quit")', "    choice = int(input())", "    if choice == 4:", "        break", 'print("Goodbye")'] });
  const N = { 1: "Play", 2: "Scores", 3: "Help", 4: "Quit" }; let p, done; const log = $("#nlog");
  const add = (h) => { log.innerHTML += h + "<br>"; log.scrollTop = log.scrollHeight; };
  const reset = () => { p = 1; done = false; log.innerHTML = '<span class="dim">Pass 1: OUTPUT the menu. INPUT Choice is waiting.</span><br>'; cp.hl([1, 2], [1, 2]); };
  $$("[data-c]").forEach((b) => (b.onclick = () => { if (done) return; const c = +b.dataset.c;
    add(`Pass ${p}: Choice ← <b>${c}</b> (${N[c]}). UNTIL ${c} = 4 is <b class="${c === 4 ? "good" : "bad"}">${c === 4 ? "TRUE" : "FALSE"}</b>.`);
    if (c === 4) { add(`<span class="good">OUTPUT "Goodbye". The menu was shown ${p} time${p > 1 ? "s" : ""}.</span>`); done = true; cp.hl([4], [5]); }
    else { p++; add(`<span class="dim">Pass ${p}: OUTPUT the menu again. INPUT Choice is waiting.</span>`); } }));
  $("#nre").onclick = reset; reset();
})();
Lib.slider($("#w1"), { id: "ws", label: "Starting value of Number ", min: 0, max: 6, value: 4, onInput: (n0) => {
  let w = [], r = [], n = n0; while (n < 3) { w.push(n); n++; }
  n = n0; do { r.push(n); n++; } while (!(n >= 3));
  $("#wn").textContent = w.length; $("#rn").textContent = r.length; $("#wo").textContent = w.join(" ") || "(nothing)"; $("#ro").textContent = r.join(" ");
  $("#wvd").innerHTML = n0 >= 3 ? `Start ${n0}: the WHILE test fails straight away, so <b>0 passes</b>. REPEAT runs the body <b>once</b> and outputs ${n0} before it tests.` : `Start ${n0}: both give ${w.length} pass${w.length > 1 ? "es" : ""}. They only differ when the stop condition is already met at the start.`; } });

/* ---------- Practise ---------- */
gaps($("#g1"), { prompt: "a) Keep asking for the password until it is \"open\".", lines: ["[[REPEAT]]", "    INPUT Password", '[[UNTIL]] Password [[=]] "open"'] });
gaps($("#g2"), { prompt: "b) Keep asking until the mark is from 0 to 100.", lines: ["REPEAT", "    INPUT Mark", "UNTIL Mark [[>=]] 0 [[AND]] Mark [[<=]] 100"] });
gaps($("#g3"), { prompt: "c) Count the rolls until a six.", lines: ["Rolls ← [[0]]", "REPEAT", "    Roll ← ROUND(RANDOM() * 5, 0) + 1", "    Rolls ← [[Rolls + 1|Rolls+1]]", "[[UNTIL]] Roll = [[6]]", "OUTPUT Rolls"] });
gaps($("#g4"), { prompt: "d) A menu that repeats until 3 (Quit) is chosen.", lines: ["REPEAT", '    OUTPUT "1 Play  2 Help  3 Quit"', "    INPUT [[Choice]]", "    IF Choice = 1", "      THEN", '        OUTPUT "Starting"', "    ENDIF", "UNTIL Choice [[=]] [[3]]"] });
gaps($("#g5"), { prompt: "e) Add numbers until the total is over 100.", lines: ["Total ← 0", "[[REPEAT]]", "    INPUT Num", "    Total ← [[Total + Num|Total+Num|Num + Total]]", "UNTIL Total [[>]] 100", "OUTPUT Total"] });
gaps($("#g6"), { prompt: "f) Keep asking until the answer is Y or N.", lines: ["REPEAT", '    OUTPUT "Play again? (Y/N)"', "    INPUT Answer", 'UNTIL Answer = "Y" [[OR]] Answer = [["N"|N]]'] });
const cq = (l) => `<span class="cq">${l.map(Lib.esc).join("\n")}</span>`;
Lib.calc($("#c1"), { qs: [
  { q: cq(["N ← 0", "REPEAT", "    N ← N + 3", "UNTIL N >= 10"]), a: 4, hint: "Test after each add.", sol: "3, 6, 9, 12. 12 >= 10 stops it: 4 passes." },
  { q: cq(["N ← 50", "REPEAT", "    N ← N + 1", "UNTIL N > 10"]), a: 1, hint: "The condition is already met. Does that matter?", sol: "The body runs once (N = 51), then 51 > 10 is TRUE: 1 pass." },
  { q: cq(["X ← 1", "REPEAT", "    X ← X * 2", "UNTIL X > 30"]), a: 5, hint: "2, 4, 8 ...", sol: "2, 4, 8, 16, 32: 5 passes." },
  { q: "REPEAT INPUT Num UNTIL Num > 4. The inputs are 3, 8, 5. How many passes?", a: 2, hint: "Stop at the first input above 4.", sol: "3 (FALSE), 8 (TRUE): 2 passes. 5 is never read." },
  { q: "The password loop gets \"open\" as the first input. How many passes?", a: 1, hint: "Where is the test?", sol: "1. The body runs, then the test is TRUE." },
  { q: cq(["N ← 100", "REPEAT", "    N ← N DIV 10", "UNTIL N = 0"]), a: 3, hint: "100 → 10 → ...", sol: "10, 1, 0: 3 passes." }] });
Lib.calc($("#c2"), { qs: [
  { q: cq(["N ← 1", "REPEAT", "    OUTPUT N", "    N ← N + 2", "UNTIL N > 7"]), t: ["1357", "1,3,5,7"], ph: "output", hint: "Output, add 2, test.", sol: "1 3 5 7. N becomes 9, then 9 > 7 stops it." },
  { q: cq(["N ← 10", "REPEAT", "    OUTPUT N", "    N ← N + 1", "UNTIL N > 5"]), t: ["10"], ph: "output", hint: "The body runs before the test.", sol: "10. Once, then 11 > 5 is TRUE." },
  { q: cq(["Total ← 0", "N ← 0", "REPEAT", "    N ← N + 1", "    Total ← Total + N", "UNTIL Total > 10", "OUTPUT N, Total"]), t: ["515", "5,15"], ph: "output", hint: "Total: 1, 3, 6, 10, ...", sol: "10 is not > 10, so one more: N 5, Total 15." },
  { q: cq(["X ← 2", "REPEAT", "    X ← X * X", "UNTIL X > 100", "OUTPUT X"]), a: 256, hint: "Square each time.", sol: "4, 16, 256." },
  { q: cq(["Count ← 5", "REPEAT", "    OUTPUT Count", "    Count ← Count - 2", "UNTIL Count < 0"]), t: ["531", "5,3,1"], ph: "output", hint: "Count goes 5, 3, 1, -1.", sol: "5 3 1" },
  { q: cq(["A ← 1", "B ← 1", "REPEAT", "    C ← A + B", "    A ← B", "    B ← C", "UNTIL C > 10", "OUTPUT C"]), a: 13, hint: "C: 2, 3, 5, 8 ...", sol: "2, 3, 5, 8, 13. 13 > 10 stops it." }] });
ttab($("#tt1"), { prompt: "a) The inputs are 4, 9, 6.", code: ["Total ← 0", "REPEAT", "    INPUT Num", "    Total ← Total + Num", "UNTIL Total >= 15", "OUTPUT Total"], cols: ["Num", "Total", "OUTPUT"],
  rows: [["", "=0", ""], ["4", "4", ""], ["9", "13", ""], ["6", "19", ""], ["", "", "19"]], done: "19 >= 15, so the loop stops after 3 passes." });
ttab($("#tt2"), { prompt: "b) Secret is 12. The inputs are 20, 5, 12.", code: ["Count ← 0", "REPEAT", "    INPUT Guess", "    Count ← Count + 1", "    IF Guess <> 12", "      THEN", '        OUTPUT "Wrong"', "    ENDIF", "UNTIL Guess = 12", "OUTPUT Count"], cols: ["Guess", "Count", "OUTPUT"],
  rows: [["", "=0", ""], ["20", "1", "Wrong"], ["5", "2", "Wrong"], ["12", "3", ""], ["", "", "3"]], done: "Count is the number of passes." });
Lib.quiz($("#qz1"), { qs: [
  { q: "What is wrong?" + cq(["REPEAT", "    INPUT Mark", "UNTIL Mark >= 0", "ENDREPEAT"]), opts: ["There is no ENDREPEAT: UNTIL ends the loop", "UNTIL should be WHILE", "It needs DO", "Nothing"], a: 0, why: "REPEAT ... UNTIL has only two keywords." },
  { q: "This should keep asking until the password is right. What is wrong?" + cq(["REPEAT", "    INPUT Password", 'UNTIL Password <> "open"']), opts: ["<> should be =", "It needs INPUT before REPEAT", "UNTIL should be at the top", "Nothing"], a: 0, why: "UNTIL is the stop condition: stop when it IS \"open\"." },
  { q: "Why does this accept any mark?" + cq(["REPEAT", "    INPUT Mark", "UNTIL Mark >= 0 OR Mark <= 100"]), opts: ["OR should be AND: every number is >= 0 or <= 100", ">= should be >", "It needs an IF", "REPEAT cannot validate"], a: 0, why: "A valid mark must meet both parts, so AND." },
  { q: "What is wrong?" + cq(["REPEAT", "    INPUT Guess", "    Count ← Count + 1", "UNTIL Guess = 7"]), opts: ["Count has no start value: add Count ← 0 before REPEAT", "Count should go after UNTIL", "Guess needs a start value", "Nothing"], a: 0, why: "A counter must be set to 0 before the loop." },
  { q: "Why does this never reach 50 for most inputs?" + cq(["REPEAT", "    Total ← 0", "    INPUT Num", "    Total ← Total + Num", "UNTIL Total > 50"]), opts: ["Total ← 0 is inside the loop, so it resets every pass", "UNTIL should be >= 50", "INPUT should be before REPEAT", "Nothing"], a: 0, why: "Set totals before the loop." },
  { q: "Why does this never stop?" + cq(["N ← 1", "REPEAT", "    OUTPUT N", "    N ← N + 2", "UNTIL N = 10"]), opts: ["N is always odd, so it is never equal to 10", "OUTPUT must come after N ← N + 2", "N should start at 0", "REPEAT loops cannot count"], a: 0, why: "Use UNTIL N >= 10 so jumping past still stops it." }] });
Lib.match($("#mt1"), { prompt: "Match each WHILE condition to the UNTIL condition that does the same job.", pairs: [["WHILE Num <> -1", "UNTIL Num = -1"], ["WHILE Lives > 0", "UNTIL Lives <= 0"], ["WHILE Total < 100", "UNTIL Total >= 100"], ["WHILE Guess <> Secret", "UNTIL Guess = Secret"], ["WHILE Age < 0 OR Age > 120", "UNTIL Age >= 0 AND Age <= 120"]], done: "Reverse each part, and swap OR for AND." });
Lib.classify($("#cl1"), { prompt: "WHILE or REPEAT?", buckets: [{ label: "REPEAT (at least once)" }, { label: "WHILE (maybe 0 times)" }], items: [
  { text: "Show a menu, until the user picks Quit", b: 0 }, { text: "Ask for a PIN until it is correct", b: 0 }, { text: "Roll a dice until you get a 6", b: 0 }, { text: "Ask \"Play again?\" until the answer is Y or N", b: 0 }, { text: "Keep guessing until the number is found", b: 0 },
  { text: "Serve customers while the queue is not empty", b: 1 }, { text: "Add numbers until -1, which could be the first value", b: 1 }, { text: "Heat the room while it is below 20°C", b: 1 }, { text: "Keep the game running while Lives > 0", b: 1 }, { text: "Re-ask for an age that was already input before the loop", b: 1 }],
  done: "Must happen at least once: REPEAT. Might not be needed at all: WHILE." });
Lib.cards($("#fc1"), { cards: [
  ["Post-condition loop", "A loop that tests its condition after the body: REPEAT ... UNTIL. It always runs at least once."],
  ["REPEAT", "Marks the start of the loop. No condition is tested here."],
  ["UNTIL", "Ends the loop and holds the stop condition. The loop ends when it is TRUE."],
  ["Stop condition", "The condition after UNTIL. FALSE means go round again; TRUE means stop."],
  ["At least once", "The body of a REPEAT loop always runs once before any test."],
  ["Reversing a condition", "Turning a WHILE (keep going) condition into an UNTIL (stop) condition: < becomes >=, = becomes <>, OR becomes AND."],
  ["Validation", "Checking that input is sensible, and asking again until it is."],
  ["while True / break", "How Python writes a loop that tests at the end, because it has no REPEAT."]] });
''']
write_js7("lp7c", js)
