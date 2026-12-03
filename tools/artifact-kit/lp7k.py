"""Shared pieces for the three IGCSE CS Chapter 7 loop resource pages (lp7a FOR, lp7b WHILE, lp7c REPEAT).
Builds on p814k (styles, exam helpers, trace engine) and adds a flowchart animation, gap-fill, trace-table and
structure-recall widgets."""
import json
from p814k import *  # noqa: F401,F403  (STYLES, eq, mk, ac, qc, rw, tips, table, R, SHARED_JS, CMD_WORDS)
from p814k import D, STYLES, CMD_WORDS, SHARED_JS

CSS = r'''
.anat{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:14px;align-items:start;margin:12px 0}
@media (max-width:700px){.anat{grid-template-columns:1fr}}
.anat pre{margin:0;padding:14px 16px;font:600 1.05rem/1.9 var(--mono);background:var(--surface);border:1px solid var(--line);border-radius:12px;white-space:pre;overflow-x:auto}
.anat ol{margin:0;padding-left:0;list-style:none}
.anat li{display:flex;gap:10px;align-items:flex-start;margin-bottom:8px}
.anat li b.n{flex:none;width:24px;height:24px;border-radius:50%;display:grid;place-items:center;font:700 .78rem var(--sans);color:#fff}
.a1{color:#2b6cb0}.a2{color:#b7791f}.a3{color:#2f855a}.a4{color:#c53030}.a5{color:#6b46c1}
b.n.a1{background:#2b6cb0}b.n.a2{background:#b7791f}b.n.a3{background:#2f855a}b.n.a4{background:#c53030}b.n.a5{background:#6b46c1}
@media (prefers-color-scheme:dark){.a1{color:#90cdf4}.a2{color:#f6e05e}.a3{color:#9ae6b4}.a4{color:#feb2b2}.a5{color:#d6bcfa}}
.gp,.tt,.rc{margin-bottom:14px}
.gp pre.cp{background:var(--surface);border:1px solid var(--line);border-radius:10px;padding:10px 0}
.gp pre.cp .ln{line-height:2.1}
.gp input,.tt input{font:600 .85rem var(--mono);padding:2px 5px;border:1.5px dashed var(--accent);border-radius:5px;background:var(--bg);color:var(--ink)}
.gp input.ok,.tt input.ok{border:1.5px solid var(--good);color:var(--good)}
.gp input.no,.tt input.no{border:1.5px solid var(--bad);color:var(--bad)}
.gp .msg,.tt .msg{font-weight:600;margin-top:6px;min-height:1.4em}
.tt table{border-collapse:collapse;margin:8px 0}
.tt th,.tt td{border:1px solid var(--line);padding:4px 6px;text-align:center;font:600 .85rem var(--mono)}
.tt th{background:var(--soft);font-family:var(--sans)}
.tt td.given{color:var(--muted)}
.tt input{width:4.6em;text-align:center}
.rc .lv{display:flex;gap:6px;flex-wrap:wrap;margin:6px 0 10px}
.rc .lv button[aria-pressed=true]{background:var(--accent);color:var(--accent-ink);border-color:var(--accent)}
.rc textarea{width:100%;min-height:150px;font:600 .95rem/1.6 var(--mono);padding:10px;border-radius:10px;border:1px solid var(--line);background:var(--surface);color:var(--ink);box-sizing:border-box}
.cq{display:block;white-space:pre;font:600 .85rem/1.5 var(--mono);background:var(--soft);border:1px solid var(--line);border-radius:8px;padding:8px 10px;margin:6px 0;overflow-x:auto}
.why2{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:12px;margin:10px 0}
.why2 .card h4{margin:0 0 6px}
.log{font:600 .9rem/1.6 var(--mono);background:var(--soft);border:1px solid var(--line);border-radius:10px;padding:10px 12px;min-height:60px;max-height:260px;overflow:auto}
.log .bad{color:var(--bad)}.log .good{color:var(--good)}.log .dim{color:var(--muted)}
.chips{display:flex;flex-wrap:wrap;gap:6px;margin:8px 0;min-height:34px}
.chips span{font:700 .95rem var(--mono);padding:4px 10px;border-radius:8px;background:var(--accent-soft);border:1px solid var(--accent)}
.inrow{display:flex;gap:8px;flex-wrap:wrap;align-items:center;margin:8px 0}
.inrow input,.inrow select{font:600 .95rem var(--mono);padding:6px 8px;border-radius:8px;border:1px solid var(--line);background:var(--surface);color:var(--ink)}
'''

JS = SHARED_JS + r'''
/* ---------- flowchart animation ---------- */
/* chart: {nodes:[{id,k:'term'|'proc'|'io'|'dec',x,y,w,h,t}], lines:[[x1,y1,x2,y2,arrowDir?]], labels:[[x,y,text]]}
   frame: {cap, ps, py, n (active node id), vars [[k,v]], hl, out, cond [text, bool], pass} */
function fcSvg(c, f) {
  let s = "";
  const arr = (x, y, d) => { const a = 7, p = { r: [[x, y], [x - a * 1.5, y - a], [x - a * 1.5, y + a]], l: [[x, y], [x + a * 1.5, y - a], [x + a * 1.5, y + a]], u: [[x, y], [x - a, y + a * 1.5], [x + a, y + a * 1.5]], d: [[x, y], [x - a, y - a * 1.5], [x + a, y - a * 1.5]] }[d]; return `<polygon points="${p.map((q) => q.join(",")).join(" ")}" style="fill:var(--muted)"/>`; };
  c.lines.forEach((l) => { s += SV.line(l[0], l[1], l[2], l[3], "", { style: "stroke:var(--muted);stroke-width:2" }); if (l[4]) s += arr(l[2], l[3], l[4]); });
  c.nodes.forEach((n) => {
    const on = n.id === f.n, st = `fill:${on ? "var(--accent-soft)" : "var(--surface)"};stroke:${on ? ACC : MUT};stroke-width:${on ? 4 : 2}`;
    const x0 = n.x - n.w / 2, y0 = n.y - n.h / 2;
    if (n.k === "dec") s += `<polygon points="${n.x},${y0} ${x0 + n.w},${n.y} ${n.x},${y0 + n.h} ${x0},${n.y}" style="${st}"/>`;
    else if (n.k === "io") s += `<polygon points="${x0 + 12},${y0} ${x0 + n.w},${y0} ${x0 + n.w - 12},${y0 + n.h} ${x0},${y0 + n.h}" style="${st}"/>`;
    else s += SV.rect(x0, y0, n.w, n.h, "", { rx: n.k === "term" ? n.h / 2 : 6, style: st });
    s += SV.text(n.x, n.y + 5, esc(n.t), "lbl bd", { "text-anchor": "middle", style: "font-size:13px;font-family:var(--mono)" });
  });
  (c.labels || []).forEach((l) => (s += SV.text(l[0], l[1], l[2], "sm bd", { "text-anchor": "middle" })));
  // right-hand panel: pass, variables, condition, output
  const X = 432, W = 272;
  s += SV.text(X, 28, f.pass ? "Pass " + f.pass : "Before the loop", "lbl bd t1", { "text-anchor": "start" });
  const vs = f.vars || [], m = vs.length;
  if (m) {
    const g = 10, w = Math.floor((W - (m - 1) * g) / m);
    vs.forEach(([k, v], i) => {
      const x = X + i * (w + g), hi = (f.hl || []).includes(k), t = String(fv(v));
      s += SV.rect(x, 44, w, 64, "", { rx: 10, style: `fill:var(--surface);stroke:${hi ? ACC : MUT};stroke-width:${hi ? 4 : 2}` });
      s += SV.text(x + w / 2, 64, k, "sm", { "text-anchor": "middle" });
      s += SV.text(x + w / 2, 94, t, "lbl bd", { "text-anchor": "middle", style: `font-size:${t.length > 8 ? 13 : 19}px;font-family:var(--mono)` });
    });
  }
  if (f.cond) {
    s += SV.rect(X, 126, W, 58, "", { rx: 10, style: `fill:var(--soft);stroke:${f.cond[1] ? GOOD : BAD};stroke-width:2` });
    s += SV.text(X + W / 2, 148, f.cond[0], "lbl bd", { "text-anchor": "middle", style: "font-family:var(--mono);font-size:14px" });
    s += SV.text(X + W / 2, 172, f.cond[1] ? "TRUE" : "FALSE", "lbl bd " + (f.cond[1] ? "t3" : "t2"), { "text-anchor": "middle" });
  } else if (f.note) s += SV.text(X + W / 2, 160, f.note, "lbl bd " + (f.nc || "t1"), { "text-anchor": "middle" });
  let ot = (f.out || []).join("  "); if (ot.length > 26) ot = "…" + ot.slice(-25);
  s += SV.rect(X, 204, W, 64, "", { rx: 10, style: "fill:var(--soft);stroke:var(--line);stroke-width:2" });
  s += SV.text(X + 12, 224, "Output", "sm", { "text-anchor": "start" });
  s += SV.text(X + 12, 252, esc(ot), "lbl bd", { "text-anchor": "start", style: "font-family:var(--mono);font-size:15px" });
  if (f.inp) {
    const t = f.inp.length ? "Still to type: " + f.inp.map(fv).join("  ") : "Nothing left to type";
    s += SV.rect(X, 286, W, 40, "", { rx: 10, style: "fill:var(--surface);stroke:var(--line);stroke-width:2" });
    s += SV.text(X + W / 2, 311, esc(t), "sm bd", { "text-anchor": "middle", style: "font-family:var(--mono)" });
  }
  return s;
}
function flow(el, o) {
  Lib.algo(el, { w: 720, h: 400, label: o.label, pseudo: o.pseudo, py: o.py, dwell: o.dwell || 2200, frames: o.frames.map((f) => ({ cap: f.cap, ps: f.ps, py: f.py, svg: fcSvg(o.chart, f) })) });
}

/* ---------- gap fill: lines with [[answer|alternative]] gaps ---------- */
const norm = (s) => String(s).replace(/<-/g, "←").replace(/[“”]/g, '"').replace(/\s+/g, " ").trim().toUpperCase();
function gaps(el, o) {
  el.classList.add("gp");
  const ans = [];
  const body = o.lines.map((l) => l.split(/(\[\[.+?\]\])/).map((p) => {
    const m = p.match(/^\[\[(.+)\]\]$/); if (!m) return esc(p);
    const alts = m[1].split("|"); ans.push(alts); const w = Math.max(...alts.map((a) => a.length));
    return `<input data-k="${ans.length - 1}" size="${Math.max(2, w + 1)}" autocomplete="off" autocapitalize="off" spellcheck="false" aria-label="Gap ${ans.length}">`;
  }).join("")).map((l) => `<span class="ln">${l || " "}</span>`).join("");
  el.innerHTML = `${o.prompt ? `<p>${o.prompt}</p>` : ""}<pre class="cp">${body}</pre><div class="row"><button class="b pri" data-a="c">Check</button><button class="b" data-a="s">Show answers</button><button class="b" data-a="r">Clear</button></div><div class="msg" aria-live="polite"></div>`;
  const ins = $$("input", el), msg = $(".msg", el);
  $("[data-a=c]", el).onclick = () => { let ok = 0; ins.forEach((i) => { const g = ans[+i.dataset.k].some((a) => norm(a) === norm(i.value)); i.classList.toggle("ok", g); i.classList.toggle("no", !g); if (g) ok++; });
    msg.textContent = ok === ins.length ? "All correct. " + (o.done || "") : `${ok} of ${ins.length} correct. Fix the red ones.`; };
  $("[data-a=s]", el).onclick = () => { ins.forEach((i) => { i.value = ans[+i.dataset.k][0]; i.classList.remove("no"); i.classList.add("ok"); }); msg.textContent = o.done || ""; };
  $("[data-a=r]", el).onclick = () => { ins.forEach((i) => { i.value = ""; i.classList.remove("ok", "no"); }); msg.textContent = ""; };
}

/* ---------- trace table: cells "=x" are given, "" stays empty, anything else is typed ---------- */
function ttab(el, o) {
  el.classList.add("tt");
  const nq = (s) => norm(s).replace(/^"(.*)"$/, "$1");
  el.innerHTML = `${o.prompt ? `<p>${o.prompt}</p>` : ""}${o.code ? `<pre class="cp" style="background:var(--surface);border:1px solid var(--line);border-radius:10px">${o.code.map((l) => `<span class="ln">${esc(l) || " "}</span>`).join("")}</pre>` : ""}
    <div class="tw"><table><tr>${o.cols.map((c) => `<th>${c}</th>`).join("")}</tr>${o.rows.map((r) => `<tr>${r.map((c) => c === "" ? `<td></td>` : c[0] === "=" ? `<td class="given">${esc(c.slice(1))}</td>` : `<td><input data-a="${esc(c)}" autocomplete="off" autocapitalize="off" spellcheck="false" aria-label="cell"></td>`).join("")}</tr>`).join("")}</table></div>
    <div class="row"><button class="b pri" data-a="c">Check</button><button class="b" data-a="s">Show answers</button><button class="b" data-a="r">Clear</button></div><div class="msg" aria-live="polite"></div>`;
  const ins = $$("input", el), msg = $(".msg", el);
  $("[data-a=c]", el).onclick = () => { let ok = 0; ins.forEach((i) => { const g = i.dataset.a.split("|").some((a) => nq(a) === nq(i.value)); i.classList.toggle("ok", g); i.classList.toggle("no", !g); if (g) ok++; });
    msg.textContent = ok === ins.length ? "All correct. " + (o.done || "") : `${ok} of ${ins.length} cells correct. Leave a cell empty only when nothing changes on that row.`; };
  $("[data-a=s]", el).onclick = () => { ins.forEach((i) => { i.value = i.dataset.a.split("|")[0]; i.classList.remove("no"); i.classList.add("ok"); }); msg.textContent = o.done || ""; };
  $("[data-a=r]", el).onclick = () => { ins.forEach((i) => { i.value = ""; i.classList.remove("ok", "no"); }); msg.textContent = ""; };
}

/* ---------- structure recall: [[n:word]] is blanked from level n up; the last level is a blank page ---------- */
function recall(el, o) {
  el.classList.add("rc");
  const names = o.levels || ["Level 1: keywords", "Level 2: more gone", "Level 3: nearly all", "Blank page"];
  el.innerHTML = `${o.prompt ? `<p>${o.prompt}</p>` : ""}<div class="lv">${names.map((n, i) => `<button class="b" data-l="${i + 1}" aria-pressed="false">${n}</button>`).join("")}</div><div class="stage"></div>`;
  const stage = $(".stage", el), bs = $$("[data-l]", el);
  const show = (L) => {
    bs.forEach((b) => b.setAttribute("aria-pressed", +b.dataset.l === L));
    if (L === names.length) {
      stage.innerHTML = `<p>Write the whole structure from memory, then compare.</p><textarea spellcheck="false" aria-label="Write the structure"></textarea><div class="row"><button class="b pri" data-a="m">Compare with the model</button></div><pre class="cp" hidden style="background:var(--surface);border:1px solid var(--line);border-radius:10px;margin-top:8px">${o.lines.map((l) => `<span class="ln">${esc(l.replace(/\[\[\d:(.+?)\]\]/g, "$1")) || " "}</span>`).join("")}</pre>`;
      $("[data-a=m]", stage).onclick = () => ($("pre", stage).hidden = false);
      return;
    }
    gaps(stage, { lines: o.lines.map((l) => l.replace(/\[\[(\d):(.+?)\]\]/g, (m, n, w) => (+n <= L ? `[[${w}]]` : w))), done: L < names.length - 1 ? "Now try the next level." : "Now try the blank page." });
  };
  bs.forEach((b) => (b.onclick = () => show(+b.dataset.l))); show(1);
}
'''


def page7(name, title, lead, big, sections):
    """sections: dict of tab id -> HTML. Tab order is fixed below."""
    tabs = [("learn", "Learn"), ("memorise", "Memorise"), ("watch", "Watch"), ("explore", "Explore"), ("practise", "Practise"),
            ("real", "Why use it?"), ("exam", "Exam questions"), ("tips", "Tips &amp; keywords")]
    nav = "".join(f'  <button role="tab" data-p="{k}">{t}</button>\n' for k, t in tabs)
    panels = ""
    for i, (k, _) in enumerate(tabs):
        inner = sections[k]
        if k == "learn":
            inner = f'  <div class="card big">\n    <h3>The big idea</h3>\n    <p>{big}</p>\n  </div>\n' + inner
        if k == "exam":
            inner = ('  <h2>Exam-style questions</h2>\n  <p>Written for this page in the style of Paper 2. Open each one for a reminder, a model answer and the common mistake. '
                     'Each underlined phrase earns one mark; the number shows which mark point it is.</p>\n' + inner)
        if k == "tips":
            inner += CMD_WORDS + '  <h2>Keyword flashcards</h2>\n  <div id="fc1"></div>\n'
        panels += f'<section id="{k}" role="tabpanel"{" hidden" if i else ""}>\n{inner}</section>\n\n'
    body = STYLES + f'''<div class="wrap">
<header class="top">
  <div class="eyebrow">IGCSE Computer Science · 0478 · Chapter 7 · Pseudocode loops</div>
  <h1>{title}</h1>
  <p class="lead">{lead}</p>
</header>

<nav class="tablist" role="tablist" aria-label="Sections">
{nav}</nav>

{panels}</div>
'''
    (D / f"{name}.body.html").write_text(body)
    (D / f"{name}.css").write_text(CSS)


def write_js7(name, parts):
    (D / f"{name}.js").write_text(JS + "\n".join(parts) + "\n")


class FR:
    """Flowchart frame recorder: values come from real Python execution."""

    def __init__(s, names):
        s.v = {k: None for k in names}
        s.out, s.fr, s.p = [], [], 0

    def f(s, n, cap, ps, py, hl=(), **kw):
        d = dict(n=n, cap=cap, ps=ps, py=py, vars=[[k, v] for k, v in s.v.items()], hl=list(hl), out=list(s.out), **({"pass": s.p} if s.p else {}))
        d.update(kw)
        s.fr.append(d)

    def js(s):
        return json.dumps(s.fr, ensure_ascii=False)


def anat(lines_html, legend):
    """Annotated structure: lines_html is the pre content with coloured spans; legend is [(cls, title, text)]."""
    lg = "".join(f'<li><b class="n {c}">{i + 1}</b><div><b class="{c}">{t}</b> {x}</div></li>' for i, (c, t, x) in enumerate(legend))
    return f'  <div class="anat"><pre>{lines_html}</pre><ol>{lg}</ol></div>\n'


def _n(i, k, y, t, w=190, h=40, x=190):
    return {"id": i, "k": k, "x": x, "y": y, "w": w, "h": h, "t": t}


def chart_pre(init, cond, body, upd, exit_, dw=190, loop="ENDWHILE"):
    """Pre-condition loop (WHILE / FOR): init, test, body, update, back to the test. Each node arg is (kind, text)."""
    L, R = 190 - dw / 2, 190 + dw / 2
    ex = R + 40
    return {"nodes": [_n("a", init[0], 30, init[1], 180), _n("d", "dec", 125, cond, dw, 74), _n("b", body[0], 222, body[1]),
                      _n("u", upd[0], 292, upd[1]), _n("e", exit_[0], 368, exit_[1], 160, 38, ex)],
            "lines": [[190, 50, 190, 88, "d"], [190, 162, 190, 202, "d"], [190, 242, 190, 272, "d"],
                      [95, 292, 40, 292], [40, 292, 40, 125], [40, 125, L, 125, "r"], [R, 125, ex, 125], [ex, 125, ex, 349, "d"]],
            "labels": [[214, 186, "Yes"], [R + 22, 115, "No"], [64, 330, loop]]}


def chart_post(init, b1, b2, cond, exit_, dw=200):
    """Post-condition loop (REPEAT): init, body, test at the bottom, back to the top of the body."""
    L = 190 - dw / 2
    return {"nodes": [_n("a", init[0], 30, init[1], 180), _n("b", b1[0], 105, b1[1]), _n("c", b2[0], 175, b2[1]),
                      _n("d", "dec", 262, cond, dw, 74), _n("e", exit_[0], 366, exit_[1], 180, 36)],
            "lines": [[190, 50, 190, 85, "d"], [190, 125, 190, 155, "d"], [190, 195, 190, 225, "d"], [190, 299, 190, 348, "d"],
                      [L, 262, 40, 262], [40, 262, 40, 105], [40, 105, 95, 105, "r"]],
            "labels": [[214, 326, "Yes"], [64, 252, "No"], [64, 95, "back"]]}


def J(x):
    return json.dumps(x, ensure_ascii=False)
