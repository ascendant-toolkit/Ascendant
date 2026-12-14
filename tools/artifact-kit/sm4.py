"""7.3 resource: linear search (slug ig-cs-linear-search)."""
from smk import *

ex = Ex()
ex.head("Start here: look at every item", "A linear search needs a list, so these use a small array. Look at each item in turn and ask: is this the one?")
ex.add("Is 7 in the list?", "The simplest search: a FOR loop and one IF.",
       ["Number ← [4, 9, 7, 2, 5]", "FOR Index ← 1 TO 5", "    IF Number[Index] = 7", "      THEN", '        OUTPUT "Found it"', "    ENDIF", "NEXT Index"],
       ["number = [4, 9, 7, 2, 5]", "for index in range(5):", "    if number[index] == 7:", '        print("Found it")'])
ex.add("Search for a name", "The user types the name to look for.",
       ['Name ← ["Lan", "Huy", "Mai", "Tom"]', "INPUT Wanted", "FOR Index ← 1 TO 4", "    IF Name[Index] = Wanted", "      THEN", '        OUTPUT "Found at position ", Index', "    ENDIF", "NEXT Index"],
       ['name = ["Lan", "Huy", "Mai", "Tom"]', "wanted = input()", "for index in range(4):", "    if name[index] == wanted:", '        print("Found at position", index + 1)'], ["Mai"])
ex.head("Say when it is not there", "Use a <b>flag</b>: a variable that starts FALSE and becomes TRUE if the item is found. Check it after the loop.")
ex.add("Found or not found", "Now a missing item gets a message too.",
       ['Fruit ← ["apple", "banana", "mango", "kiwi"]', "INPUT Wanted", "Found ← FALSE", "FOR Index ← 1 TO 4", "    IF Fruit[Index] = Wanted", "      THEN", "        Found ← TRUE", "    ENDIF", "NEXT Index", "IF Found", "  THEN", '    OUTPUT "In stock"', "  ELSE", '    OUTPUT "Not in stock"', "ENDIF"],
       ['fruit = ["apple", "banana", "mango", "kiwi"]', "wanted = input()", "found = False", "for index in range(4):", "    if fruit[index] == wanted:", "        found = True", "if found:", '    print("In stock")', "else:", '    print("Not in stock")'], ["pear"])
ex.head("Useful variations")
ex.add("Look something up", "Two arrays side by side: the item and its price.",
       ['Item ← ["pen", "ruler", "bag"]', "Price ← [5, 8, 120]", "INPUT Wanted", "FOR Index ← 1 TO 3", "    IF Item[Index] = Wanted", "      THEN", "        OUTPUT Price[Index]", "    ENDIF", "NEXT Index"],
       ['item = ["pen", "ruler", "bag"]', "price = [5, 8, 120]", "wanted = input()", "for index in range(3):", "    if item[index] == wanted:", "        print(price[index])"], ["ruler"])
ex.add("How many times?", "Search and count together.",
       ['Colour ← ["red", "blue", "red", "green", "red"]', "Count ← 0", "FOR Index ← 1 TO 5", '    IF Colour[Index] = "red"', "      THEN", "        Count ← Count + 1", "    ENDIF", "NEXT Index", "OUTPUT Count"],
       ['colour = ["red", "blue", "red", "green", "red"]', "count = 0", "for index in range(5):", '    if colour[index] == "red":', "        count = count + 1", "print(count)"])
ex.head("Next step: stop as soon as it is found", "A FOR loop always checks everything. A WHILE loop can stop early.")
ex.add("Stop early", "The loop ends when the item is found or the list runs out.",
       ["Code ← [31, 14, 25, 48, 19, 52]", "INPUT Wanted", "Found ← FALSE", "Index ← 1", "WHILE Index <= 6 AND NOT Found DO", "    IF Code[Index] = Wanted", "      THEN", "        Found ← TRUE", "      ELSE", "        Index ← Index + 1", "    ENDIF", "ENDWHILE", "IF Found", "  THEN", '    OUTPUT "Found at ", Index', "  ELSE", '    OUTPUT "Not found"', "ENDIF"],
       ["code = [31, 14, 25, 48, 19, 52]", "wanted = int(input())", "found = False", "index = 0", "while index < 6 and not found:", "    if code[index] == wanted:", "        found = True", "    else:", "        index = index + 1", "if found:", '    print("Found at", index + 1)', "else:", '    print("Not found")'], [25])

PS = ["INPUT Wanted", "Found ← FALSE", "FOR Index ← 1 TO 6", "    IF Number[Index] = Wanted", "      THEN", "        Found ← TRUE", "    ENDIF", "NEXT Index", "IF Found", "  THEN", '    OUTPUT "Found"', "  ELSE", '    OUTPUT "Not found"', "ENDIF"]
PY = ["wanted = int(input())", "found = False", "for index in range(6):", "    if number[index] == wanted:", "        found = True", "if found:", '    print("Found")', "else:", '    print("Not found")']
ARR = [12, 5, 19, 8, 3, 14]


def a(wanted):
    r = R(["Wanted", "Index", "Found"]); cc = {}
    r.v["Wanted"], r.v["Found"] = wanted, False
    r.f(f"We are looking for <b>{wanted}</b>. Found starts FALSE.", [0, 1], [0, 1], cells=ARR, cc={})
    for i, n in enumerate(ARR):
        r.v["Index"] = i + 1
        hit = n == wanted
        r.f(f"Is Number[{i + 1}] the one? It holds {n}.", [2, 3], [2, 3], hl=["Index"], cells=ARR, cc={**cc, i: "cur"}, cond=[f"{n} = {wanted}", hit])
        cc[i] = "ok" if hit else "no"
        if hit:
            r.v["Found"] = True; r.f("Yes! <b>Found ← TRUE</b>.", [5], [4], hl=["Found"], cells=ARR, cc=dict(cc))
    found = r.v["Found"]
    r.out.append("Found" if found else "Not found")
    r.f("The loop is over. Check the flag.", [8, 10] if found else [8, 12], [5, 6] if found else [7, 8], cells=ARR, cc=dict(cc))
    return r.js()


learn = anat(
    '<span class="a1">Found ← FALSE</span>\n<span class="a2">FOR Index ← 1 TO 10</span>\n    <span class="a3">IF List[Index] = Wanted</span>\n      THEN\n        <span class="a4">Found ← TRUE</span>\n    ENDIF\n<span class="a2">NEXT Index</span>\n<span class="a5">IF Found THEN ...</span>',
    [("a1", "Flag", "assume it is not there."), ("a2", "Visit every position", "from first to last."), ("a3", "Compare", "the item with what you want."),
     ("a4", "Remember", "that you found it."), ("a5", "Report", "after the loop, so \"not found\" is only said once.")]) + '''
  <h2>What a linear search is</h2>
  <p>A <span class="kw">linear search</span> checks the items <b>one by one, in order</b>. Like looking for your shoes by checking under each bed in turn. The list does <b>not</b> need to be sorted.</p>
  <div class="warn"><b class="h">No ELSE inside the loop</b>If you output "Not found" inside the loop, it prints once for every item that does not match. Decide after the loop.</div>
'''
watch = '''  <h2>1 · The item is in the list</h2><div id="a1"></div>
  <h2>2 · The item is not in the list</h2><div id="a2"></div>
'''
memorise = '''  <h2>Learn the shape</h2>
  <p><b>"Flag false, loop, compare, flag true, next, check the flag."</b></p>
  <div id="rc1" class="card"></div><div id="o1" class="card"></div>
'''
explore = '''  <h2>Search lab</h2>
  <p>Change the list or the target and count the comparisons needed if the search stops when it finds the item.</p>
  <div class="card"><div class="inrow"><label>List <input id="li" value="8 3 15 6 21 9" aria-label="List"></label></div><div class="inrow"><label>Look for <input id="lv" value="6" style="width:6em" aria-label="Target"></label></div><div id="lt"></div></div>
'''
practise = '''  <h2>1 · Fill the gaps</h2>
  <div id="g1" class="card"></div>
  <h2>2 · How many comparisons?</h2>
  <p>The search stops as soon as it finds the item. List: 8, 3, 15, 6, 21, 9.</p>
  <div id="c1"></div>
  <h2>3 · Trace table</h2>
  <div id="tt1" class="card"></div>
  <h2>4 · Spot the error</h2>
  <div id="qz1"></div>
'''
real = (rw("Class register", "A program looks down an unsorted register for one student's name.", "compare each name in turn.")
        + rw("Barcode at a small shop", "The till looks through its product list for the scanned code and returns the price.", "two arrays: codes and prices.")
        + rw("Username check", "A sign-up page checks whether a username is already taken.", "a Found flag, then a message.")
        + rw("Lost property", "Searching a box item by item for your water bottle.", "linear search works on unsorted data, but can be slow for big lists."))
exam = "".join([
    eq(1, "Describe", 3, "Describe how a linear search finds an item in a list.", "One by one.",
       mk(1, "Start at the first item") + " " + mk(2, "compare each item in turn with the one wanted") + " " + mk(3, "until it is found or the end of the list is reached."), "Saying \"it searches the list\"."),
    eq(2, "Write", 5, "The array Name[1:100] is filled. Write pseudocode to input a name and output whether it is in the array.", "Use a flag and report after the loop.",
       mk(1, "INPUT the name and Found ← FALSE") + " " + mk(2, "FOR Index ← 1 TO 100") + " " + mk(3, "IF Name[Index] = Wanted") + " " + mk(4, "Found ← TRUE") + " " + mk(5, "after the loop, output a suitable message for each case")
       + ac(["INPUT Wanted", "Found ← FALSE", "FOR Index ← 1 TO 100", "    IF Name[Index] = Wanted", "      THEN", "        Found ← TRUE", "    ENDIF", "NEXT Index", "IF Found", "  THEN", '    OUTPUT "Found"', "  ELSE", '    OUTPUT "Not found"', "ENDIF"]),
       "Outputting Not found inside the loop."),
    eq(3, "State", 2, "A list holds 500 items. State the smallest and largest number of comparisons a linear search could make, stopping when found.", "First position and last position.",
       mk(1, "Smallest: 1") + " " + mk(2, "largest: 500"), "Answering 250."),
    eq(4, "Explain", 2, "Explain why a WHILE loop may be better than a FOR loop for a linear search.", "What happens after the item is found?",
       mk(1, "A WHILE loop can stop as soon as the item is found") + " " + mk(2, "so no unnecessary comparisons are made."), "Saying FOR loops cannot search."),
])
tipshtml = tips(["<b>Found ← FALSE before the loop.</b>", "Compare <b>List[Index]</b>, not Index, with the wanted value.", "Report <b>not found after the loop</b>.", "Works on unsorted lists.", "Worst case: every item is checked."])

js = [anim("a1", "Linear search: found", "Looking for 8", PS, PY, a(8)), anim("a2", "Linear search: not found", "Looking for 10", PS, PY, a(10)), r'''
recall($("#rc1"), { lines: ["[[2:Found]] ← [[1:FALSE]]", "[[1:FOR]] Index ← 1 [[1:TO]] 10", "    [[2:IF]] List[[[3:Index]]] [[1:=]] Wanted", "      THEN", "        [[2:Found]] ← [[1:TRUE]]", "    [[3:ENDIF]]", "[[1:NEXT]] [[3:Index]]"] });
const N4 = "    ";
Lib.order($("#o1"), { prompt: "Put the lines in order.", items: ["INPUT Wanted", "Found ← FALSE", "FOR Index ← 1 TO 10", N4 + "IF List[Index] = Wanted", N4 + N4 + "THEN Found ← TRUE", N4 + "ENDIF", "NEXT Index", "IF NOT Found THEN OUTPUT \"Missing\""], done: "Set up, loop, compare, report." });
(() => { const go = () => { const a = nums($("#li").value), v = +$("#lv").value, at = a.indexOf(v), k = at < 0 ? a.length : at + 1; $("#lt").innerHTML = `<div class="tw"><table class="t"><tr><th>Position</th><th>Item</th><th>Same as ${v}?</th></tr>${a.slice(0, k).map((n, i) => `<tr><td>${i + 1}</td><td>${n}</td><td>${n === v ? "<b>YES</b>" : "no"}</td></tr>`).join("")}</table></div><p><b>${at < 0 ? "Not found" : "Found at position " + (at + 1)}</b> after ${k} comparisons.</p>`; }; $("#li").oninput = $("#lv").oninput = go; go(); })();
gaps($("#g1"), { prompt: "Search Pet[1:20] for \"cat\".", lines: ["Found ← [[FALSE]]", "FOR Index ← 1 TO [[20]]", '    IF Pet[ [[Index]] ] = "cat"', "      THEN", "        Found ← [[TRUE]]", "    ENDIF", "[[NEXT]] Index", "IF Found", "  THEN", '    OUTPUT "Yes"', "  [[ELSE]]", '    OUTPUT "No"', "ENDIF"] });
Lib.calc($("#c1"), { qs: [
  { q: "Looking for 8", a: 1, sol: "It is first." }, { q: "Looking for 6", a: 4, sol: "Fourth item." }, { q: "Looking for 9", a: 6, sol: "Last item." }, { q: "Looking for 100", a: 6, sol: "Every item is checked before we know it is missing." }] });
ttab($("#tt1"), { prompt: "List is [4, 7, 2, 9] and Wanted is 2. Only fill Found when it changes.", code: ["Found ← FALSE", "FOR Index ← 1 TO 4", "    IF List[Index] = Wanted", "      THEN", "        Found ← TRUE", "    ENDIF", "NEXT Index", "OUTPUT Found"], cols: ["Index", "List[Index]", "Found", "OUTPUT"],
  rows: [["", "", "=FALSE", ""], ["=1", "4", "", ""], ["=2", "7", "", ""], ["=3", "2", "TRUE", ""], ["=4", "9", "", ""], ["", "", "", "TRUE"]], done: "The FOR loop carries on to the end even after finding it." });
Lib.quiz($("#qz1"), { qs: [
  { q: "IF Index = Wanted is used in the search. What is wrong?", opts: ["It compares the position, not the item", "Nothing", "It needs >", "Wanted should be 0"], a: 0, why: "Use List[Index] = Wanted." },
  { q: "ELSE Found ← FALSE is added inside the loop. What goes wrong?", opts: ["A later mismatch wipes out an earlier match", "Nothing", "The loop never ends", "It searches twice"], a: 0, why: "Only the last item would decide the answer." },
  { q: "Does the list need to be in order?", opts: ["No", "Yes", "Only for names", "Only for numbers"], a: 0, why: "Every item is checked." }] });
Lib.cards($("#fc1"), { cards: [["Linear search", "Checking each item in turn until it is found or the list ends."], ["Flag", "A Boolean variable that records whether something has happened."], ["Index", "The position of an item in an array."], ["Comparison", "One test of an item against the value wanted."]] });
''']

page("sm4", "Linear Search", "Checking items one at a time until you find the one you want.",
     "Start at the first item. <b>Compare each one</b> with what you are looking for. Keep a note if you find it.",
     learn, ex, watch, memorise, explore, practise, real, exam, tipshtml, js)
