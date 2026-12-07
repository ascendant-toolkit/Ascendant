"""A3 classroom version of the 9.1 formula sheet. Run: python3 tools/posters/poster_9_1_formulae.py
Writes a PDF and PNG to Media/Posters/ (git-ignored) and the site print page
artifacts_src/formula-poster-9-1/. Keep in step with tools/artifact-kit/fs91.body.html."""
from poster_common import *


def box(x, y, w, h, title, rule, colour):
    rect(x, y, w, h, "#fff", LINE)
    rect(x, y, w, 8, colour, rx=4)
    text(x + 20, y + 48, title, 30, INK, True, serif=True)
    text(x + 20, y + 84, rule, 21, colour, True)


def stack(x, y, w, rows, example, size=25, gap=43):
    for i, r in enumerate(rows):
        yy = y + i * gap
        text(x, yy, r, size, INK, True)
        line(x, yy + min(14, gap - 24), x + w, yy + min(14, gap - 24), LINE, 1.5, True)
    lines(x, y + len(rows) * gap + 6, example, 19, 25, MUTED)


def table(x, y, cols, rows, size=24, gap=40, width=1100):
    for r, row in enumerate(rows):
        for cx, cell in zip(cols, row):
            text(x + cx, y + r * gap, cell, size, INK, r == 0)
        line(x, y + r * gap + 13, x + width, y + r * gap + 13, LINE, 1.5)


header("9.1 Formula Sheet", "A Level Economics 9708  ·  every calculation in the circular flow of income")

# where an extra dollar goes
rect(24, 170, 1140, 190, "#fff", LINE)
text(44, 212, "Start here: where does an extra $1 of income go?", 28, INK, True, serif=True)
x = 44
for label, share, colour in (("Spent at home 0.6", 6, GREEN), ("Saved 0.2", 2, AMBER), ("Tax 0.1", 1, PURPLE), ("Imports 0.1", 1, RED)):
    w = share * 110
    rect(x, 232, w - 5, 62, colour, rx=6)
    text(x + w / 2 - 2, 270, label, 17 if share == 1 else 22, "#fff", True, "middle")
    x += w
line(44, 308, 699, 308, MUTED, 3)
line(709, 308, 1139, 308, MUTED, 3)
text(371, 340, "passed on: 1 − MPW", 21, anchor="middle")
text(924, 340, "leaks out: MPW = MPS + MRT + MPM = 0.4", 21, INK, True, "middle")

box(24, 380, 1140, 305, "1  Average and marginal", "Average = total ÷ total income.   Marginal = CHANGE ÷ CHANGE in income.", BLUE)
table(44, 502, (0, 260, 680), (("", "Average", "Marginal"), ("Consume", "APC = C ÷ Y", "MPC = ΔC ÷ ΔY"), ("Save", "APS = S ÷ Y", "MPS = ΔS ÷ ΔY"),
                               ("Import", "APM = M ÷ Y", "MPM = ΔM ÷ ΔY"), ("Tax", "ART = T ÷ Y", "MRT = ΔT ÷ ΔY")), 23, 34)
text(44, 674, "No government or trade: APC + APS = 1 and MPC + MPS = 1.", 18, MUTED)

box(24, 705, 560, 295, "2  The multiplier", "k = 1 ÷ whatever leaks out.", GREEN)
for i, (economy, f) in enumerate((("Closed, no government", "1 ÷ MPS"), ("Closed, with government", "1 ÷ (MPS + MRT)"),
                                  ("Open, no government", "1 ÷ (MPS + MPM)"), ("Open, with government", "1 ÷ (MPS + MRT + MPM)"))):
    y = 830 + i * 41
    text(44, y, economy, 18)
    text(564, y, f, 20, INK, True, "end")
    line(44, y + 14, 564, y + 14, LINE, 1.5)
text(44, 988, "Also 1 ÷ (1 − MPC) in the first case.  Here k = 1 ÷ 0.4 = 2.5", 17, MUTED)

box(604, 705, 560, 295, "3  Using the multiplier", "Know two, find the third.", GREEN)
stack(624, 828, 520, ("ΔY = k × ΔJ", "k = ΔY ÷ ΔJ", "ΔJ = ΔY ÷ k", "MPW = 1 ÷ k"), ["G up $100m:  ΔY = 2.5 × 100 = $250m"], gap=39)

box(24, 1020, 560, 300, "4  Consumption and saving", "Autonomous part + induced part.", PURPLE)
stack(44, 1142, 520, ("C = a + cY", "S = −a + sY", "c = MPC,   s = MPS = 1 − c", "Break-even (S = 0):  Y = a ÷ s"),
      ["Closed, no government, a = 50, c = 0.8:", "break-even Y = 50 ÷ 0.2 = 250"], 24, 34)

box(604, 1020, 560, 300, "5  The accelerator", "Investment follows the CHANGE in income.", RED)
stack(624, 1145, 520, ("Induced investment = v × ΔY", "v = induced investment ÷ ΔY", "Gross = induced + replacement"),
      ["v = 2, income up $15m: induced investment $30m.", "Next year up only $10m: induced investment $20m."], 24, 46)

box(24, 1340, 560, 270, "6  Equilibrium income", "What goes in equals what comes out.", BLUE)
stack(44, 1463, 520, ("J = I + G + X      W = S + T + M", "Equilibrium:  J = W", "or  Y = C + I + G + (X − M)"),
      ["C = 50 + 0.8Y, I = 30:  Y = 80 + 0.8Y, so Y = 400"], 24, 42)

box(604, 1340, 560, 270, "7  Closing a gap", "Divide the income gap by the multiplier.", AMBER)
stack(624, 1463, 520, ("Spending change = (Yf − Ye) ÷ k", "Ye below Yf: deflationary, spend more", "Ye above Yf: inflationary, spend less"),
      ["$500m short and k = 2.5: add $200m, not $500m"], 23, 42)

rect(24, 1624, 1140, 42, INK, rx=8)
text(594, 1652, "Check: marginal not average?  Every leakage included?  Working shown?  Units given?", 19, "#fff", True, "middle")

pdf, art = render("9.1 Formula Sheet poster A3", "Poster of the 9.1 formulae")

site_page("formula-poster-9-1", "9.1 Formula Poster", "A Level Economics · 9708 · Syllabus 9.1 · Poster",
          "Every calculation in the circular flow of income on one sheet, for A4 or A3. It also stays sharp at A2.", art)
print(pdf)
