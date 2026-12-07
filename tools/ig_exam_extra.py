"""Extra exam-style questions for IGCSE Economics lessons.

Original questions written in the style of 0455 Paper 2 (not copied from past papers), each with a model answer marked up
by skill. DATA maps a lesson slug to questions: (command word, marks, question, reminder, paragraphs), where a paragraph is a
list of (skill, sentence) and skill is K, A, N or E. build.py calls apply(), which adds them at the end of the Exam tab.
"""
import re
from html import escape

START = "<!-- extra exam-style -->"
CLS = {"K": "k", "A": "a", "N": "n", "E": "e"}

DATA = {}
for _mod in ("ig_exam_extra_1", "ig_exam_extra_2", "ig_exam_extra_3", "ig_exam_extra_4"):
    DATA.update(__import__(_mod).DATA)

# fuller model answers for the 6 and 8 mark questions, keyed "slug|n"
FULL = {}
for _mod in ("ig_exam_full_a", "ig_exam_full_b", "ig_exam_full_c"):
    FULL.update(__import__(_mod).FULL)
for _slug, _qs in DATA.items():
    _n = 0
    for _i, _q in enumerate(_qs):
        if _q[1] in (6, 8):
            _n += 1
            if f"{_slug}|{_n}" in FULL:
                _qs[_i] = _q[:4] + (FULL[f"{_slug}|{_n}"],)

# near-repeats of questions the lessons already have
DROP = ['Explain how a government could use a subsidy to help reduce a current account deficit.', "Explain what is meant by the question 'for whom to produce'.", 'Explain two characteristics of a competitive market.', 'Explain the difference between an economic good and a free good.', 'Explain two internal economies of scale.', 'Explain the difference between price elastic and price inelastic demand.', 'Explain the difference between elastic and inelastic supply.', 'Explain why the supply of fresh strawberries is price inelastic in the short run.', 'Explain the difference between revenue and profit.', 'Explain the difference between an extension of supply and an increase in supply.', 'Explain one consequence of a persistent current account deficit.', 'Discuss whether economic growth is always harmful to the environment.', 'Explain what is meant by a recession.', 'Explain the difference between inflation and deflation.', 'Explain two causes of poverty.', 'Explain the difference between absolute poverty and relative poverty.', 'Explain the difference between supply-side policy and demand-side policy.', 'Explain how privatisation might improve efficiency.']
DATA = {k: [q for q in v if q[2] not in DROP] for k, v in DATA.items()}
for _k, _v in __import__("ig_exam_extra_5").DATA.items():   # gap fillers
    DATA[_k] = DATA.get(_k, []) + _v


def _q(cmd, marks, q, tip, paras):
    body = "".join("<p>" + " ".join(f'<span class="mk {CLS[t]}" data-t="{t}">{s}</span>' for t, s in p) + "</p>" for p in paras)
    return (f'<details class="eq"><summary><span class="cmd">{cmd}</span> <span class="mark">{marks} marks</span> {q}</summary><div class="body">\n'
            f'    <div class="tip"><b class="h">Reminder</b>{tip}</div>\n    <div class="ans">{body}</div>\n  </div></details>')


def apply(page, slug):
    if slug not in DATA or START in page:
        return page
    exam = re.search(r'<section id="exam"[^>]*>.*?</section>', page, re.S)
    if not exam:
        return page
    block = (START + "\n  <h3>More exam-style questions</h3>\n  <p>Original questions in the style of the 0455 papers, written for this site. "
             "They are not taken from past papers.</p>\n  " + "\n\n  ".join(_q(*q) for q in DATA[slug]) + "\n")
    at = exam.end() - len("</section>")
    return page[:at] + block + page[at:]
