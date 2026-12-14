"""7.3 resource: bubble sort (slug ig-cs-bubble-sort)."""
from smk import *

SWAP = ["    IF Num[Index] > Num[Index + 1]", "      THEN", "        Temp ← Num[Index]", "        Num[Index] ← Num[Index + 1]", "        Num[Index + 1] ← Temp", "    ENDIF"]
PYSWAP = ["    if num[index] > num[index + 1]:", "        temp = num[index]", "        num[index] = num[index + 1]", "        num[index + 1] = temp"]
ind = lambda lines: ["    " + x for x in lines]

ex = Ex()
ex.head("Step 1: swapping two values", "A bubble sort is built from swaps. Swapping needs a spare variable, like using an empty cup to swap two drinks.")
ex.add("Swap two numbers", "Without Temp, one value would be lost.",
       ["A ← 3", "B ← 8", "Temp ← A", "A ← B", "B ← Temp", "OUTPUT A, B"], ["a = 3", "b = 8", "temp = a", "a = b", "b = temp", "print(a, b)"])
ex.add("Swap only if needed", "Put the smaller number first.",
       ["INPUT A", "INPUT B", "IF A > B", "  THEN", "    Temp ← A", "    A ← B", "    B ← Temp", "ENDIF", "OUTPUT A, B"],
       ["a = int(input())", "b = int(input())", "if a > b:", "    temp = a", "    a = b", "    b = temp", "print(a, b)"], [9, 2])
ex.head("Step 2: one pass", "Go along the list once, comparing each pair of neighbours. The biggest value ends up last.")
ex.add("One pass of 4 numbers", "4 numbers make 3 pairs, so Index stops at 3.",
       ["Num ← [6, 2, 9, 4]", "FOR Index ← 1 TO 3"] + SWAP + ["NEXT Index", "OUTPUT Num"],
       ["num = [6, 2, 9, 4]", "for index in range(3):"] + PYSWAP + ["print(num)"])
ex.head("Step 3: repeat the passes", "Put the pass inside another loop. N items need at most N − 1 passes.")
ex.add("Sort 4 numbers", "The whole bubble sort, smallest to largest.",
       ["Num ← [6, 2, 9, 4]", "FOR Pass ← 1 TO 3", "    FOR Index ← 1 TO 3"] + ind(SWAP) + ["    NEXT Index", "NEXT Pass", "OUTPUT Num"],
       ["num = [6, 2, 9, 4]", "for pass_num in range(3):", "    for index in range(3):"] + ind(PYSWAP) + ["print(num)"])
ex.add("Largest first", "Only one symbol changes: &gt; becomes &lt;.",
       ["Num ← [6, 2, 9, 4]", "FOR Pass ← 1 TO 3", "    FOR Index ← 1 TO 3"] + [x.replace("] > Num", "] < Num") for x in ind(SWAP)] + ["    NEXT Index", "NEXT Pass", "OUTPUT Num"],
       ["num = [6, 2, 9, 4]", "for pass_num in range(3):", "    for index in range(3):"] + [x.replace("] > num", "] < num") for x in ind(PYSWAP)] + ["print(num)"])
ex.add("Sort names", "Words sort into alphabetical order with the same code.",
       ['Name ← ["Zed", "Amy", "Max"]', "FOR Pass ← 1 TO 2", "    FOR Index ← 1 TO 2", "        IF Name[Index] > Name[Index + 1]", "          THEN", "            Temp ← Name[Index]", "            Name[Index] ← Name[Index + 1]", "            Name[Index + 1] ← Temp", "        ENDIF", "    NEXT Index", "NEXT Pass", "OUTPUT Name"],
       ['name = ["Zed", "Amy", "Max"]', "for pass_num in range(2):", "    for index in range(2):", "        if name[index] > name[index + 1]:", "            temp = name[index]", "            name[index] = name[index + 1]", "            name[index + 1] = temp", "print(name)"])
ex.head("Step 4: stop when it is sorted", "If a whole pass makes no swaps, the list is in order, so the program can stop.")
ex.add("Using a flag", "Swapped records whether anything moved.",
       ["Num ← [2, 1, 3, 4, 5]", "REPEAT", "    Swapped ← FALSE", "    FOR Index ← 1 TO 4", "        IF Num[Index] > Num[Index + 1]", "          THEN", "            Temp ← Num[Index]", "            Num[Index] ← Num[Index + 1]", "            Num[Index + 1] ← Temp", "            Swapped ← TRUE", "        ENDIF", "    NEXT Index", "UNTIL NOT Swapped", "OUTPUT Num"],
       ["num = [2, 1, 3, 4, 5]", "swapped = True", "while swapped:", "    swapped = False", "    for index in range(4):", "        if num[index] > num[index + 1]:", "            temp = num[index]", "            num[index] = num[index + 1]", "            num[index + 1] = temp", "            swapped = True", "print(num)"])

PS = ["FOR Pass ← 1 TO 4", "    FOR Index ← 1 TO 4"] + ind(SWAP) + ["    NEXT Index", "NEXT Pass"]
PY = ["for pass_num in range(4):", "    for index in range(4):"] + ind(PYSWAP)


def anim_sort(src, passes):
    a = list(src); n = len(a); r = R(["Pass", "Index", "Temp"])
    r.f("Compare neighbours from left to right. Swap when the left one is bigger.", [0], [0], cells=list(a), cc={})
    done = {}
    for p in range(1, passes + 1):
        r.v["Pass"] = p
        for i in range(n - 1):
            r.v["Index"] = i + 1
            big = a[i] > a[i + 1]
            r.f(f"Pass {p}: compare positions {i + 1} and {i + 2}.", [1, 2], [1, 2], hl=["Index"], cells=list(a), cc={**done, i: "cur", i + 1: "cur"}, cond=[f"{a[i]} > {a[i + 1]}", big])
            if big:
                r.v["Temp"] = a[i]; a[i], a[i + 1] = a[i + 1], a[i]
                r.f("Swap them, using Temp.", [4, 5, 6], [3, 4, 5], hl=["Temp"], cells=list(a), cc={**done, i: "warn", i + 1: "warn"})
        done[n - p] = "sorted"
        r.f(f"End of pass {p}. <b>{a[n - p]}</b> is in its final place.", [9], [1], cells=list(a), cc=dict(done))
    return r.js()


learn = '''  <h2>How it works</h2>
  <p>A <span class="kw">bubble sort</span> goes through a list comparing <b>neighbours</b>. If a pair is in the wrong order, they swap. Each full trip is a <span class="kw">pass</span>. The biggest value "bubbles" to the end first.</p>
  <div class="tw"><table class="t"><tr><th>Start</th><td>5</td><td>3</td><td>8</td><td>1</td></tr>
    <tr><th>Compare 5, 3: swap</th><td>3</td><td>5</td><td>8</td><td>1</td></tr>
    <tr><th>Compare 5, 8: no swap</th><td>3</td><td>5</td><td>8</td><td>1</td></tr>
    <tr><th>Compare 8, 1: swap</th><td>3</td><td>5</td><td>1</td><td><b>8</b></td></tr>
    <tr><th>After pass 2</th><td>3</td><td>1</td><td><b>5</b></td><td><b>8</b></td></tr>
    <tr><th>After pass 3</th><td><b>1</b></td><td><b>3</b></td><td><b>5</b></td><td><b>8</b></td></tr></table></div>
  <h2>The swap</h2>
  <div class="tip"><b class="h">Three lines, in this order</b><code>Temp ← A</code>, then <code>A ← B</code>, then <code>B ← Temp</code>. The end of one line is the start of the next.</div>
  <div class="warn"><b class="h">Stop one short</b>With 10 items, Index goes 1 to 9. At Index 10 there is no item 11 to compare with.</div>
'''
watch = '''  <h2>1 · One pass</h2><div id="a1"></div>
  <h2>2 · The full sort</h2><div id="a2"></div>
'''
memorise = '''  <h2>Learn it in two pieces</h2>
  <p>First the swap, then the loops around it.</p>
  <div id="rc1" class="card"></div><div id="rc2" class="card"></div><div id="o1" class="card"></div>
'''
explore = '''  <h2>Pass-by-pass lab</h2>
  <p>Type up to 10 numbers and see the list after every pass.</p>
  <div class="card"><div class="inrow"><input id="li" value="7 4 9 1 6" aria-label="Numbers to sort"></div><div id="lt"></div></div>
'''
practise = '''  <h2>1 · Fill the gaps</h2>
  <div id="g1" class="card"></div><div id="g2" class="card"></div>
  <h2>2 · Write the list after one pass</h2>
  <p>Smallest to largest. Type the numbers with no spaces.</p>
  <div id="c1"></div>
  <h2>3 · Trace table</h2>
  <div id="tt1" class="card"></div>
  <h2>4 · Spot the error</h2>
  <div id="qz1"></div>
'''
real = (rw("Lining up by height", "Neighbours swap places until everyone is in order.", "compare adjacent items and swap.")
        + rw("Leaderboard", "Scores are sorted from highest to lowest.", "change > to < for descending order.")
        + rw("Alphabetical register", "Names are sorted A to Z.", "text can be compared like numbers.")
        + rw("Why not always bubble sort?", "It is easy to write but slow for very large lists.", "suitable for short or nearly sorted lists, especially with a flag."))
exam = "".join([
    eq(1, "Describe", 4, "Describe how a bubble sort puts a list into ascending order.", "Neighbours, swap, passes, when to stop.",
       mk(1, "Compare each pair of neighbouring items") + " " + mk(2, "swap them if they are in the wrong order") + " " + mk(3, "repeat through the whole list in passes") + " " + mk(4, "until a pass makes no swaps."), "Saying only \"it swaps numbers\"."),
    eq(2, "Complete", 2, "Write the list 7, 2, 8, 3, 5 after one pass of a bubble sort (ascending).", "Work along the pairs, using the new list each time.",
       mk(1, "7 moves past 2; 8 moves past 3 and 5") + " " + mk(2, "2, 7, 3, 5, 8"), "Sorting the whole list."),
    eq(3, "Explain", 2, "Explain why a temporary variable is needed when swapping two values.", "What happens to A after A ← B?",
       mk(1, "Assigning one value to the other overwrites it") + " " + mk(2, "so a copy must be kept in the temporary variable."), "Saying \"to make it work\"."),
    eq(4, "Write", 6, "The array Score[1:50] is filled. Write pseudocode to sort it into ascending order using a bubble sort.", "Flag, inner loop, compare, swap, repeat.",
       mk(1, "outer loop that repeats the passes") + " " + mk(2, "a flag set to FALSE at the start of each pass") + " " + mk(3, "FOR Index ← 1 TO 49") + " " + mk(4, "IF Score[Index] > Score[Index + 1]") + " " + mk(5, "correct three-line swap") + " " + mk(6, "set the flag and stop when no swaps")
       + ac(["REPEAT", "    Swapped ← FALSE", "    FOR Index ← 1 TO 49", "        IF Score[Index] > Score[Index + 1]", "          THEN", "            Temp ← Score[Index]", "            Score[Index] ← Score[Index + 1]", "            Score[Index + 1] ← Temp", "            Swapped ← TRUE", "        ENDIF", "    NEXT Index", "UNTIL NOT Swapped"]),
       "Looping Index to 50, which goes past the end of the array."),
])
tipshtml = tips(["<b>Compare neighbours, swap if wrong.</b>", "<b>Temp ← A, A ← B, B ← Temp.</b>", "Inner loop goes to <b>N − 1</b>.", "After pass 1 only the <b>largest</b> is guaranteed to be in place.", "A <b>flag</b> stops the sort early."])

js = [anim("a1", "One pass of a bubble sort", "One pass", PS, PY, anim_sort([5, 3, 8, 1, 4], 1)), anim("a2", "Full bubble sort", "Full sort", PS, PY, anim_sort([5, 3, 8, 1, 4], 4)), r'''
recall($("#rc1"), { prompt: "The swap", lines: ["[[2:IF]] A [[1:>]] B", "  [[2:THEN]]", "    [[1:Temp]] ← [[2:A]]", "    [[3:A]] ← [[2:B]]", "    [[3:B]] ← [[1:Temp]]", "[[3:ENDIF]]"] });
recall($("#rc2"), { prompt: "The loops (10 items)", lines: ["[[1:FOR]] Pass ← 1 TO [[2:9]]", "    [[1:FOR]] Index ← 1 TO [[2:9]]", "        IF N[Index] [[1:>]] N[[[2:Index + 1]]]", "          THEN", "            Temp ← N[Index]", "            N[Index] ← N[[[3:Index + 1]]]", "            N[Index + 1] ← [[3:Temp]]", "        ENDIF", "    [[1:NEXT]] Index", "[[1:NEXT]] Pass"] });
const N4 = "    ";
Lib.order($("#o1"), { prompt: "Put one pass in order.", items: ["FOR Index ← 1 TO 9", N4 + "IF N[Index] > N[Index + 1]", N4 + N4 + "Temp ← N[Index]", N4 + N4 + "N[Index] ← N[Index + 1]", N4 + N4 + "N[Index + 1] ← Temp", N4 + "ENDIF", "NEXT Index"], done: "Compare, save, move, put back." });
(() => { const go = () => { const a = nums($("#li").value, 10); let rows = `<tr><td>start</td><td>${a.join("  ")}</td><td></td></tr>`; for (let p = 1; p < a.length; p++) { let s = 0; for (let i = 0; i < a.length - 1; i++) if (a[i] > a[i + 1]) { [a[i], a[i + 1]] = [a[i + 1], a[i]]; s++; } rows += `<tr><td>${p}</td><td>${a.join("  ")}</td><td>${s}</td></tr>`; if (!s) break; } $("#lt").innerHTML = `<div class="tw"><table class="t"><tr><th>Pass</th><th>List</th><th>Swaps</th></tr>${rows}</table></div>`; }; $("#li").oninput = go; go(); })();
gaps($("#g1"), { prompt: "a) Swap X and Y.", lines: ["Temp ← [[X]]", "X ← [[Y]]", "Y ← [[Temp]]"] });
gaps($("#g2"), { prompt: "b) One pass of a list of 8 items.", lines: ["FOR Index ← 1 TO [[7]]", "    IF L[Index] [[>]] L[Index [[+]] 1]", "      THEN", "        Temp ← L[ [[Index]] ]", "        L[Index] ← L[Index + 1]", "        L[Index + 1] ← [[Temp]]", "    ENDIF", "NEXT Index"] });
Lib.calc($("#c1"), { qs: [
  { q: "4, 1, 3, 2", t: ["1324"], ph: "numbers", sol: "1, 3, 2, 4." },
  { q: "9, 5, 7, 2", t: ["5729"], ph: "numbers", sol: "5, 7, 2, 9." },
  { q: "1, 2, 3, 4", t: ["1234"], ph: "numbers", sol: "No swaps: already sorted." },
  { q: "8, 6, 4, 2", t: ["6428"], ph: "numbers", sol: "8 moves all the way to the end." }] });
ttab($("#tt1"), { prompt: "One pass of [3, 1, 2]. Fill the list after each comparison.", code: ["FOR Index ← 1 TO 2", "    IF N[Index] > N[Index + 1]", "      THEN", "        Temp ← N[Index]", "        N[Index] ← N[Index + 1]", "        N[Index + 1] ← Temp", "    ENDIF", "NEXT Index"], cols: ["Index", "Temp", "N[1]", "N[2]", "N[3]"],
  rows: [["", "", "=3", "=1", "=2"], ["=1", "3", "1", "3", ""], ["=2", "3", "", "2", "3"]], done: "3 has bubbled to the end." });
Lib.quiz($("#qz1"), { qs: [
  { q: "A ← B then B ← A is used to swap. What happens?", opts: ["Both end up with B's old value", "They swap", "Both become 0", "An error always"], a: 0, why: "A's old value was overwritten." },
  { q: "A list has 6 items. Index should go from 1 to…", opts: ["5", "6", "7", "1"], a: 0, why: "Index + 1 must not pass 6." },
  { q: "A pass makes no swaps. This means…", opts: ["The list is sorted", "The sort has failed", "The list is empty", "Start again"], a: 0, why: "Every pair is already in order." }] });
Lib.cards($("#fc1"), { cards: [["Bubble sort", "Sorting by repeatedly comparing and swapping neighbouring items."], ["Pass", "One trip along the list."], ["Ascending", "Smallest to largest."], ["Descending", "Largest to smallest."], ["Temporary variable", "Holds a value so it is not lost during a swap."]] });
''']

page("sm5", "Bubble Sort", "Sorting a list by swapping neighbours, built up one step at a time.",
     "Compare each pair of <b>neighbours</b> and <b>swap</b> them if they are in the wrong order. Repeat until the list is sorted.",
     learn, ex, watch, memorise, explore, practise, real, exam, tipshtml, js)
