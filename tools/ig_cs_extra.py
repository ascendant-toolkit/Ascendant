"""Extra exam-style questions for IGCSE Computer Science lessons.

Original questions in the style of 0478 Papers 1 and 2 (not copied from past papers). DATA maps a lesson slug to
questions: (command word, question, reminder, mark points, common mistake or None). The marks are the number of mark
points. Text is plain: `x` becomes code and < > & are escaped. build.py calls apply(), which adds them at the end of the Exam tab.
"""
import json
import re
from html import escape

START = "<!-- extra cs exam-style -->"

DATA = {}
for _mod in ("ig_cs_extra_1", "ig_cs_extra_2"):
    DATA.update(__import__(_mod).DATA)

# near-repeats of questions the lessons already have
DROP = ['Explain the difference between validation and verification.', 'Describe two characteristics of a robot.', 'Describe what is meant by artificial intelligence (AI).', 'State one difference between a procedure and a function.', 'State the four stages of the program development life cycle in the correct order.', 'Explain the difference between a variable and a constant.', 'Describe what is meant by sequence in a program.', 'Write pseudocode to input a word and output its first character and its last character.']
DATA = {k: [q for q in v if q[1] not in DROP] for k, v in DATA.items()}


def _t(s):
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", escape(s, quote=False))
    return re.sub(r"\n( +)", lambda m: "<br>" + "&nbsp;" * len(m[1]), s).replace("\n", "<br>")


def _q(cmd, q, tip, points, mistake):
    n = len(points)
    ans = " ".join(f'<span class="mk k" data-t="{i}">{_t(p)}</span>' for i, p in enumerate(points, 1))
    warn = f'\n    <div class="warn"><b class="h">Common mistake</b>{_t(mistake)}</div>' if mistake else ""
    return (f'<details class="eq"><summary><span class="cmd">{cmd}</span> <span class="mark">{n} mark{"s" if n > 1 else ""}</span> {_t(q)}</summary><div class="body">\n'
            f'    <div class="tip"><b class="h">Reminder</b>{_t(tip)}</div>\n    <div class="ans">{ans}</div>{warn}\n  </div></details>')


def apply(page, slug):
    if slug not in DATA or START in page:
        return page
    tab = re.search(r'<section id="exam"[^>]*>', page)
    if not tab:
        return page
    block = (START + '<div class="kit"><h3>More exam-style questions</h3><p>Original questions in the style of the 0478 papers, written for this site. '
             "They are not taken from past papers. Each underlined phrase earns one mark.</p>\n"
             + "\n".join(_q(*q) for q in DATA[slug]) + "</div>\n")
    rest = page[tab.end():]
    if rest.lstrip().startswith("</section>"):
        # the empty tab is filled by script, so add ours once that has run
        text = json.dumps(block, ensure_ascii=False).replace("</", "<\\/")
        js = f'document.getElementById("exam").insertAdjacentHTML("beforeend", {text});'
        main = max(re.finditer(r"<script>(.*?)</script>", page, re.S), key=lambda s: len(s[1]))
        return page[:main.end(1)] + "\n" + js + "\n" + page[main.end(1):]
    end = tab.end() + rest.index("</section>")
    return page[:end] + block + page[end:]
