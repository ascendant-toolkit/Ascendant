"""Shared A3 poster drawing and rendering. Needs Google Chrome and pdftoppm."""
import pathlib, subprocess, tempfile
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


def header(title, sub):
    rect(0, 0, 1188, 150, INK, rx=0)
    text(40, 74, title, 52, "#fff", True, serif=True)
    text(40, 116, sub, 22, "#cddceb")
    text(1148, 74, "Ascendant", 34, "#34d37a", True, "end", True)
    text(1148, 112, "ascendant.academy", 20, "#fff", anchor="end")


def render(name, label):
    """Writes Media/Posters/<name>.pdf and .png from what has been drawn. Returns (pdf path, svg markup)."""
    art = f'<svg viewBox="0 0 1188 1680" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="{label}"><rect width="1188" height="1680" fill="{PAPER}"/>{"".join(svg)}</svg>'
    html = (f'<!doctype html><meta charset="utf-8"><style>@page{{size:297mm 420mm;margin:0}}html,body{{margin:0}}'
            f'svg{{display:block;width:297mm;height:420mm;background:{PAPER};-webkit-print-color-adjust:exact;print-color-adjust:exact}}</style>'
            f'{art}')

    OUT.mkdir(parents=True, exist_ok=True)
    pdf = OUT / f"{name}.pdf"
    with tempfile.TemporaryDirectory() as t:
        page = pathlib.Path(t) / "poster.html"
        page.write_text(html)
        subprocess.run([CHROME, "--headless", "--disable-gpu", "--no-pdf-header-footer", f"--print-to-pdf={pdf}", page.as_uri()], check=True, capture_output=True)
    subprocess.run(["pdftoppm", "-r", "150", "-png", "-singlefile", str(pdf), str(pdf.with_suffix(""))], check=True)
    return pdf, art
