"""Shared builder for the five IGCSE CS 7.3 resource pages (sm1 totalling .. sm5 bubble sort)."""
import builtins, html as _h, json
from lp7k import *  # noqa: F401,F403
from p814k import D, STYLES, CMD_WORDS
from lp7k import CSS, JS


def run(py, inputs=()):
    """Runs the example's Python so the shown output can never disagree with the code."""
    feed, out = list(inputs), []
    env = {"__builtins__": {**vars(builtins), "input": lambda *a: str(feed.pop(0)), "print": lambda *a: out.append(" ".join(map(str, a)))}}
    exec("\n".join(py), env)
    assert not feed, f"unused inputs {feed} in {py}"
    return out


class Ex:
    """Collects worked examples: each becomes a heading, a story, what is typed in, the output and a code panel."""

    def __init__(s):
        s.html, s.js = [], []

    def head(s, title, text=""):
        s.html.append(f'  <h2>{title}</h2>\n' + (f"  <p>{text}</p>\n" if text else ""))

    def add(s, title, story, ps, py, inp=()):
        n = len(s.js) + 1
        out = run(py, inp)
        io = (f"<b>Typed in:</b> <code>{_h.escape(', '.join(map(str, inp)))}</code><br>" if inp else "")
        io += f"<b>Output:</b> <code>{_h.escape(' | '.join(out))}</code>"
        s.html.append(f'  <div class="card"><h3>Example {n}: {title}</h3><p>{story}</p><div id="ex{n}" class="code"></div><p class="note">{io}</p></div>\n')
        s.js.append(f'Lib.codePanel($("#ex{n}"), {{ pseudo: {J(ps)}, py: {J(py)} }});')


def anim(el, label, title, ps, py, frames):
    return f'tr($("#{el}"), {{ label: {J(label)}, title: {J(title)}, pseudo: {J(ps)}, py: {J(py)}, frames: {frames} }});'


def page(name, title, lead, big, learn, ex, watch, memorise, explore, practise, real, exam, tipshtml, js):
    tabs = [("learn", "Learn"), ("examples", "Examples"), ("watch", "Watch"), ("memorise", "Memorise"), ("explore", "Explore"),
            ("practise", "Practise"), ("real", "Why use it?"), ("exam", "Exam questions"), ("tips", "Tips &amp; keywords")]
    sec = dict(learn=f'  <div class="card big">\n    <h3>The big idea</h3>\n    <p>{big}</p>\n  </div>\n' + learn,
               examples="  <p>Read the story, cover the code and try to write it, then check. Every example has a Pseudocode tab and a Python tab.</p>\n" + "".join(ex.html),
               watch=watch, memorise=memorise, explore=explore, practise=practise, real=real,
               exam="  <h2>Exam-style questions</h2>\n  <p>Written for this page in the style of Paper 2. Open each one for a reminder, a model answer and the common mistake. Each underlined phrase earns one mark.</p>\n" + exam,
               tips=tipshtml + CMD_WORDS + '  <h2>Keyword flashcards</h2>\n  <div id="fc1"></div>\n')
    nav = "".join(f'  <button role="tab" data-p="{k}">{t}</button>\n' for k, t in tabs)
    panels = "".join(f'<section id="{k}" role="tabpanel"{" hidden" if i else ""}>\n{sec[k]}</section>\n\n' for i, (k, _) in enumerate(tabs))
    body = STYLES + f'''<div class="wrap">
<header class="top">
  <div class="eyebrow">IGCSE Computer Science · 0478 · Chapter 7 · 7.3 Standard methods</div>
  <h1>{title}</h1>
  <p class="lead">{lead}</p>
</header>

<nav class="tablist" role="tablist" aria-label="Sections">
{nav}</nav>

{panels}</div>
'''
    (D / f"{name}.body.html").write_text(body)
    (D / f"{name}.css").write_text(CSS + ".card h3{margin-top:0}\n.inrow input{width:min(100%,420px)}\n")
    (D / f"{name}.js").write_text(JS + "\n".join(ex.js + js) + "\n")
