"""IGCSE CS exam technique 6: string handling. Run: python3 tools/artifact-kit/mk_cx6.py"""
import html as _h
import json
import pathlib

from csk import *
from p814k import R, SHARED_JS

D = pathlib.Path(__file__).parent


def ac(lines):
    return '<pre class="cp" style="margin:6px 0">' + "".join(f'<span class="ln">{_h.escape(l) or " "}</span>' for l in lines) + "</pre>"


def tbl(heads, rows):
    return table(heads, rows)


def ID(s):
    """A string drawn with its position numbers above each character."""
    top = "".join(f"<th>{i}</th>" for i in range(1, len(s) + 1))
    bot = "".join(f"<td>{_h.escape(c) if c != ' ' else '␣'}</td>" for c in s)
    return f'<div class="tw"><table class="t mono pos"><tr>{top}</tr><tr>{bot}</tr></table></div>'


def sub(s, start, n):
    return s[start - 1:start - 1 + n]


learn = '''
  <div class="card big"><h3>This part in five sentences</h3>
  <p>Paper 2 questions on strings nearly always ask you to <b>measure</b> a string with <code>LENGTH</code>, <b>take part of it</b> with <code>SUBSTRING</code>, or <b>change its case</b> with <code>UCASE</code> and <code>LCASE</code>. The hardest step is usually <code>SUBSTRING</code>, because you must work out <b>where to start</b> and <b>how many characters</b> to take. Positions in Paper 2 pseudocode normally start at <b>1</b>, and a space counts as a character. A function only gives a value back, so you must <b>store it, output it or compare it</b>. Number the characters on your question paper before you write anything.</p></div>

  <h2>1 · The four string operations</h2>
''' + tbl(["Pseudocode", "You give it", "You get back", 'Example with Word ← "Da Nang"', "Python"], [
    ["<code>LENGTH(Word)</code>", "a string", "a whole number", "7", "<code>len(word)</code>"],
    ["<code>SUBSTRING(Word, Start, Number)</code>", "a string, a start position, how many", "part of the string", '<code>SUBSTRING(Word, 4, 4)</code> gives "Nang"', "<code>word[3:7]</code>"],
    ["<code>UCASE(Word)</code>", "a string or character", "the same in capitals", '"DA NANG"', "<code>word.upper()</code>"],
    ["<code>LCASE(Word)</code>", "a string or character", "the same in lower case", '"da nang"', "<code>word.lower()</code>"]]) + '''
  <div class="warn"><b class="h">The third number is a length, not an end position</b><code>SUBSTRING(Word, 4, 7)</code> means "start at 4 and take <b>7</b> characters". It does not mean "positions 4 to 7". For positions 4 to 7 you take <b>4</b> characters.</div>

  <h2>2 · Extracting part of a string in four steps</h2>
  <p>A student ID is stored as <code>SIS11B047</code>. The year group is the two digits after the letters SIS.</p>
''' + ID("SIS11B047") + tbl(["Step", "Question to ask", "Answer here"], [
    ["<b>1 · Number</b>", "What position is each character?", "Write 1 to 9 above the example"],
    ["<b>2 · Start</b>", "Which position is the first character I want?", "4"],
    ["<b>3 · Count</b>", "How many characters do I want?", "2"],
    ["<b>4 · Store</b>", "What will I do with the result?", "<code>Year ← SUBSTRING(ID, 4, 2)</code>"]]) + '''
  <h2>3 · The patterns to learn</h2>
  <p>These work for a string of any length. <code>S</code> is the string.</p>
''' + tbl(["I want", "Pseudocode", 'With S ← "COMPUTER"'], [
    ["the first character", "<code>SUBSTRING(S, 1, 1)</code>", '"C"'],
    ["the first 3 characters", "<code>SUBSTRING(S, 1, 3)</code>", '"COM"'],
    ["the last character", "<code>SUBSTRING(S, LENGTH(S), 1)</code>", '"R"'],
    ["the last 3 characters", "<code>SUBSTRING(S, LENGTH(S) - 2, 3)</code>", '"TER"'],
    ["the last N characters", "<code>SUBSTRING(S, LENGTH(S) - N + 1, N)</code>", 'N = 2 gives "ER"'],
    ["everything after the first 3", "<code>SUBSTRING(S, 4, LENGTH(S) - 3)</code>", '"PUTER"'],
    ["positions A to B", "<code>SUBSTRING(S, A, B - A + 1)</code>", '3 to 5 gives "MPU"'],
    ["one character inside a loop", "<code>SUBSTRING(S, Index, 1)</code>", "Index = 4 gives \"P\""]]) + '''
  <h2>4 · What to do with the piece you extract</h2>
  <div class="grid2">
  <div class="card"><h3>Store it and output it</h3>''' + ac(["Initial ← SUBSTRING(Name, 1, 1)", 'OUTPUT "Your initial is ", Initial']) + '''</div>
  <div class="card"><h3>Compare it</h3>''' + ac(['IF SUBSTRING(Code, 1, 2) = "GY"', "  THEN", '    OUTPUT "Gym member"', "  ELSE", '    OUTPUT "Not a gym member"', "ENDIF"]) + '''</div>
  <div class="card"><h3>Ignore capital letters</h3>''' + ac(["Answer ← UCASE(SUBSTRING(Reply, 1, 1))", "IF Answer = 'Y'", "  THEN", '    OUTPUT "Starting"', "ENDIF"]) + '''<p>Now "yes", "Yes" and "Y" all work.</p></div>
  <div class="card"><h3>Choose between several values</h3>''' + ac(["Grade ← SUBSTRING(Seat, 1, 1)", "CASE OF Grade", "  'A' : OUTPUT \"Front\"", "  'B' : OUTPUT \"Middle\"", '  OTHERWISE OUTPUT "Back"', "ENDCASE"]) + '''</div>
  </div>

  <h2>5 · Loops with strings</h2>
  <div class="grid2">
  <div class="card"><h3>Look at every character: FOR</h3><p>You know how many times: <code>LENGTH(Word)</code>.</p>''' + ac(["Total ← 0", "FOR Index ← 1 TO LENGTH(Word)", "    IF SUBSTRING(Word, Index, 1) = ' '", "      THEN", "        Total ← Total + 1", "    ENDIF", "NEXT Index"]) + '''</div>
  <div class="card"><h3>Stop when found: REPEAT or WHILE</h3><p>Stop at a match, or at the end of the string.</p>''' + ac(["Position ← 1", "Found ← FALSE", "REPEAT", "    IF SUBSTRING(Word, Position, 1) = '-'", "      THEN", "        Found ← TRUE", "      ELSE", "        Position ← Position + 1", "    ENDIF", "UNTIL Found OR Position > LENGTH(Word)"]) + '''</div>
  <div class="card"><h3>Re-input until the length is right</h3>''' + ac(["REPEAT", '    OUTPUT "Enter a PIN of 6 characters"', "    INPUT PIN", "UNTIL LENGTH(PIN) = 6"]) + '''</div>
  <div class="card"><h3>Check a fixed start</h3>''' + ac(["REPEAT", '    OUTPUT "Enter your code"', "    INPUT Code", 'UNTIL SUBSTRING(Code, 1, 2) = "GY"']) + '''</div>
  </div>

  <h2>6 · Where the marks come from</h2>
''' + tbl(["The question asks you to", "Mark points commonly given for"], [
    ["extract part of a string", "SUBSTRING with the right string, start and number; the result stored or output"],
    ["change case", "UCASE or LCASE used on the right string; the result output"],
    ["check a length", "a condition-controlled loop; the input; LENGTH; the right test; an error message"],
    ["search for a character", "starting values; a loop; SUBSTRING of 1 character; a test; stopping when found or at the end; output for both results"],
    ["trace a string algorithm", "each column of the trace table, in the order the values change"]]) + '''
  <div class="tip"><b class="h">Joining strings</b>Joining is not one of the four operations in the syllabus. To show several pieces together, list them in <code>OUTPUT</code> with commas.</div>
'''

watch = '''
  <p>Press Play, or click the numbered steps. The code panel has a Pseudocode tab and a Python tab. Python counts from 0, so its numbers are one lower.</p>
  <h2>1 · Taking an ID apart</h2><div id="stA"></div>
  <h2>2 · Searching for a character</h2><div id="stB"></div>
  <h2>3 · Finding two initials</h2><div id="stC"></div>
'''

explore = '''
  <h2>Lab 1 · Hit the target</h2>
  <p>Choose a task, then move the sliders until SUBSTRING returns exactly what is asked for.</p>
  <div class="card"><div id="hB" class="btnrow"></div><p id="hT"></p><div id="hCells" class="mac"></div><div id="h1"></div><div id="h2"></div><div id="hCode"></div><div class="verdict" id="hV" aria-live="polite"></div></div>

  <h2>Lab 2 · Patterns for any length</h2>
  <p>Type any text, choose a pattern and change the number. The pseudocode stays correct however long the text is.</p>
  <div class="card"><input class="ipin" id="pT" type="text" value="Marble Mountains" maxlength="20" aria-label="Text" spellcheck="false"><div id="pB" class="btnrow"></div><div id="p1"></div><div id="p2"></div><div id="pCells" class="mac"></div><div id="pO"></div></div>
'''

practise = '''
  <h2>1 · Would it earn the mark?</h2><div id="cl1" class="card"></div>
  <h2>2 · Match the expression to its result</h2><div id="m1" class="card"></div>
  <h2>3 · Put the algorithm in order</h2><div id="o1" class="card"></div>
  <h2>4 · Work it out</h2><p class="note">Type the answer. For text, type the characters without quote marks.</p><div id="c1"></div>
  <h2>5 · Multiple choice</h2><div id="qz1"></div>
'''

real = '<p class="note">These come from the Principal Examiner Reports for Cambridge IGCSE Computer Science, which describe what candidates wrote. The wording is ours.</p>\n' + (
    rw("Calling a function and losing the result", "May/June 2026, paper 21: some candidates used UCASE and SUBSTRING but did not assign the result to a variable.", "write the variable and the arrow first, then the function.")
    + rw("Not using the variable in the question", "May/June 2026, paper 23: some candidates did not use the identifier given in the question, some used no string functions at all, and some neither stored nor output the result of SUBSTRING.", "copy the variable names exactly and use the functions.")
    + rw("A check with no loop", "May/June 2025, paper 23: a common problem in a password length check was that it was not in a loop, although the question needed re-input until the length was right.", "'until' or 're-input' in the question means a condition-controlled loop.")
    + rw("Real code instead of pseudocode", "May/June 2026, paper 21: a few candidates wrote the functions of a programming language where pseudocode was asked for.", "outside the final scenario question, write pseudocode: SUBSTRING, not a Python slice.")
    + rw("Function plus test", "May/June 2024, paper 22: the marks went to answers that used LENGTH or SUBSTRING together with a test of the result.", "one mark for the function, one for comparing it with the right value.")
) + '\n  <h2>Where programs do this</h2>\n' + (
    rw("Sorting student IDs", "A school system reads the year group and class from fixed positions in each ID.", "SUBSTRING with a start and a number for each part.")
    + rw("Checking an email address", "A sign-up form checks that an @ sign is present before accepting the address.", "a loop that takes one character at a time and stops when it is found.")
    + rw("A yes or no reply", "A game accepts yes, Yes or y when it asks to play again.", "take the first character, change its case, then compare once."))


def q_model(plan, lines):
    return f"<p>{plan}</p><p><b>One model answer</b></p>" + ac(lines)


items = [("w23_22", "7", 5), ("s24_23", "7(a)", 4), ("s26_23", "6", 5), ("s26_21", "5(b)", 3), ("s24_22", "4(b)", 4),
         ("s25_23", "4(b)(ii)", 5), ("w25_22", "4(b)", 6), ("w24_23", "10(b)", 3), ("s25_22", "6", 10)]
M = "Motto ← \"Practice Makes A Strong Coder\""
assert sub("Practice Makes A Strong Coder", 18, 12) == "Strong Coder"
assert sub("Welcome to Da Nang International School", 12, 7) == "Da Nang"
assert sub("Today we are learning about string handling", 29, 6) == "string"

PAL = ["DECLARE Total : INTEGER", "DECLARE Word : STRING", "DECLARE Left : INTEGER", "DECLARE Right : INTEGER", "DECLARE Same : BOOLEAN",
       "INPUT Total", "FOR Count ← 1 TO Total", "    INPUT Word", "    Same ← TRUE", "    Left ← 1", "    Right ← LENGTH(Word)",
       "    WHILE Same = TRUE AND Left < Right DO", "        IF SUBSTRING(Word, Left, 1) <> SUBSTRING(Word, Right, 1)", "          THEN",
       "            Same ← FALSE", "          ELSE", "            Left ← Left + 1", "            Right ← Right - 1", "        ENDIF",
       "    ENDWHILE", "    IF Same = TRUE", "      THEN", '        OUTPUT "Match"', "      ELSE", '        OUTPUT "No match"', "    ENDIF", "NEXT Count"]


def pal_trace(words):
    rows = []
    for n, w in enumerate(words, 1):
        left, right, same = 1, len(w), True
        rows.append([w, n, "TRUE", left, right, "", ""])
        while same and left < right:
            if w[left - 1] != w[right - 1]:
                same = False
                rows.append(["", "", "FALSE", "", "", "", ""])
            else:
                left, right = left + 1, right - 1
                rows.append(["", "", "", left, right, "", ""])
        rows[-1][6] = "Match" if same else "No match"
    return rows


PT = pal_trace(["KAYAK", "MOTOR"])
for r_ in PT:
    r_.pop(5)

exam = cs_exam("string handling",
    "Nine questions from 2023 to 2026 that use LENGTH, SUBSTRING, UCASE and LCASE: extracting words, checking length and characters, and tracing. The text, names and figures are changed and the answers recalculated; the mark scheme points are the ones the papers used.",
    crows(items), [
    ceq(CP("w23_22", "7"), "[5]", f"<code>SUBSTRING(Motto, Start, Number)</code> returns Number characters beginning at position Start. The first character is position 1. Write pseudocode to store the string <code>\"Practice Makes A Strong Coder\"</code> in <code>Motto</code>, extract and output the words <code>\"Strong Coder\"</code>, and output the original string in lower case.",
        ["Storing the string in Motto", "A correct start position (18)", "A correct number of characters (12, the space counts)", "SUBSTRING used with Motto and two other values", "LCASE used correctly", "Both outputs"],
        q_model("Count carefully, spaces included. S is position 18, and \"Strong Coder\" has 12 characters.", [M, "OUTPUT SUBSTRING(Motto, 18, 12)", "OUTPUT LCASE(Motto)"])),
    ceq(CP("s24_23", "7(a)"), "[4]", "Write pseudocode to store <code>\"Welcome to Da Nang International School\"</code> in <code>FullText</code>, extract the words <code>\"Da Nang\"</code> into a suitable variable, and output the extracted words and the original string in upper case.",
        ["The string assigned to FullText", "SUBSTRING used correctly and its result assigned to its own variable", "UCASE used correctly", "Both strings output"],
        q_model("D is at position 12. \"Da Nang\" is 7 characters.", ['FullText ← "Welcome to Da Nang International School"', "City ← SUBSTRING(FullText, 12, 7)", "OUTPUT City, UCASE(FullText)"])),
    ceq(CP("s26_23", "6"), "[5]", "The string <code>\"Today we are learning about string handling\"</code> is stored in <code>Lesson</code>. (a) Give pseudocode that outputs how many characters <code>Lesson</code> holds, and also shows it in capitals. [3] (b) Give pseudocode that picks the word <code>string</code> out of <code>Lesson</code> and outputs it, with no variable declarations. [2]",
        ["(a) LENGTH used with Lesson", "(a) UCASE used with Lesson", "(a) Both results output", "(b) SUBSTRING with Lesson, start 29 and number 6", "(b) The result output"],
        q_model("Use the variable name in the question. The word <i>string</i> starts at position 29.", ["OUTPUT LENGTH(Lesson)", "OUTPUT UCASE(Lesson)", "OUTPUT SUBSTRING(Lesson, 29, 6)"])),
    ceq(CP("s26_21", "5(b)"), "[3]", "A surname is input into the variable <code>Surname</code>. Write pseudocode to take the first three letters of <code>Surname</code>, convert them to upper case and store the result in <code>Prefix</code>.",
        ["UCASE used correctly", "SUBSTRING used correctly: Surname, start 1, number 3", "The result assigned to Prefix"],
        q_model("One line can do all three: store ← change case ← extract.", ["Prefix ← UCASE(SUBSTRING(Surname, 1, 3))"])),
    ceq(CP("s24_22", "4(b)"), "[4]", "A membership code must be 8 characters long and its first two characters must be <code>\"GY\"</code>. (i) Write pseudocode to make sure the code entered is 8 characters long. [2] (ii) Write pseudocode to make sure the first two characters are <code>\"GY\"</code>. [2]",
        ["(i) Correct use of LENGTH", "(i) A suitable test, repeating until it is 8", "(ii) Correct use of SUBSTRING", "(ii) A suitable test against \"GY\""],
        q_model("\"Make sure\" means ask again until it is right.", ["// (i)", "REPEAT", "    INPUT Code", "UNTIL LENGTH(Code) = 8", "// (ii)", "REPEAT", "    INPUT Code", 'UNTIL SUBSTRING(Code, 1, 2) = "GY"'])),
    ceq(CP("s25_23", "4(b)(ii)"), "[5]", "A new username must contain at least 8 characters. Write pseudocode to input a username and re-input it until it is long enough, with a suitable error message. You do not need to declare variables.",
        ["A condition-controlled loop", "The username input into a variable", "LENGTH used to find the length", "A selection that tests the length is at least 8, with an error message inside the loop", "The loop ends only for a username that is long enough"],
        q_model("At least 8 means 8 is allowed: <code>&gt;= 8</code>.", ["REPEAT", '    OUTPUT "Enter a new username"', "    INPUT Username", "    IF LENGTH(Username) < 8", "      THEN", '        OUTPUT "Too short, try again"', "    ENDIF", "UNTIL LENGTH(Username) >= 8"])),
    ceq(CP("w25_22", "4(b)"), "[6]", "A social media post can be checked for the symbol <code>#</code>. Write pseudocode to input a post, check whether it contains a <code>#</code> and output a suitable message either way. Use <code>SUBSTRING(Post, Position, 1)</code>. Assume there is no more than one <code>#</code>. You do not need to declare variables, but initialise them as necessary.",
        ["Start position and flag initialised", "The post input", "A working condition-controlled loop", "Correct use of SUBSTRING", "The character compared with '#'", "Loop ends when found", "Otherwise moves to the next character and stops at the end", "Output for both found and not found", "Maximum 6 marks"],
        q_model("Two ways to stop: found, or past the last character.", ["INPUT Post", "Position ← 1", "Found ← FALSE", "REPEAT", "    IF SUBSTRING(Post, Position, 1) = '#'", "      THEN", "        Found ← TRUE", "      ELSE", "        Position ← Position + 1", "    ENDIF", "UNTIL Found OR Position > LENGTH(Post)", "IF Found", "  THEN", '    OUTPUT "The post has a hashtag"', "  ELSE", '    OUTPUT "No hashtag found"', "ENDIF"])),
    ceq(CP("w24_23", "10(b)"), "[3]", "Describe the three rules a username must meet to be accepted by this algorithm."
        + qc(["INPUT Name", "Accept ← TRUE", "IF LENGTH(Name) < 6 OR LENGTH(Name) > 15", "  THEN", "    Accept ← FALSE", "ENDIF", "IF LCASE(Name) = Name OR UCASE(Name) = Name", "  THEN", "    Accept ← FALSE", "ENDIF", "Index ← 1", "Found ← FALSE", "WHILE NOT Found AND Accept AND Index <= LENGTH(Name) DO", "    IF SUBSTRING(Name, Index, 1) = '_'", "      THEN", "        Found ← TRUE", "    ENDIF", "    Index ← Index + 1", "ENDWHILE", "IF NOT Found", "  THEN", "    Accept ← FALSE", "ENDIF"]),
        ["Between 6 and 15 characters long", "Must contain both upper-case and lower-case letters (it cannot be all one case)", "Must contain an underscore"],
        "<p>Take each IF and say what a name must be like to <b>survive</b> it. <code>LCASE(Name) = Name</code> is TRUE when there are no capitals.</p>"),
    ceq(CP("s25_22", "6"), "[10]", "(a) Complete a trace table for this algorithm using the input data <code>2, KAYAK, MOTOR</code>. [6] (b) State its purpose. [1] (c) Explain how it knows when to stop checking a word. [3]" + qc(PAL),
        ["(a) One mark for each correct column: Word, Count, Same, Left, Right and OUTPUT",
         "(b) It finds words that read the same forwards and backwards", "(c) Left marks the start and Right marks the end of the word", "(c) After each matching pair, Left goes up by 1 and Right goes down by 1", "(c) It stops when the two meet or cross, or as soon as a pair does not match"],
        "<p><b>Completed trace</b></p>" + tbl(["Word", "Count", "Same", "Left", "Right", "OUTPUT"], PT) + "<p>Total is 2 throughout.</p>"),
])

tips = tips_html(
    [("Number the characters.", "Write the positions above the example string before you choose a start."),
     ("Third value = how many.", "Not where to stop."),
     ("Spaces count.", "In LENGTH and in every position."),
     ("Do something with the result.", "Store it, output it or compare it."),
     ("Use LENGTH for the end.", "So the code works for any string."),
     ("'Until' means a loop.", "Re-input questions need REPEAT or WHILE."),
     ("Match the case.", "Change case before comparing if capitals should not matter."),
     ("Write pseudocode.", "SUBSTRING, not a Python slice, except in the final scenario question.")],
    [("Extract", "Year ← SUBSTRING(ID, 4, 2)"), ("Last character", "Last ← SUBSTRING(Word, LENGTH(Word), 1)"),
     ("Every character", "FOR Index ← 1 TO LENGTH(Word)"), ("Valid length", "UNTIL LENGTH(Code) = 8"),
     ("Either case", "IF UCASE(Reply) = \"YES\"")],
    [("Write", "Produce the pseudocode asked for."), ("Complete", "Fill in the code or trace table given."), ("State", "A short, clear answer."),
     ("Describe", "What it does, step by step."), ("Explain", "How it works and why.")]) + FC

# ---------------------------------------------------------------- animations from real values
def anim_id():
    s = "SIS11B047"; ch = list(s); r = R(["ID", "Year", "Class", "Number"])
    r.v["ID"] = s
    r.f('<b>ID ← "SIS11B047"</b>. Number the characters from 1.', [0], [0], hl=["ID"], cells=ch)
    for line, name, start, n, why in [(1, "Year", 4, 2, "Start at 4 and take 2."), (2, "Class", 6, 1, "Start at 6 and take 1."),
                                      (3, "Number", 7, 3, "LENGTH is 9, so the last 3 start at 9 - 2 = 7.")]:
        r.v[name] = sub(s, start, n)
        r.f(f'<b>{name}</b>: {why} Result "{r.v[name]}".', [line], [line], hl=[name], cells=ch, cc={i: "cur" for i in range(start - 1, start - 1 + n)})
    r.out.append("Year 11, class B, number 047")
    r.f("<b>OUTPUT</b> the pieces, separated by commas.", [4], [4], cells=ch)
    return r.js()


def anim_find():
    s = "an@sis.vn"; ch = list(s); r = R(["Position", "Found"])
    r.v["Position"] = 1; r.v["Found"] = False
    r.f("Start at position 1 with <b>Found ← FALSE</b>.", [0, 1, 2], [0, 1, 2], hl=["Position", "Found"], cells=ch)
    pos = 1
    while True:
        c = s[pos - 1]; hit = c == "@"
        r.f(f'Is character {pos}, "{c}", the @ sign?', [4], [4], cells=ch, cc={pos - 1: "cur"}, cond=(f'"{c}" = "@"', hit))
        if hit:
            r.v["Found"] = True
            r.f("TRUE, so <b>Found ← TRUE</b>. The loop stops.", [6, 11], [5], hl=["Found"], cells=ch, cc={pos - 1: "ok"})
            break
        pos += 1; r.v["Position"] = pos
        r.f(f"FALSE, so move on: <b>Position ← {pos}</b>.", [8], [7], hl=["Position"], cells=ch, cc={pos - 1: "cur"})
    r.out.append(str(pos)); r.f(f"<b>OUTPUT Position</b>: the @ is at position {pos}.", [12], [8], cells=ch, cc={pos - 1: "ok"})
    return r.js()


def anim_init():
    s = "mai tran"; ch = list(s); r = R(["Index", "First", "Second"])
    r.v["First"] = s[0]
    r.f("<b>First</b> is the character at position 1.", [0, 1], [0, 1], hl=["First"], cells=ch, cc={0: "ok"})
    for i in range(2, len(s) + 1):
        r.v["Index"] = i; prev = s[i - 2]; hit = prev == " "
        r.f(f"Index {i}: is the character <b>before</b> it a space?", [2, 3], [2, 3], hl=["Index"], cells=ch, cc={0: "ok", i - 2: "cur"},
            cond=(f'"{prev}" = " "', hit))
        if hit:
            r.v["Second"] = s[i - 1]
            r.f(f'Yes, so <b>Second</b> is the character at position {i}: "{s[i - 1]}".', [5], [4], hl=["Second"], cells=ch, cc={0: "ok", i - 1: "ok"})
    r.out.append("MT")
    r.f("<b>UCASE</b> turns both initials into capitals.", [8], [5], cells=ch, cc={0: "ok", 4: "ok"})
    return r.js()


ID_PS = ['ID ← "SIS11B047"', "Year ← SUBSTRING(ID, 4, 2)", "Class ← SUBSTRING(ID, 6, 1)", "Number ← SUBSTRING(ID, LENGTH(ID) - 2, 3)",
         'OUTPUT "Year ", Year, ", class ", Class, ", number ", Number']
ID_PY = ['id_code = "SIS11B047"', "year = id_code[3:5]", "class_letter = id_code[5]", "number = id_code[-3:]",
         'print(f"Year {year}, class {class_letter}, number {number}")']
FI_PS = ['Email ← "an@sis.vn"', "Position ← 1", "Found ← FALSE", "REPEAT", "    IF SUBSTRING(Email, Position, 1) = '@'", "      THEN",
         "        Found ← TRUE", "      ELSE", "        Position ← Position + 1", "    ENDIF", "// stop when found or at the end",
         "UNTIL Found OR Position > LENGTH(Email)", "OUTPUT Position"]
FI_PY = ['email = "an@sis.vn"', "position = 1", "found = False", "while not found and position <= len(email):", '    if email[position - 1] == "@":',
         "        found = True", "    else:", "        position = position + 1", "print(position)"]
IN_PS = ['Name ← "mai tran"', "First ← SUBSTRING(Name, 1, 1)", "FOR Index ← 2 TO LENGTH(Name)", "    IF SUBSTRING(Name, Index - 1, 1) = ' '", "      THEN",
         "        Second ← SUBSTRING(Name, Index, 1)", "    ENDIF", "NEXT Index", "OUTPUT UCASE(First), UCASE(Second)"]
IN_PY = ['name = "mai tran"', "first = name[0]", "for index in range(1, len(name)):", '    if name[index - 1] == " ":', "        second = name[index]",
         "print(first.upper() + second.upper())"]

TASKS = [("Month", "2027-03-15", 6, 2, "the month from a date"), ("Area code", "0236-555-789", 1, 4, "the area code at the start"),
         ("Surname", "Linh Pham", 6, 4, "the surname"), ("Last three", "INV-2045-HQ7", 10, 3, "the last 3 characters"),
         ("Middle", "AB-7391-XZ", 4, 4, "the four digits in the middle"), ("Seat row", "ROW14SEATC", 4, 2, "the row number")]
assert [sub(t[1], t[2], t[3]) for t in TASKS] == ["03", "0236", "Pham", "HQ7", "7391", "14"]

mcq = [
    ('What does SUBSTRING("Marble", 2, 3) return?', ["arb", "ar", "Mar", "rbl"], 0, "Start at position 2 (a) and take 3 characters."),
    ('Code is "VN-482-K". Which line extracts 482?', ["SUBSTRING(Code, 4, 3)", "SUBSTRING(Code, 3, 3)", "SUBSTRING(Code, 4, 6)", "SUBSTRING(Code, 3, 6)"], 0, "4 is at position 4, and there are 3 digits."),
    ("Which gives the last character of any string Word?", ["SUBSTRING(Word, LENGTH(Word), 1)", "SUBSTRING(Word, LENGTH(Word) - 1, 1)", "SUBSTRING(Word, 1, LENGTH(Word))", "SUBSTRING(Word, -1, 1)"], 0, "The last position equals the length."),
    ("Which loop test finds that a code is exactly 5 characters?", ["UNTIL LENGTH(Code) = 5", "UNTIL LENGTH(Code) <> 5", "UNTIL Code = 5", "UNTIL SUBSTRING(Code, 5, 1)"], 0, "REPEAT stops when the condition becomes TRUE."),
    ("Why does a line containing only UCASE(Name) earn nothing?", ["The result is not stored, output or compared", "UCASE needs two values", "UCASE only works on characters", "It must be in a loop"], 0, "A function returns a value, which must be used."),
]

js = SHARED_JS + PICKJS + f'''
tr($("#stA"), {{ label: "Taking an ID apart", title: "Taking an ID apart", pseudo: {json.dumps(ID_PS, ensure_ascii=False)}, py: {json.dumps(ID_PY)}, dwell: 2600, frames: {anim_id()} }});
tr($("#stB"), {{ label: "Searching for a character", title: "Find the @ sign", pseudo: {json.dumps(FI_PS, ensure_ascii=False)}, py: {json.dumps(FI_PY)}, dwell: 1600, frames: {anim_find()} }});
tr($("#stC"), {{ label: "Finding two initials", title: "Find two initials", pseudo: {json.dumps(IN_PS, ensure_ascii=False)}, py: {json.dumps(IN_PY)}, dwell: 1700, frames: {anim_init()} }});
const TASKS = {json.dumps([dict(label=a, s=b, st=c, n=d, what=e) for a, b, c, d, e in TASKS])};
''' + r'''
const cellsHtml = (s, hi) => [...s].map((c, i) => `<span class="${hi(i) ? "m1" : ""}">${esc(c === " " ? "␣" : c)}<small>${i + 1}</small></span>`).join("");

(() => {
  let cur = TASKS[0], a, b;
  const upd = () => {
    if (!a || !b) return;
    const s = cur.s, st = a.get(), n = b.get(), got = s.substr(st - 1, n), want = s.substr(cur.st - 1, cur.n);
    $("#hCells").innerHTML = cellsHtml(s, (i) => i >= st - 1 && i < st - 1 + n);
    $("#hCode").innerHTML = ac(`SUBSTRING(Text, ${st}, ${n})   returns   "${esc(got)}"`);
    $("#hV").innerHTML = st === cur.st && n === cur.n ? `<b>Correct.</b> It starts at position ${st} and takes ${n} character${n > 1 ? "s" : ""}.` : got === want ? "Same characters. Check the start and the number." : st !== cur.st ? "Check the <b>start</b>: which position is the first character you want?" : "The start is right. Now <b>count</b> how many characters you want.";
  };
  const ac = (t) => `<pre class="cp" style="margin:8px 0"><span class="ln">${t}</span></pre>`;
  const show = (i) => {
    cur = TASKS[i]; $$("#hB button").forEach((x, k) => x.classList.toggle("pri", k === i));
    $("#hT").innerHTML = `Text ← "${cur.s}". Extract <b>${cur.what}</b>: <code>${esc(cur.s.substr(cur.st - 1, cur.n))}</code>`;
    if (a) { a.set(1); b.set(1); }
    upd();
  };
  $("#hB").innerHTML = TASKS.map((t, i) => `<button class="b" data-i="${i}">${t.label}</button>`).join("");
  $$("#hB button").forEach((x) => (x.onclick = () => show(+x.dataset.i)));
  a = Lib.slider($("#h1"), { id: "hs", label: "Start position ", min: 1, max: 12, value: 1, onInput: upd });
  b = Lib.slider($("#h2"), { id: "hn", label: "How many characters ", min: 1, max: 8, value: 1, onInput: upd });
  show(0);
})();

(() => {
  const P = ["First N", "Last N", "After the first N", "Positions A to B"], inp = $("#pT"); let mode = 0, a, b;
  const upd = () => {
    if (!a || !b) return;
    const s = inp.value, L = s.length; $("#p2").hidden = mode !== 3;
    if (!L) { $("#pCells").innerHTML = ""; $("#pO").innerHTML = "<p>Type some text.</p>"; return; }
    const n = Math.min(a.get(), L); let st, ln, code, py;
    if (mode === 0) { st = 1; ln = n; code = `SUBSTRING(Text, 1, ${n})`; py = `text[:${n}]`; }
    if (mode === 1) { st = L - n + 1; ln = n; code = `SUBSTRING(Text, LENGTH(Text) - ${n} + 1, ${n})`; py = `text[-${n}:]`; }
    if (mode === 2) { st = n + 1; ln = L - n; code = `SUBSTRING(Text, ${n + 1}, LENGTH(Text) - ${n})`; py = `text[${n}:]`; }
    if (mode === 3) { const z = Math.max(n, Math.min(b.get(), L)); st = n; ln = z - n + 1; code = `SUBSTRING(Text, ${n}, ${z} - ${n} + 1)`; py = `text[${n - 1}:${z}]`; }
    $("#pCells").innerHTML = cellsHtml(s, (i) => i >= st - 1 && i < st - 1 + ln);
    $("#pO").innerHTML = `<div class="tw"><table class="t mono"><tr><th>Pseudocode</th><td>${code}</td></tr><tr><th>Start, number</th><td>${st}, ${ln}</td></tr><tr><th>Result</th><td>"${esc(s.substr(st - 1, ln))}"</td></tr><tr><th>Python</th><td>${py}</td></tr></table></div>`;
  };
  $("#pB").innerHTML = P.map((t, i) => `<button class="b${i ? "" : " pri"}" data-i="${i}">${t}</button>`).join("");
  $$("#pB button").forEach((x) => (x.onclick = () => { mode = +x.dataset.i; $$("#pB button").forEach((y) => y.classList.toggle("pri", y === x)); upd(); }));
  a = Lib.slider($("#p1"), { id: "pa", label: "N or A ", min: 1, max: 12, value: 3, onInput: upd });
  b = Lib.slider($("#p2"), { id: "pb", label: "B ", min: 1, max: 20, value: 8, onInput: upd });
  inp.addEventListener("input", upd); upd();
})();
''' + CLASSIFY("cl1", "A student wants to use strings in Paper 2 pseudocode. Sort each line.", ["Earns the mark", "Loses the mark"], [
    ("Initial ← SUBSTRING(Name, 1, 1)", 0), ("Last ← SUBSTRING(Word, LENGTH(Word), 1)", 0), ("OUTPUT UCASE(Name)", 0), ("UNTIL LENGTH(Code) = 6", 0),
    ("IF SUBSTRING(Code, 1, 2) = \"GY\"", 0), ("SUBSTRING(Name, 0, 1) for the first letter", 1), ("UCASE(Name) on a line by itself", 1),
    ("Initial ← Name[0]", 1), ("UNTIL LENGTH = 6", 1), ("SUBSTRING(Code, 4, 6) for positions 4 to 6", 1)],
    "The result must be used, positions start at 1, and the third value is how many.") + MATCH([
    ['LENGTH("Hoi An")', "6"], ['SUBSTRING("Hoi An", 5, 2)', '"An"'], ['UCASE("Hoi An")', '"HOI AN"'], ['LCASE("Hoi An")', '"hoi an"'],
    ['SUBSTRING("Hoi An", 1, 3)', '"Hoi"'], ['SUBSTRING("Hoi An", LENGTH("Hoi An"), 1)', '"n"']], "Spaces count, and positions start at 1.") + ORDER(
    "Count how many times the letter a appears in a word, in capitals or not.",
    ["INPUT Word", "Total ← 0", "FOR Index ← 1 TO LENGTH(Word)", "Letter ← LCASE(SUBSTRING(Word, Index, 1))", "IF Letter = 'a' THEN Total ← Total + 1 ENDIF", "NEXT Index", "OUTPUT Total"],
    "Input, set the total, loop, extract and change case, test, end loop, output.") + CALC([
    {"q": 'Code ← "HUE-2027-04". What start position does SUBSTRING need to extract 2027?', "a": 5, "sol": "H1 U2 E3 -4, so 2 is at position <b>5</b>."},
    {"q": 'Code ← "HUE-2027-04". What does SUBSTRING(Code, 10, 2) return?', "t": ["04"], "sol": "Position 10 is 0, and 2 characters give <b>04</b>."},
    {"q": 'What is LENGTH("Dragon Bridge")?', "a": 13, "sol": "Dragon (6) + space (1) + Bridge (6) = <b>13</b>."},
    {"q": 'Word ← "KEYBOARD". What does SUBSTRING(Word, LENGTH(Word) - 4, 5) return?', "t": ["BOARD"], "sol": "8 - 4 = position 4, take 5: <b>BOARD</b>."},
    {"q": "You want positions 6 to 11 of a string. How many characters is that?", "a": 6, "sol": "11 - 6 + 1 = <b>6</b>."},
    {"q": 'Word ← "PROGRAM". What does SUBSTRING(Word, 4, LENGTH(Word) - 3) return?', "t": ["GRAM"], "sol": "Start at 4, take 7 - 3 = 4: <b>GRAM</b>."}]) + MCQ(mcq, "qz1") + CARDS([
    ("LENGTH", "Returns the number of characters in a string, spaces included."), ("SUBSTRING", "SUBSTRING(String, Start, Number): takes Number characters from Start."),
    ("UCASE / LCASE", "Return the string in upper or lower case."), ("Position 1", "The first character in exam pseudocode."),
    ("Last character", "SUBSTRING(S, LENGTH(S), 1)"), ("Positions A to B", "Number of characters = B - A + 1."),
    ("Format check", "Testing part of a string with SUBSTRING."), ("Length check", "Testing LENGTH of the input, usually in a loop.")])

(D / "cx6.css").write_text(".ipin{font:600 1.05rem var(--mono);padding:9px 12px;border-radius:9px;border:2px solid var(--line);background:var(--surface);color:var(--ink);width:min(100%,420px)}\n"
                           ".mac{display:flex;flex-wrap:wrap;gap:6px;margin:8px 0}.mac span{font:700 1.1rem var(--mono);padding:8px 10px 4px;min-width:2.1em;text-align:center;border-radius:8px;border:2px solid var(--line);background:var(--surface)}\n"
                           ".mac .m1{border-color:var(--accent);color:var(--accent);background:var(--accent-soft)}.mac small{display:block;font:600 .62rem var(--sans);color:var(--muted)}\n"
                           "table.pos th,table.pos td{text-align:center;min-width:2em}\n")

build("cx6", "ig-cs-string-handling-technique", "String Handling: Technique and Practice", EYC,
      "How to take strings apart in Paper 2: finding the start and length for SUBSTRING, using LENGTH, UCASE and LCASE, loops through a string, nine past paper questions and practice.",
      tabs(learn, watch, explore, practise, real, exam, tips), js)
