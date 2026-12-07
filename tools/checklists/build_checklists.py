"""Key ideas checklists for A Level Economics. Run: python3 tools/checklists/build_checklists.py
Content: a_econ_as.txt / a_econ_a2.txt ('== 7.1' starts a section, '#' a heading, 'Idea | detail' a tick box).
Writes artifacts_src/ae-checklist-<n-n>/. 9.1 is the original hand-made page (tools/artifact-kit/ck91.*).
Ticks are saved by position, so reordering a section's items moves students' ticks."""
import pathlib, sys
from html import escape

HERE = pathlib.Path(__file__).parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from site_data import A_ECON_AS, A_ECON_A2

KIT = ROOT / "tools" / "artifact-kit"
CSS = (KIT / "lib.css").read_text() + "\n" + (KIT / "ck91.css").read_text()
LIB, JS = (KIT / "lib.js").read_text(), (KIT / "ck91.js").read_text()
TITLES = {c["label"]: c["title"] for c in A_ECON_AS + A_ECON_A2 if c.get("syl")}


def sections():
    out, cur = {}, None
    for f in ("a_econ_as.txt", "a_econ_a2.txt"):
        for ln in (HERE / f).read_text().splitlines():
            if ln.startswith("== "):
                cur = out.setdefault(ln[3:].strip(), [])
            elif ln.startswith("# "):
                cur.append((ln[2:], []))
            elif ln.strip():
                idea, detail = ln.split(" | ", 1)
                cur[-1][1].append((idea, detail))
    return out


def page(num, groups):
    title = f"{num} Key Ideas Checklist"
    body = "".join(
        f"\n    <h2>{escape(head)}</h2>" + "".join(
            f'\n    <label><input type="checkbox"><span><b>{escape(i)}</b> {escape(d)}</span></label>' for i, d in items)
        for head, items in groups)
    key = "ck-" + num.replace(".", "-")
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<style>{CSS}</style></head>
<body>
<div class="wrap">
<header class="top">
  <div class="eyebrow">A Level Economics · 9708 · Syllabus {num} · Checklist</div>
  <h1>{num} {escape(TITLES[num])}: Key Ideas</h1>
  <p class="lead">Tick each idea once you could explain it without notes. Your ticks are saved on this device.</p>
</header>
<nav class="tablist" hidden><button role="tab" data-p="list">Checklist</button></nav>
<section id="list" role="tabpanel">
  <div class="ckbar"><strong id="count"></strong><span><button type="button" id="print">Print</button> <button type="button" id="reset">Clear ticks</button></span></div>
  <div class="ck">{body}
  </div>
</section>
</div>
<script>
{LIB}
{JS.replace("ck-9-1", key)}
Lib.initTabs();
</script>
</body></html>
"""


if __name__ == "__main__":
    data = sections()
    assert set(data) | {"9.1"} == set(TITLES), set(TITLES) ^ (set(data) | {"9.1"})
    for num, groups in data.items():
        out = ROOT / "artifacts_src" / f"ae-checklist-{num.replace('.', '-')}"
        out.mkdir(exist_ok=True)
        (out / "index.html").write_text(page(num, groups))
    print(len(data), "checklists")
