"""Rebuilds a kit-made artifact: python3 tools/artifact-kit/assemble.py <name> "<title>" <slug>
Sources: <name>.body.html (tabs and sections) + <name>.js (content and activities); lib.css / lib.js are the shared components."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
name, title, slug = sys.argv[1:4]
d = pathlib.Path(__file__).parent
css, lib = (d/"lib.css").read_text(), (d/"lib.js").read_text()
body, js = (d/f"{name}.body.html").read_text(), (d/f"{name}.js").read_text()
if "uses: econ" in js.split("\n", 1)[0]: js = (d/"econ.js").read_text() + "\n" + js   # shared cost-curve helpers
extra = d/f"{name}.css"   # optional per-artifact styles (e.g. legacy chart classes)
head = ""
if extra.exists():
    ex = extra.read_text()
    if ex.startswith("/* legacy */"):   # keep the page's own CSS; kit components only inside .kit
        css = (d/"legacy_base.css").read_text() + "\n" + ex
    else:
        css += "\n" + ex
if (d/f"{name}.head.html").exists(): head = (d/f"{name}.head.html").read_text()
if slug.startswith("ac-"):   # A Level CS: each sub-question (a), (i) on its own line
    from qparts import split_parts, CSS as QCSS
    body, css = split_parts(body), css + QCSS
html = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
{head}
<style>{css}</style></head>
<body>
{body}
<script>
{lib}
{js}
Lib.initTabs();
</script>
</body></html>
"""
out = d.parent.parent/"artifacts_src"/slug


# Guard against wiping hand edits. assembled.json holds a fingerprint of each page as it was last assembled.
# If the page on disk no longer matches it, someone edited the page directly, so refuse unless forced.
# The fingerprint skips the shared kit CSS and lib.js, which change for every page when the kit grows.
import hashlib, json, os, re
def fingerprint(h):
    body = h.split("<body>", 1)[-1].split("<script>", 1)[0]
    js = h.rsplit("<script>", 1)[-1]
    js = js.split("window.Lib =", 1)[-1].split("\n", 1)[-1] if "window.Lib =" in js else js
    return hashlib.sha256(re.sub(r"\s+", " ", body + "\n--\n" + js).encode()).hexdigest()[:16]
man_path = d/"assembled.json"
man = json.loads(man_path.read_text()) if man_path.exists() else {}
new_fp = fingerprint(html)
if os.environ.get("ASSEMBLE_RECORD_ONLY"):   # seeding: remember what the generator makes, write nothing
    man[slug] = new_fp
    man_path.write_text(json.dumps(dict(sorted(man.items())), indent=0) + "\n")
    print(slug, "recorded")
    sys.exit(0)
page = out/"index.html"
if page.exists() and slug in man and not os.environ.get("ASSEMBLE_FORCE"):
    cur = fingerprint(page.read_text())
    if cur != man[slug] and cur != new_fp:
        print(f"REFUSED {slug}: artifacts_src/{slug}/index.html was edited by hand after it was last assembled, "
              f"so rebuilding would wipe those edits. Edit that page directly, or port the edits into {name}.body.html / {name}.js "
              f"and rerun with ASSEMBLE_FORCE=1.")
        sys.exit(1)
out.mkdir(parents=True, exist_ok=True)
page.write_text(html)
man[slug] = new_fp
man_path.write_text(json.dumps(dict(sorted(man.items())), indent=0) + "\n")
print(slug, len(html)//1024, "KB")
