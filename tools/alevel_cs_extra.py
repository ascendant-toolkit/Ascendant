"""Extra exam-style questions for A-Level Computer Science (9618) lessons.

Original questions in the style of the 9618 papers (not copied from past papers). DATA maps a lesson slug to two
questions, a longer one then a shorter one: (command word, question, reminder, mark points, common mistake or None).
Rendering is shared with the IGCSE CS module. build.py calls apply(), which adds them at the end of the Exam tab.
"""
import json
import re

import ig_cs_extra as _ig

START = "<!-- extra a-level cs exam-style -->"

DATA = {}
for _n in range(1, 8):
    try:
        DATA.update(__import__(f"alevel_cs_{_n}").DATA)
    except ModuleNotFoundError:
        pass

# lessons whose Exam tab holds several nested sections: add the block at the end of the tab, not the first section
OUTER = {"linked-lists", "implementing-adts", "big-o-notation"}

DROP = set()  # (slug, question start) pairs that repeat an existing question


def _block(slug):
    qs = [q for q in DATA[slug] if (slug, q[1][:40]) not in DROP]
    return (START + '<div class="kit"><h3>More exam-style questions</h3><p>Original questions in the style of the 9618 papers, written for this site. '
            "They are not taken from past papers. Each coloured phrase earns one mark.</p>\n"
            + "\n".join(_ig._q(*q) for q in qs) + "</div>\n")


def apply(page, slug):
    if slug not in DATA or START in page:
        return page
    tab = re.search(r'<section id="exam"[^>]*>', page)
    if not tab:
        return page
    if slug in OUTER:
        end = page.rindex("</section>", 0, page.index('<section id="tips"'))
        return page[:end] + _block(slug) + page[end:]
    qs = [q for q in DATA[slug] if (slug, q[1][:40]) not in DROP]
    block = (START + '<div class="kit"><h3>More exam-style questions</h3><p>Original questions in the style of the 9618 papers, written for this site. '
             "They are not taken from past papers. Each coloured phrase earns one mark.</p>\n"
             + "\n".join(_ig._q(*q) for q in qs) + "</div>\n")
    rest = page[tab.end():]
    if rest.lstrip().startswith("</section>"):
        text = json.dumps(block, ensure_ascii=False).replace("</", "<\\/")
        js = f'document.getElementById("exam").insertAdjacentHTML("beforeend", {text});'
        main = max(re.finditer(r"<script>(.*?)</script>", page, re.S), key=lambda s: len(s[1]))
        return page[:main.end(1)] + "\n" + js + "\n" + page[main.end(1):]
    end = tab.end() + rest.index("</section>")
    return page[:end] + block + page[end:]
