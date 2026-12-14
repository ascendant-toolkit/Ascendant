"""7.3 resource: totalling (slug ig-cs-totalling)."""
from smk import *

ex = Ex()
ex.head("Start here: one value at a time", "No arrays. The program reads a number, adds it to the total, then reads the next one.")
ex.add("Three sweets, no loop", "The longest way, to see what a running total does.",
       ["Total ← 0", "INPUT Price", "Total ← Total + Price", "INPUT Price", "Total ← Total + Price", "INPUT Price", "Total ← Total + Price", "OUTPUT Total"],
       ["total = 0", "price = int(input())", "total = total + price", "price = int(input())", "total = total + price", "price = int(input())", "total = total + price", "print(total)"], [4, 2, 5])
ex.add("Five numbers with a loop", "The same two lines, repeated by FOR.",
       ["Total ← 0", "FOR Count ← 1 TO 5", "    INPUT Number", "    Total ← Total + Number", "NEXT Count", "OUTPUT Total"],
       ["total = 0", "for count in range(5):", "    number = int(input())", "    total = total + number", "print(total)"], [3, 8, 1, 6, 2])
ex.add("Steps in a week", "A watch adds up the steps walked on 7 days.",
       ["Total ← 0", "FOR Day ← 1 TO 7", "    INPUT Steps", "    Total ← Total + Steps", "NEXT Day", 'OUTPUT "Steps this week: ", Total'],
       ["total = 0", "for day in range(7):", "    steps = int(input())", "    total = total + steps", 'print("Steps this week:", total)'], [4000, 5200, 3100, 6000, 4500, 9000, 2000])
ex.add("Goals in a season", "A football team played 6 matches.",
       ["Goals ← 0", "FOR Match ← 1 TO 6", "    INPUT Scored", "    Goals ← Goals + Scored", "NEXT Match", "OUTPUT Goals"],
       ["goals = 0", "for match in range(6):", "    scored = int(input())", "    goals = goals + scored", "print(goals)"], [2, 0, 3, 1, 1, 4])
ex.head("A little more", "The loop is still the same shape.")
ex.add("How many items?", "Ask how many numbers there are, then total them.",
       ["Total ← 0", "INPUT HowMany", "FOR Item ← 1 TO HowMany", "    INPUT Price", "    Total ← Total + Price", "NEXT Item", "OUTPUT Total"],
       ["total = 0", "how_many = int(input())", "for item in range(how_many):", "    price = int(input())", "    total = total + price", "print(total)"], [3, 10, 25, 5])
ex.add("Stop with -1", "Nobody knows how many there will be, so type -1 to finish. The -1 is not added.",
       ["Total ← 0", "INPUT Amount", "WHILE Amount <> -1 DO", "    Total ← Total + Amount", "    INPUT Amount", "ENDWHILE", "OUTPUT Total"],
       ["total = 0", "amount = int(input())", "while amount != -1:", "    total = total + amount", "    amount = int(input())", "print(total)"], [20, 15, 30, -1])
ex.add("Total, then average", "Work out the average <b>after</b> the loop.",
       ["Total ← 0", "FOR Test ← 1 TO 4", "    INPUT Mark", "    Total ← Total + Mark", "NEXT Test", "OUTPUT Total, Total / 4"],
       ["total = 0", "for test in range(4):", "    mark = int(input())", "    total = total + mark", "print(total, total / 4)"], [60, 70, 80, 90])
ex.head("Next step: totalling an array", "When the values are already stored in an array, the loop counter picks them out one at a time. No INPUT is needed inside the loop.")
ex.add("An array of prices", "Price[1:4] already holds 4 prices.",
       ["DECLARE Price : ARRAY[1:4] OF INTEGER", "Price ← [6, 3, 8, 2]", "Total ← 0", "FOR Index ← 1 TO 4", "    Total ← Total + Price[Index]", "NEXT Index", "OUTPUT Total"],
       ["price = [6, 3, 8, 2]", "total = 0", "for index in range(4):", "    total = total + price[index]", "print(total)"])


def a1():
    r = R(["Total", "Count", "Number"]); q = [3, 8, 1, 6, 2]; t = 0
    r.v["Total"] = 0; r.f("<b>Total starts at 0</b>, before the loop.", [0], [0], hl=["Total"], inp=q)
    for i, n in enumerate(q, 1):
        r.v["Count"], r.v["Number"] = i, n
        r.f(f"Pass {i}: <b>INPUT Number</b> reads {n}.", [2], [2], hl=["Number"], inp=q[i:])
        t += n; r.v["Total"] = t
        r.f(f"<b>Total ← Total + Number</b>: {t - n} + {n} = <b>{t}</b>.", [3], [3], hl=["Total"], inp=q[i:])
    r.out.append(str(t)); r.f(f"The loop has finished, so <b>OUTPUT Total</b> shows {t}.", [5], [4], inp=[])
    return r.js()


PS = ["Total ← 0", "FOR Count ← 1 TO 5", "    INPUT Number", "    Total ← Total + Number", "NEXT Count", "OUTPUT Total"]
PY = ["total = 0", "for count in range(5):", "    number = int(input())", "    total = total + number", "print(total)"]

learn = anat(
    '<span class="a1">Total ← 0</span>\n<span class="a2">FOR Count ← 1 TO 5</span>\n    <span class="a3">INPUT Number</span>\n    <span class="a4">Total ← Total + Number</span>\n<span class="a2">NEXT Count</span>\n<span class="a5">OUTPUT Total</span>',
    [("a1", "Start at 0", "once, before the loop."), ("a2", "Loop", "once for each value."), ("a3", "Get the value", "inside the loop."),
     ("a4", "Add it on", "New total = old total + the new value."), ("a5", "Output", "after the loop, so you see one final answer.")]) + '''
  <h2>What totalling is</h2>
  <p><span class="kw">Totalling</span> means keeping a <b>running total</b>. Think of a shop till: it starts at zero and each scanned item is added on.</p>
  <div class="tip"><b class="h">Read the key line right to left</b><code>Total ← Total + Number</code> means: take the old Total, add Number, and store the answer back in Total.</div>
  <div class="warn"><b class="h">Two classic mistakes</b>Putting <code>Total ← 0</code> inside the loop (the total is wiped every pass), or putting OUTPUT inside the loop (you see every running total).</div>
'''

watch = '''  <h2>1 · Adding five numbers</h2>
  <div id="a1"></div>
  <h2>2 · Stretch: totalling, counting and maximum together, using an array</h2>
  <p>Try this once the simple version makes sense. Marks are stored in an array, and IF statements inside the loop also count the passes (50 or more) and find the highest mark.</p>
  <div id="aT"></div>
'''

memorise = '''  <h2>Learn the shape</h2>
  <p><b>"Zero, loop, input, add, next, output."</b></p>
  <div id="rc1" class="card"></div>
  <div id="o1" class="card"></div>
'''

explore = '''  <h2>Running total lab</h2>
  <p>Type any numbers. The table shows the total after each pass.</p>
  <div class="card"><div class="inrow"><input id="li" value="4 7 2 9 5" aria-label="Numbers"></div><div id="lt"></div></div>
'''

practise = '''  <h2>1 · Fill the gaps</h2>
  <div id="g1" class="card"></div><div id="g2" class="card"></div>
  <h2>2 · What is the total?</h2>
  <div id="c1"></div>
  <h2>3 · Trace table</h2>
  <div id="tt1" class="card"></div>
  <h2>4 · Spot the error</h2>
  <div id="qz1"></div>
'''

real = (rw("Shop till", "Each item scanned is added to the bill.", "start the total at 0, add each price inside the loop.")
        + rw("Fitness watch", "Steps from each day are added to a weekly total.", "FOR Day ← 1 TO 7.")
        + rw("Charity collection", "Donations are added as they arrive until the organiser types -1.", "totalling with a WHILE loop, because the number of donations is unknown.")
        + rw("Game score", "Points from each level are added to the player's score.", "Score ← Score + Points is totalling."))

exam = "".join([
    eq(1, "State", 1, "State the value a total should have before the loop starts.", "Nothing has been added yet.", mk(1, "0"), "Writing 1."),
    eq(2, "Write", 4, "Write pseudocode to input the weights of 8 parcels and output the total weight.", "Zero, loop, input, add, output.",
       mk(1, "Total ← 0") + " " + mk(2, "FOR Parcel ← 1 TO 8") + " " + mk(3, "INPUT Weight and Total ← Total + Weight") + " " + mk(4, "OUTPUT Total after the loop")
       + ac(["Total ← 0", "FOR Parcel ← 1 TO 8", "    INPUT Weight", "    Total ← Total + Weight", "NEXT Parcel", "OUTPUT Total"]),
       "Outputting Weight instead of Total."),
    eq(3, "Identify", 3, "This should total 10 numbers. Identify and correct three errors.", "Check the start value, the addition and where OUTPUT is.",
       mk(1, "Total ← 1 should be Total ← 0") + " " + mk(2, "Total ← Number should be Total ← Total + Number") + " " + mk(3, "OUTPUT Total should be after NEXT Count"),
       "Rewriting the whole program without saying which lines were wrong.",
       pre=qc(["Total ← 1", "FOR Count ← 1 TO 10", "    INPUT Number", "    Total ← Number", "    OUTPUT Total", "NEXT Count"])),
    eq(4, "Explain", 2, "Explain why <code>Total ← 0</code> must be placed before the loop.", "What would happen on every pass if it were inside?",
       mk(1, "If it were inside the loop, Total would be reset to 0 on each pass") + " " + mk(2, "so only the last value would be output."),
       "Saying only \"it initialises the total\" without the effect."),
    eq(5, "Write", 5, "Write pseudocode to input amounts of money until -1 is entered, then output the total. Do not include the -1.", "Input once before the loop and again at the end of it.",
       mk(1, "Total ← 0") + " " + mk(2, "INPUT Amount before the loop") + " " + mk(3, "WHILE Amount <> -1 DO ... ENDWHILE") + " " + mk(4, "Total ← Total + Amount, then INPUT Amount") + " " + mk(5, "OUTPUT Total after the loop")
       + ac(["Total ← 0", "INPUT Amount", "WHILE Amount <> -1 DO", "    Total ← Total + Amount", "    INPUT Amount", "ENDWHILE", "OUTPUT Total"]),
       "Adding the -1 into the total."),
])

tipshtml = tips(["<b>Total ← 0 before the loop.</b>", "<b>Total ← Total + Number inside the loop.</b>", "<b>OUTPUT after the loop.</b>",
                 "Totalling adds the <b>values</b>. Counting adds <b>1</b>.", "Use a sensible name: TotalCost is clearer than T."])

# The combined array animation moved here from the 7.3 page.
stretch = r'''
const MARKS = [62, 45, 78, 50, 91];
const SPS = ["Total ← 0", "Count ← 0", "Max ← Marks[1]", "FOR Index ← 1 TO 5", "    Total ← Total + Marks[Index]", "    IF Marks[Index] >= 50", "      THEN", "        Count ← Count + 1", "    ENDIF", "    IF Marks[Index] > Max", "      THEN", "        Max ← Marks[Index]", "    ENDIF", "NEXT Index", "Average ← Total / 5", "OUTPUT Total, Count, Max, Average"];
const SPY = ["total = 0", "count = 0", "maximum = marks[0]", "for index in range(5):", "    total = total + marks[index]", "    if marks[index] >= 50:", "        count = count + 1", "    if marks[index] > maximum:", "        maximum = marks[index]", "average = total / 5", "print(total, count, maximum, average)"];
(() => {
  const F = []; let tot = 0, cnt = 0, mx = MARKS[0]; const done = {};
  const f = (cap, ps, py, i) => F.push({ cap, ps, py, cells: MARKS, cc: { ...done }, vars: [["Total", tot], ["Count", cnt], ["Max", mx]], out: [] });
  f("Set <b>Total</b> and <b>Count</b> to 0, and <b>Max</b> to the first mark.", [0, 1, 2], [0, 1, 2]);
  MARKS.forEach((m, i) => {
    tot += m; done[i] = "cur"; f(`Index ${i + 1}: <b>Total</b> ← Total + ${m} = <b>${tot}</b>.`, [3, 4], [3, 4]);
    if (m >= 50) { cnt++; f(`${m} &gt;= 50, so <b>Count</b> becomes <b>${cnt}</b>.`, [5, 7], [5, 6]); } else f(`${m} is not &gt;= 50, so Count stays ${cnt}.`, [5], [5]);
    if (m > mx) { mx = m; f(`${m} is bigger than Max, so <b>Max</b> ← ${m}.`, [9, 11], [7, 8]); }
    done[i] = "ok";
  });
  F.push({ cap: `After the loop: <b>Average</b> = ${tot} / 5 = <b>${tot / 5}</b>.`, ps: [14, 15], py: [9, 10], cells: MARKS, cc: { ...done }, vars: [["Total", tot], ["Count", cnt], ["Max", mx]], out: [`${tot}  ${cnt}  ${mx}  ${tot / 5}`] });
  tr($("#aT"), { label: "Totalling, counting and maximum", title: "Marks array", pseudo: SPS, py: SPY, frames: F });
})();
'''

js = [anim("a1", "Totalling animation", "Total of 5 numbers", PS, PY, a1()), stretch, r'''
recall($("#rc1"), { lines: ["[[2:Total]] ← [[1:0]]", "[[1:FOR]] Count ← 1 [[1:TO]] 5", "    [[2:INPUT]] Number", "    Total ← [[1:Total]] [[2:+]] [[3:Number]]", "[[1:NEXT]] [[3:Count]]", "[[2:OUTPUT]] [[3:Total]]"] });
const N4 = "    ";
Lib.order($("#o1"), { prompt: "Put the lines in order.", items: ["Total ← 0", "FOR Count ← 1 TO 5", N4 + "INPUT Number", N4 + "Total ← Total + Number", "NEXT Count", "OUTPUT Total"], done: "Zero, loop, input, add, next, output." });
(() => { const go = () => { const a = nums($("#li").value); let t = 0; $("#lt").innerHTML = `<div class="tw"><table class="t"><tr><th>Pass</th><th>Number</th><th>Old total + Number</th><th>New total</th></tr>${a.map((n, i) => { const o = t; t += n; return `<tr><td>${i + 1}</td><td>${n}</td><td>${o} + ${n}</td><td><b>${t}</b></td></tr>`; }).join("")}</table></div><p><b>OUTPUT ${t}</b></p>`; }; $("#li").oninput = go; go(); })();
gaps($("#g1"), { prompt: "a) Total 10 numbers.", lines: ["Total ← [[0]]", "FOR Count ← 1 TO [[10]]", "    INPUT Number", "    Total ← [[Total]] + [[Number]]", "NEXT Count", "OUTPUT [[Total]]"] });
gaps($("#g2"), { prompt: "b) Total the cost of 4 tickets.", lines: ["TotalCost ← [[0]]", "FOR Ticket ← [[1]] TO 4", "    [[INPUT]] Cost", "    TotalCost ← [[TotalCost]] + Cost", "[[NEXT]] Ticket", "[[OUTPUT]] TotalCost"] });
Lib.calc($("#c1"), { qs: [
  { q: "Inputs: 5, 5, 5", a: 15, sol: "0 + 5 + 5 + 5 = 15." },
  { q: "Inputs: 10, 20, 30, 40", a: 100, sol: "100." },
  { q: "Inputs: 7, 0, 3, 8, 2", a: 20, sol: "20." },
  { q: "Inputs: 12, 9, 4, -1 (the -1 stops the loop)", a: 25, sol: "12 + 9 + 4 = 25. The -1 is not added." },
  { q: "Total ← 0 has been put INSIDE the loop by mistake. Inputs: 6, 2, 9. What is output after the loop?", a: 9, sol: "Total is reset every pass, so only the last value remains." }] });
ttab($("#tt1"), { prompt: "Inputs: 4, 6, 1, 5.", code: ["Total ← 0", "FOR Count ← 1 TO 4", "    INPUT Number", "    Total ← Total + Number", "NEXT Count", "OUTPUT Total"], cols: ["Count", "Number", "Total", "OUTPUT"],
  rows: [["", "", "=0", ""], ["=1", "4", "4", ""], ["=2", "6", "10", ""], ["=3", "1", "11", ""], ["=4", "5", "16", ""], ["", "", "", "16"]], done: "The output happens once, at the end." });
Lib.quiz($("#qz1"), { qs: [
  { q: "Total ← Total + Count is used to total the input numbers. What is wrong?", opts: ["It adds the loop counter, not the number typed in", "Total should be 1", "Nothing", "It needs IF"], a: 0, why: "Add the value, not the counter." },
  { q: "OUTPUT Total is inside the loop. What happens?", opts: ["Every running total is output", "Nothing is output", "The total is wrong", "The loop stops early"], a: 0, why: "It runs on every pass." },
  { q: "Which line totals correctly?", opts: ["Total ← Total + Price", "Total ← Price", "Price ← Total + Price", "Total ← Total + 1"], a: 0, why: "Old total plus the new value. Adding 1 is counting." }] });
Lib.cards($("#fc1"), { cards: [["Totalling", "Keeping a running total by adding each value to it."], ["Initialise", "Give a variable its starting value, before the loop."], ["Running total", "The total so far, updated on every pass."], ["Rogue value", "A value such as -1 that stops the input and is not part of the data."]] });
''']

page("sm1", "Totalling", "Keeping a running total, with plenty of short examples.",
     "Start a total at <b>0</b>. Each time you get a new value, <b>add it on</b>. When the loop ends, output the total.",
     learn, ex, watch, memorise, explore, practise, real, exam, tipshtml, js)
