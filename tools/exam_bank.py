"""Exam question bank: one page per subject with every exam-style question from its lessons, in tabs by topic.

build.py calls collect() once per course (memoised) and uses page() for the locked artifact `<course>-exam-bank`.
Questions are lifted out of the lessons' <details class="eq"> blocks after all content passes have run, so the bank
always matches what the lessons show. A question that sits in lessons under several topics is repeated under each;
inside one topic it is shown once. The generic exam technique tab only keeps questions found nowhere else.
"""
import html
import json
import re
from pathlib import Path

KIT = Path(__file__).parent / "artifact-kit"
PAST = re.compile(r"\b(?:9618|9708|0478|0455)/\d{2}\b|\b(?:May/June|Oct/Nov|Feb/March)\s+\d{4}\b")
EXTRA_CSS = """
.wrap{max-width:1040px}
.bank-tabs{display:flex;flex-wrap:wrap;gap:6px;margin:6px 0 8px;align-items:center}
.bank-tabs .lv{font:700 .72rem var(--sans);letter-spacing:.08em;text-transform:uppercase;color:var(--muted);flex-basis:100%;margin-top:10px}
.bank-tabs button{font:600 .84rem var(--sans);padding:7px 11px;border-radius:9px;border:1px solid var(--line);background:var(--surface);color:var(--muted);cursor:pointer;text-align:left}
.bank-tabs button:hover{color:var(--ink)}
.bank-tabs button[aria-selected=true]{background:var(--accent);color:var(--accent-ink);border-color:var(--accent)}
.bank-tabs button .n{font-weight:700;opacity:.75;margin-left:6px}
.bank-bar{display:flex;gap:10px;flex-wrap:wrap;align-items:center;margin:14px 0 6px;position:sticky;top:0;background:var(--bg);padding:8px 0;z-index:5;border-bottom:1px solid var(--line)}
.bank-bar input,.bank-bar select{font:500 .92rem var(--sans);padding:8px 11px;border-radius:9px;border:1px solid var(--line);background:var(--surface);color:var(--ink)}
.bank-bar input{flex:1;min-width:200px}
.bank-bar .cnt{font:600 .85rem var(--sans);color:var(--muted)}
.bank-pane h2.top{margin-top:8px}
.bank-pane details.grp{margin:14px 0 0}
.bank-pane summary.chh{cursor:pointer;list-style:none;margin:0 0 10px;padding:6px 0;border-bottom:2px solid var(--line);font:700 1.12rem var(--serif)}
.bank-pane summary.chh::-webkit-details-marker{display:none}
.bank-pane summary.chh::before{content:"▸";display:inline-block;width:1.1em;color:var(--muted);font-size:.9em}
.bank-pane details.grp[open]>summary.chh::before{content:"▾"}
.bank-pane summary.chh span{font:600 .8rem var(--sans);color:var(--muted);margin-left:8px}
.bank-pane summary.chh:focus-visible{outline:3px solid var(--accent);outline-offset:2px}
.bank-pane p.from{font-size:.82rem;color:var(--muted);margin:10px 0 0}
.bank-pane p.from a{color:var(--accent)}
.bank-empty{padding:24px;text-align:center;color:var(--muted)}
details.eq>summary .qb{flex-basis:100%;display:block}
details.eq>summary .qp,details.eq>summary .qi{display:block;margin-top:6px}
details.eq>summary .qp.sub{margin-left:1.6em}
.pts{padding:2px 14px}.pt{padding:9px 0;border-top:1px dashed var(--line)}.pt:first-child{border-top:0}
.ph{display:block;font:700 .7rem var(--sans);text-transform:uppercase;letter-spacing:.05em;color:var(--accent);margin-bottom:3px}
@media print{.bank-bar,.bank-tabs{display:none}}
"""

_cache = {}


def eqs(page):
    """Every <details class="eq"> block of a page, with nested <details> matched."""
    out, pos = [], 0
    for m in re.finditer(r'<details class="eq"[^>]*>', page):
        if m.start() < pos:
            continue
        depth, p = 1, m.end()
        for t in re.finditer(r"<details\b|</details>", page[p:]):
            depth += -1 if t.group(0) == "</details>" else 1
            if depth == 0:
                out.append(page[m.start():p + t.end()])
                pos = p + t.end()
                break
    return out


def norm(q):
    m = re.search(r"<summary>(.*?)</summary>", q, re.S)
    t = re.sub(r"<[^>]+>", " ", m.group(1) if m else q)
    return re.sub(r"\W+", " ", html.unescape(t)).lower().strip()


def tab_plan(ckey, c):
    """[(tab key, number, name, level title or None, [chapter keys])] in syllabus order."""
    tabs, index = [], {}

    def add(tkey, num, name, lv, ckeyx):
        if tkey not in index:
            index[tkey] = len(tabs)
            tabs.append([tkey, num, name, lv, []])
        tabs[index[tkey]][4].append(ckeyx)

    if c["kind"] == "chapters":
        for ch in c["chapters"]:
            add(ch["id"], ch["label"] if ch["n"] else "", ch["title"], None, ch["id"])
    elif c["kind"] == "sections":
        for sec in c["sections"]:
            num = "" if sec.get("extra") else str(sec["n"])
            for ch in sec["chapters"]:
                add(sec["id"], num, sec["title"], None, ch["id"])
    else:
        for lv in c["levels"]:
            for ch in lv["chapters"]:
                g = ch["group"] or ""
                m = re.match(r"(\d+) · (.*)", g)
                if m:
                    add(g, m.group(1), m.group(2), lv["title"], f"{lv['id']}/{ch['id']}")
                else:
                    add("exam", "", "Exam technique", "Exam preparation", f"{lv['id']}/{ch['id']}")
    return [t for t in tabs if t[0] != "exam"] + [t for t in tabs if t[0] == "exam"]


def collect(ckey, c, by_chapter, chapter_info, lesson_page):
    """Returns dict(tabs=[...], total=int) for a course; memoised."""
    if ckey in _cache:
        return _cache[ckey]
    plan = tab_plan(ckey, c)
    seen_elsewhere = set()
    out_tabs = []
    # the exam technique tab comes last in the plan, so it only keeps what no topic tab has
    for tkey, num, name, lv, keys in plan:
        seen, groups = set(), []
        for key in keys:
            info = chapter_info[(ckey, key)]
            qs = []
            for a in by_chapter.get((ckey, key), []):
                if a.get("gen"):
                    continue
                for q in eqs(lesson_page(a)):
                    k = norm(q)
                    if k in seen or (tkey == "exam" and k in seen_elsewhere):
                        continue
                    seen.add(k)
                    summ = re.search(r"<summary>(.*?)</summary>", q, re.S)
                    kind = "past" if PAST.search(summ.group(1) if summ else "") else "practice"
                    frm = f'<p class="from">From the lesson <a href="../{a["slug"]}/">{html.escape(a["title"])}</a></p>'
                    q = q[:q.rfind("</div></details>")] + frm + "</div></details>" if q.endswith("</div></details>") else q
                    q = q.replace("<details class=\"eq\"", f'<details class="eq" data-k="{kind}"', 1)
                    qs.append(q)
            if qs:
                ch = info["ch"]
                label = f"{ch['label']} " if ch.get("n") else ""
                groups.append((label + ch["title"], qs))
        if tkey != "exam":
            seen_elsewhere |= seen
        out_tabs.append(dict(key=tkey, num=num, name=name, lv=lv, groups=groups, n=sum(len(g[1]) for g in groups)))
    out_tabs = [t for t in plan_order(plan, out_tabs) if t["n"]]
    res = dict(tabs=out_tabs, total=sum(t["n"] for t in out_tabs),
               past=sum(q.count('data-k="past"') for t in out_tabs for g in t["groups"] for q in g[1]))
    _cache[ckey] = res
    return res


def plan_order(plan, tabs):
    by = {t["key"]: t for t in tabs}
    return [by[p[0]] for p in plan]


def esc_script(s):
    s = re.sub(r"<!--.*?-->", "", s, flags=re.S)
    assert "<script" not in s.lower() and "</script" not in s.lower()
    return s


def page(ckey, title, data):
    css = (KIT / "lib.css").read_text()
    try:
        import sys
        sys.path.insert(0, str(KIT))
        from qparts import CSS as QCSS
        css += QCSS
    except Exception:
        pass
    css += EXTRA_CSS
    tabs = data["tabs"]
    btns, last_lv = [], object()
    for t in tabs:
        if t["lv"] != last_lv:
            last_lv = t["lv"]
            if t["lv"]:
                btns.append(f'<span class="lv">{html.escape(t["lv"])}</span>')
        label = (f'{t["num"]} · ' if t["num"] else "") + t["name"]
        btns.append(f'<button type="button" role="tab" data-tab="{html.escape(t["key"], quote=True)}" aria-selected="false">'
                    f'{html.escape(label)}<span class="n">{t["n"]}</span></button>')
    panes = []
    for t in tabs:
        body = []
        for gtitle, qs in t["groups"]:
            body.append(f'<details class="grp"><summary class="chh">{html.escape(gtitle)}<span data-n="{len(qs)}">{len(qs)} question{"s" if len(qs) != 1 else ""}</span></summary>' + "".join(qs) + '</details>')
        panes.append(f'<script type="text/x-bank" data-pane="{html.escape(t["key"], quote=True)}">{esc_script("".join(body))}</script>')
    meta = {t["key"]: ((f'{t["num"]} · ' if t["num"] else "") + t["name"], t["n"]) for t in tabs}
    js = """
(function(){
var tabs=[].slice.call(document.querySelectorAll('.bank-tabs button')),meta=%s,pane=document.getElementById('pane'),
q=document.getElementById('q'),kind=document.getElementById('kind'),cnt=document.getElementById('cnt'),cur=null;
function show(key,keep){
  cur=key;tabs.forEach(function(b){b.setAttribute('aria-selected',b.dataset.tab===key?'true':'false')});
  var s=document.querySelector('script[data-pane="'+CSS.escape(key)+'"]');
  pane.innerHTML='<h2 class="top">'+meta[key][0].replace(/&/g,'&amp;').replace(/</g,'&lt;')+'</h2>'+(s?s.textContent:'');
  try{history.replaceState(null,'','#'+encodeURIComponent(key))}catch(e){}
  filter();if(!keep)scrollTo(0,0);
}
function filter(){
  var t=q.value.trim().toLowerCase(),k=kind.value,shown=0,all=pane.querySelectorAll('details.eq');
  all.forEach(function(d){var ok=(!k||d.dataset.k===k)&&(!t||d.textContent.toLowerCase().indexOf(t)>-1);d.hidden=!ok;if(ok)shown++});
  var on=!!(t||k);
  pane.querySelectorAll('details.grp').forEach(function(g){var n=g.querySelectorAll('details.eq:not([hidden])').length,tot=+g.querySelector('summary span').dataset.n,sp=g.querySelector('summary span');
    g.hidden=!n;sp.textContent=(on?n+' of '+tot:tot)+' question'+(tot!==1?'s':'');
    if(on){g.open=true}else if(g.dataset.f){g.open=false}g.dataset.f=on?'1':''});
  cnt.textContent=(t||k)?shown+' of '+all.length+' shown':all.length+' questions';
  var e=pane.querySelector('.bank-empty');if(e)e.remove();
  if(!shown){var p=document.createElement('p');p.className='bank-empty';p.textContent='No questions match.';pane.appendChild(p)}
}
tabs.forEach(function(b){b.addEventListener('click',function(){show(b.dataset.tab)})});
q.addEventListener('input',filter);kind.addEventListener('change',filter);
var h=decodeURIComponent(location.hash.slice(1));
show(meta[h]?h:tabs[0].dataset.tab,true);
})();
""" % json.dumps(meta, ensure_ascii=False)
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)}</title>
<style>{css}</style></head>
<body><div class="wrap">
<header class="top"><p class="eyebrow">Exam preparation</p><h1>{html.escape(title)}</h1>
<p class="lead">{data["total"]:,} exam-style questions from the lessons, grouped by topic. Open a question, plan your answer, then read the mark scheme points. Questions marked "Based on" name the past paper they came from; the rest are practice questions written for this site. A question that fits more than one topic appears under each.</p></header>
<div class="bank-tabs" role="tablist">{"".join(btns)}</div>
<div class="bank-bar"><input id="q" type="search" placeholder="Search these questions" aria-label="Search these questions"><select id="kind" aria-label="Question type"><option value="">All questions</option><option value="past">Past paper based</option><option value="practice">Practice questions</option></select><span class="cnt" id="cnt"></span></div>
<div id="pane" class="bank-pane" role="tabpanel"></div>
</div>
{"".join(panes)}
<script>{js}</script>
</body></html>
"""
