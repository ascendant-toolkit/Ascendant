"""Shared A3 poster drawing and rendering. Needs Google Chrome and pdftoppm."""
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
    room = w - 52 - len(ref) * 8.6  # long titles shrink to clear the syllabus reference
    text(x + 20, y + 46, title, min(28, room / (len(title) * 0.54)), INK, True, serif=True)
    text(x + w - 20, y + 44, ref, 15, colour, True, "end")


def formula(x, y, w, s, colour, size=21):
    rect(x, y, w, 40, PAPER, colour, 8)
    text(x + w / 2, y + 27, s, size, colour, True, "middle")


def axes(ox, oy, w, h, xl, yl, below=0):
    line(ox, oy, ox + w, oy)
    line(ox, oy + below, ox, oy - h)
    text(ox + w, oy + 22, xl, 14, MUTED, anchor="end")
    text(ox + 6, oy - h - 6, yl, 14, MUTED)


def header(title, sub, size=52):
    rect(0, 0, 1188, 150, INK, rx=0)
    text(40, 74, title, size, "#fff", True, serif=True)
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


def site_page(slug, title, eyebrow, lead, art):
    """Writes artifacts_src/<slug>/: the poster with a Print button, no PDF stored."""
    css = (ROOT / "tools" / "artifact-kit" / "lib.css").read_text()
    # as an image, so lesson CSS cannot restyle the drawing; it still prints as vectors
    preview = base64.b64encode(art.encode()).decode()
    site = ROOT / "artifacts_src" / slug
    site.mkdir(parents=True, exist_ok=True)
    (site / "index.html").write_text(f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<style>{css}
.poster{{display:block;width:100%;height:auto;border:1px solid var(--line);margin-top:16px}}
@page{{size:A3;margin:0}}
@media print{{
  html,body{{margin:0;padding:0;background:#fff}}
  body>:not(.wrap),.wrap>:not(.poster){{display:none!important}}
  .wrap{{max-width:none;margin:0;padding:0}}
  /* fits whatever paper is chosen, always on one sheet */
  .poster{{width:100%;height:99.5vh;object-fit:contain;border:0;margin:0;-webkit-print-color-adjust:exact;print-color-adjust:exact}}
}}</style></head>
<body>
<div class="wrap">
<header class="top">
  <div class="eyebrow">{eyebrow}</div>
  <h1>{title}</h1>
  <p class="lead">{lead}</p>
</header>
<style id="paper">@page{{size:A3}}</style>
<p class="row"><button type="button" class="b pri" data-size="A4">Print A4</button> <button type="button" class="b pri" data-size="A3">Print A3</button></p>
<p class="note">A4 suits a student's folder, A3 the classroom wall. Check the paper size matches in the print window, or choose "Save as PDF" to keep a copy. A computer works best.</p>
<img class="poster" alt="{title}" src="data:image/svg+xml;base64,{preview}">
</div>
<script>
document.querySelectorAll("[data-size]").forEach(b => b.onclick = () => {{
  document.getElementById("paper").textContent = "@page{{size:" + b.dataset.size + "}}";
  window.print();
}});
</script>
</body></html>
""")
