"""A3 classroom poster for A Level Economics 9.1. Run: python3 tools/posters/poster_9_1.py
Writes a PDF and PNG preview to Media/Posters/ (git-ignored) and the site download page
artifacts_src/poster-9-1/. Needs Google Chrome and pdftoppm."""
import base64, pathlib, subprocess, tempfile
from html import escape

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = ROOT / "Media" / "Posters"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
PAPER, INK, MUTED, LINE = "#f5f3ee", "#17202a", "#4d5b68", "#d9d4c7"
BLUE, GREEN, RED, AMBER, PURPLE = "#2b5d7c", "#1d7a4c", "#b3372f", "#a85d00", "#7a3fa0"
SERIF, SANS = "Georgia, serif", "Helvetica, Arial, sans-serif"
svg = []


def text(x, y, s, size=17, fill=INK, bold=False, anchor="start", serif=False):
    svg.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" font-family="{SERIF if serif else SANS}" '
               f'font-weight="{700 if bold else 400}" text-anchor="{anchor}" xml:space="preserve" style="white-space:pre">{escape(s)}</text>')


def lines(x, y, rows, size=17, gap=24, fill=INK, **kw):
    for i, r in enumerate(rows):
        text(x, y + i * gap, r, size, fill, **kw)


def rect(x, y, w, h, fill="#fff", stroke="none", rx=12):
    svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>')


def line(x1, y1, x2, y2, c=INK, w=2, dash=False):
    d = ' stroke-dasharray="6 5"' if dash else ""
    svg.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{c}" stroke-width="{w}" stroke-linecap="round"{d}/>')


def arrow(x1, y1, x2, y2, c=INK, w=4):
    import math
    a = math.atan2(y2 - y1, x2 - x1)
    h = 7 + w * 1.6
    bx, by = x2 - h * math.cos(a), y2 - h * math.sin(a)
    line(x1, y1, bx, by, c, w)
    px, py = -math.sin(a) * h * 0.55, math.cos(a) * h * 0.55
    svg.append(f'<polygon points="{x2},{y2} {bx + px},{by + py} {bx - px},{by - py}" fill="{c}"/>')


def panel(x, y, w, h, title, ref, colour):
    rect(x, y, w, h, "#fff", LINE)
    rect(x, y, w, 8, colour, rx=4)
    text(x + 20, y + 46, title, 28, INK, True, serif=True)
    text(x + w - 20, y + 44, ref, 15, colour, True, "end")


def formula(x, y, w, s, colour, size=21):
    rect(x, y, w, 40, PAPER, colour, 8)
    text(x + w / 2, y + 27, s, size, colour, True, "middle")


def axes(ox, oy, w, h, xl, yl, below=0):
    line(ox, oy, ox + w, oy)
    line(ox, oy + below, ox, oy - h)
    text(ox + w, oy + 22, xl, 14, MUTED, anchor="end")
    text(ox + 6, oy - h - 6, yl, 14, MUTED)


# header
rect(0, 0, 1188, 150, INK, rx=0)
text(40, 74, "The Circular Flow of Income", 52, "#fff", True, serif=True)
text(40, 116, "A Level Economics 9708  ·  Syllabus 9.1  ·  the key ideas on one wall", 22, "#cddceb")
text(1148, 74, "Ascendant", 34, "#34d37a", True, "end", True)
text(1148, 112, "ascendant.academy", 20, "#fff", anchor="end")

# 1 circular flow
panel(24, 170, 1140, 330, "1  Injections, withdrawals and equilibrium", "AS 4.2 · 9.1", BLUE)
for x, name in ((232, "HOUSEHOLDS"), (700, "FIRMS")):
    rect(x, 290, 220, 110, BLUE)
    text(x + 110, 353, name, 25, "#fff", True, "middle")
arrow(452, 312, 700, 312, GREEN, 6)
text(576, 266, "Consumption (C)", 19, GREEN, True, "middle")
text(576, 290, "spending on domestic output", 15, MUTED, anchor="middle")
arrow(700, 378, 452, 378, BLUE, 6)
text(576, 408, "Income (Y)", 19, BLUE, True, "middle")
text(576, 430, "wages, rent, interest, profit", 15, MUTED, anchor="middle")
text(44, 258, "WITHDRAWALS  W = S + T + M", 18, RED, True)
for i, s in enumerate(("Saving (S)", "Taxes (T)", "Imports (M)")):
    y = 305 + i * 45
    arrow(232, 345, 176, y - 6, RED, 3)
    text(44, y, s, 19, RED, True)
text(1144, 258, "INJECTIONS  J = I + G + X", 18, GREEN, True, "end")
for i, s in enumerate(("Investment (I)", "Government (G)", "Exports (X)")):
    y = 305 + i * 45
    arrow(970, y - 6, 920, 345, GREEN, 3)
    text(1144, y, s, 19, GREEN, True, "end")
formula(274, 444, 640, "Equilibrium: J = W    ·    J > W income rises    ·    J < W income falls", INK, 18)

# 2 multiplier
panel(24, 520, 560, 370, "2  The multiplier", "9.1.1", GREEN)
text(44, 598, "A change in injections changes income by more.", 18)
formula(44, 612, 520, "k = ΔY ÷ ΔJ        ΔY = k × ΔJ", GREEN)
formula(44, 660, 250, "Simple:  1 ÷ MPS", GREEN, 19)
formula(304, 660, 260, "1 ÷ (MPS+MRT+MPM)", GREEN, 19)
text(44, 728, "$100m injected, 60% of extra income re-spent", 16, MUTED)
for i, v in enumerate((100, 60, 36, 22, 13)):
    x = 52 + i * 62
    rect(x, 848 - v * 0.9, 44, v * 0.9, GREEN, rx=3)
    text(x + 22, 842 - v * 0.9, str(v), 15, INK, True, "middle")
    text(x + 22, 868, f"R{i + 1}", 14, MUTED, anchor="middle")
text(376, 800, "…  total", 18, MUTED)
text(376, 840, "$250m", 38, GREEN, True, serif=True)
text(376, 866, "k = 1 ÷ 0.4 = 2.5", 17)

# 3 accelerator
panel(604, 520, 560, 370, "3  The accelerator", "9.1.2", RED)
text(624, 598, "Induced investment depends on the CHANGE in income.", 18)
formula(624, 612, 520, "Induced investment = v × ΔY", RED)
text(624, 678, "v = capital-output ratio. Here v = 2.", 17, MUTED)
for i, (y_, inv) in enumerate(((110, 20), (125, 30), (135, 20), (138, 6))):
    x = 636 + i * 128
    text(x + 40, 710, f"Y = {y_}", 18, BLUE, True, "middle")
    rect(x + 12, 828 - inv * 3, 56, inv * 3, RED, rx=3)
    text(x + 40, 821 - inv * 3, f"I = {inv}", 16, INK, True, "middle")
    text(x + 40, 848, f"Year {i + 2}", 14, MUTED, anchor="middle")
text(884, 874, "Income still rises, yet investment can fall.", 17, RED, True, "middle")

# 4 consumption and saving
panel(24, 910, 560, 360, "4  Consumption and saving", "9.1.2", PURPLE)
ox, oy = 62, 1180
axes(ox, oy, 280, 190, "Income (Y)", "C, S", 62)
line(ox, oy, ox + 185, oy - 185, MUTED, 2, True)
text(ox + 180, oy - 190, "45°", 15, MUTED)
line(ox, oy - 55, ox + 235, oy - 55 - 235 * 0.6, PURPLE, 4)
text(ox + 241, oy - 193, "C", 20, PURPLE, True)
line(ox, oy + 55, ox + 235, oy + 55 - 235 * 0.4, AMBER, 4)
text(ox + 241, oy - 38, "S", 20, AMBER, True)
line(ox + 137.5, oy - 137.5, ox + 137.5, oy, MUTED, 1.5, True)
text(ox - 8, oy - 50, "a", 18, PURPLE, True, "end")
text(ox - 8, oy + 60, "−a", 18, AMBER, True, "end")
formula(380, 972, 184, "C = a + cY", PURPLE, 20)
formula(380, 1020, 184, "S = −a + sY", AMBER, 20)
lines(380, 1092, ["a = autonomous", "(not from income)", "cY, sY = induced", "(rise with income)", "c = MPC,  s = MPS"], 17, 25)
text(44, 1256, "Shifted by wealth, interest rates, confidence, credit and tax.", 16, MUTED)

# 5 investment, G, net exports
panel(604, 910, 560, 360, "5  Other parts of AD", "9.1.2", AMBER)
formula(624, 972, 520, "AD = C + I + G + (X − M)", AMBER)
for i, (head, body) in enumerate((
        ("Autonomous investment", ["Not caused by changes in income: interest rates,", "technology, expectations, government policy."]),
        ("Induced investment", ["Caused by changes in income and demand", "(the accelerator)."]),
        ("Government spending (G)", ["Policy aims, tax revenue, borrowing, the state", "of the economy, political priorities."]),
        ("Net exports (X − M)", ["Incomes at home and abroad, exchange rate,", "relative prices, quality, trade barriers."]))):
    y = 1040 + i * 60
    text(624, y, head, 18, AMBER, True)
    lines(624, y + 20, body, 16, 18)

# 6 gaps
panel(24, 1290, 750, 280, "6  Gaps at full employment (Yf)", "9.1.3", BLUE)
for ox, title, yf, colour in ((62, "Deflationary gap", 135, RED), (432, "Inflationary gap", 40, GREEN)):
    oy = 1515
    text(ox + 190, 1366, title, 20, colour, True)
    axes(ox, oy, 280, 130, "Y", "AE")
    ae = lambda d: oy - 55 - d * 0.35
    line(ox, oy, ox + 140, oy - 140, MUTED, 2, True)
    text(ox + 144, oy - 126, "45°", 14, MUTED)
    line(ox, ae(0), ox + 235, ae(235), BLUE, 4)
    text(ox + 241, ae(235) + 5, "AE", 17, BLUE, True)
    ye = 55 / 0.65
    line(ox + ye, oy - ye, ox + ye, oy, MUTED, 1.5, True)
    line(ox + yf, oy, ox + yf, min(oy - yf, ae(yf)), MUTED, 1.5, True)
    line(ox + yf, oy - yf, ox + yf, ae(yf), colour, 7)
    text(ox + ye, oy + 20, "Ye", 15, INK, True, "middle")
    text(ox + yf, oy + 20, "Yf", 15, colour, True, "middle")
text(399, 1560, "Change in spending needed = income gap ÷ k", 18, INK, True, "middle")

# 7 exam
panel(794, 1290, 370, 280, "7  Evaluate", "Exam", GREEN)
for i, (head, body) in enumerate((
        ("Spare capacity?", "If little, prices may rise."),
        ("Leakages?", "High MPM or tax: small k."),
        ("Time lags?", "Effects may come late."),
        ("Confidence?", "Firms may not invest."),
        ("Interaction?", "Multiplier ⇄ accelerator."))):
    y = 1368 + i * 42
    text(814, y, head, 18, GREEN, True)
    text(814, y + 20, body, 16)

# footer
rect(24, 1590, 1140, 66, INK)
text(594, 1618, "APC = C ÷ Y    MPC = ΔC ÷ ΔY    APS = S ÷ Y    MPS = ΔS ÷ ΔY    APM = M ÷ Y    MPM = ΔM ÷ ΔY", 18, "#fff", anchor="middle")
text(594, 1644, "ART = T ÷ Y    MRT = ΔT ÷ ΔY    ·    MPW = MPS + MRT + MPM    ·    no government or trade: MPC + MPS = 1", 18, "#fff", anchor="middle")

art = f'<svg viewBox="0 0 1188 1680" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Poster of the key ideas in 9.1"><rect width="1188" height="1680" fill="{PAPER}"/>{"".join(svg)}</svg>'
html = (f'<!doctype html><meta charset="utf-8"><style>@page{{size:297mm 420mm;margin:0}}html,body{{margin:0}}'
        f'svg{{display:block;width:297mm;height:420mm;background:{PAPER};-webkit-print-color-adjust:exact;print-color-adjust:exact}}</style>'
        f'{art}')

OUT.mkdir(parents=True, exist_ok=True)
pdf = OUT / "9.1 Circular Flow poster A3.pdf"
with tempfile.TemporaryDirectory() as t:
    page = pathlib.Path(t) / "poster.html"
    page.write_text(html)
    subprocess.run([CHROME, "--headless", "--disable-gpu", "--no-pdf-header-footer", f"--print-to-pdf={pdf}", page.as_uri()], check=True, capture_output=True)
subprocess.run(["pdftoppm", "-r", "150", "-png", "-singlefile", str(pdf), str(pdf.with_suffix(""))], check=True)

# the site copy: one self-contained file, because locked lessons only bundle text files
css = (ROOT / "tools" / "artifact-kit" / "lib.css").read_text()
data = base64.b64encode(pdf.read_bytes()).decode()
preview = base64.b64encode(art.encode()).decode()   # as an image, so lesson CSS cannot restyle it
site = ROOT / "artifacts_src" / "poster-9-1"
site.mkdir(parents=True, exist_ok=True)
(site / "index.html").write_text(f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>9.1 Classroom Poster</title>
<style>{css}
.dl{{display:inline-block;padding:10px 18px;border-radius:8px;background:var(--accent);color:var(--accent-ink);font-weight:700;text-decoration:none}}
.poster{{display:block;width:100%;height:auto;border:1px solid var(--line);margin-top:16px}}</style></head>
<body>
<div class="wrap">
<header class="top">
  <div class="eyebrow">A Level Economics · 9708 · Syllabus 9.1 · Poster</div>
  <h1>9.1 Classroom Poster</h1>
  <p class="lead">The key ideas of the circular flow of income on one A3 sheet. It stays sharp if printed at A2.</p>
</header>
<p><a class="dl" download="ascendant-9.1-circular-flow-poster-A3.pdf" href="data:application/pdf;base64,{data}">Download the PDF</a></p>
<img class="poster" alt="Poster of the key ideas in 9.1" src="data:image/svg+xml;base64,{preview}">
</div>
</body></html>
""")
print(pdf)
