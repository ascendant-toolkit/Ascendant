"""Extra exam-style questions for A-Level Economics (9708) lessons.

Original questions written in the style of the 9708 papers (not copied from past papers), each with a full model answer
marked up by skill (K, A, N, E). DATA maps a lesson slug to questions: (command word, marks, question, plan, paragraphs),
where a paragraph is a list of (skill, text). build.py calls apply(), which adds them at the end of the Exam tab.
"""
import re
from html import escape

START = "<!-- extra a-level econ exam-style -->"
CLS = {"K": "k", "A": "a", "N": "n", "E": "e"}

DATA = {}
for _mod in ("alevel_econ_1", "alevel_econ_2", "alevel_econ_3", "alevel_econ_4", "alevel_econ_5"):
    try:
        DATA.update(__import__(_mod).DATA)
    except ModuleNotFoundError:
        pass

def _short(entry):
    cmd, marks, q, plan, paras = entry
    return (cmd, marks, q, plan, [[(seg[0], seg[2:]) for seg in para.split(" || ")] for para in paras])


for _n in range(1, 7):
    try:
        for _k, _v in __import__(f"alevel_econ_s{_n}").DATA.items():
            if _k in DATA or _n == 6:   # batch 6 also covers pages with no earlier extras
                DATA[_k] = DATA.get(_k, []) + [_short(e) for e in _v]
    except ModuleNotFoundError:
        pass

# repeats of questions the lessons already have
DROP = {"consumer-equilibrium-deriving-demand-ic", "price-effect-substitution-income", "policies-to-reduce-unemployment"}
for _k in DROP:
    DATA.pop(_k, None)


def _q(cmd, marks, q, plan, paras):
    body = "".join("<p>" + " ".join(f'<span class="mk {CLS[t]}" data-t="{t}">{escape(s, quote=False)}</span>' for t, s in p) + "</p>" for p in paras)
    return (f'<details class="eq"><summary><span class="cmd">{cmd}</span> <span class="mark">{marks} marks</span> {escape(q, quote=False)}</summary><div class="body">\n'
            f'    <div class="tip"><b class="h">Plan</b>{escape(plan, quote=False)}</div>\n    <div class="ans">{body}</div>\n  </div></details>')


def apply(page, slug):
    if slug not in DATA or START in page:
        return page
    exam = re.search(r'<section id="exam"[^>]*>.*?</section>', page, re.S)
    if not exam:
        return page
    block = (START + "\n  <h3>More exam-style questions</h3>\n  <p>Original questions in the style of the 9708 papers, written for this site. "
             "They are not taken from past papers. Each answer is colour-coded by skill.</p>\n  "
             + "\n\n  ".join(_q(*q) for q in DATA[slug]) + "\n")
    at = exam.end() - len("</section>")
    return page[:at] + block + page[at:]
