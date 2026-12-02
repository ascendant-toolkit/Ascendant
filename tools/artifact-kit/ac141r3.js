const op = (v) => ({ opacity: Math.max(0, Math.min(1, v)) });
const halo = { style: "paint-order:stroke;stroke:var(--surface);stroke-width:5px" };
const arrow = (x1, y1, x2, y2, dir, cls, v) => `<g style="opacity:${Math.max(0, Math.min(1, v))}">${SV.line(x1, y1, x2, y2, cls, { "stroke-width": 2.5 })}${SV.arrowHead(x2, y2, dir, cls === "c2" ? "dot2" : cls === "c3" ? "dot3" : cls === "c4" ? "dot4" : "dot1")}</g>`;
const axes = (x0, y0, x1, y1, xl, yl) => SV.line(x0, y0, x1, y0) + SV.line(x0, y0, x0, y1) + SV.text(x1, y0 + 26, xl, "sm", { "text-anchor": "end" }) + SV.text(x0 + 6, y1 - 6, yl, "sm");
const tag = (x, y, t, c, v = 1, a = "start") => SV.text(x, y, t, "lbl bd " + c, { "text-anchor": a, ...halo, ...op(v) });
/* click a button, show its row of results */
function btnTable(btnId, outId, rows, heads) {
  const box = $("#" + btnId), out = $("#" + outId); if (!box || !out) return;
  box.innerHTML = rows.map((r, i) => `<button class="b" data-i="${i}">${r[0]}</button>`).join("");
  const show = (i) => { const r = rows[i]; $$("button", box).forEach((b, k) => b.classList.toggle("pri", k === i)); out.innerHTML = `<div class="tw"><table class="t"><tr>${heads.map((h) => `<th>${h}</th>`).join("")}</tr><tr>${r.map((c, k) => `<td>${k ? c : "<b>" + c + "</b>"}</td>`).join("")}</tr></table></div>`; };
  $$("button", box).forEach((b) => (b.onclick = () => show(+b.dataset.i))); show(0);
}

const bin = (n, w = 8) => n.toString(2).padStart(w, "0");
const hx = (n, w = 2) => n.toString(16).toUpperCase().padStart(w, "0");
const grp4 = (s) => s.replace(/(.{4})(?=.)/g, "$1 ");
const clamp01 = (v) => Math.max(0, Math.min(1, v));
/* row of boxes: items [{t, c, v}] t text, c fill class, v opacity */
function boxRow(items, x0, y, w = 64, h = 52, gap = 10, o = {}) {
  let s = "";
  items.forEach((it, i) => {
    const x = x0 + i * (w + gap), v = it.v === undefined ? 1 : it.v;
    if (v <= 0) return;
    s += SV.rect(x, y, w, h, it.c || "f3", { rx: 8, ...op(v * (it.c ? 0.55 : 0.18)) }) + SV.rect(x, y, w, h, "ax", { rx: 8, fill: "none", ...op(v) });
    s += SV.text(x + w / 2, y + h / 2 + 8, it.t, "lbl bd", { "text-anchor": "middle", style: "font-size:" + (o.fs || 22) + "px;font-family:var(--mono)", ...op(v) });
    if (it.top !== undefined) s += SV.text(x + w / 2, y - 8, it.top, "sm", { "text-anchor": "middle", ...op(v) });
    if (it.bot !== undefined) s += SV.text(x + w / 2, y + h + 18, it.bot, "sm", { "text-anchor": "middle", ...op(v) });
  });
  return s;
}

/* memory cell: address on the left, value in the box */
function memCell(x, y, addr, val, cls = "f3", v = 1, w = 150, h = 40) {
  return SV.rect(x, y, w, h, cls, { rx: 6, ...op(v * 0.55) }) + SV.rect(x, y, w, h, "ax", { rx: 6, fill: "none", ...op(v) }) +
    SV.text(x + 10, y + h / 2 + 6, String(addr), "sm", { style: "font-family:var(--mono)", ...op(v) }) +
    SV.text(x + w - 12, y + h / 2 + 7, String(val), "lbl bd", { "text-anchor": "end", style: "font-family:var(--mono);font-size:17px", ...op(v) });
}
function regBox(x, y, name, val, cls = "f2", v = 1, w = 120, h = 46) {
  return SV.rect(x, y, w, h, cls, { rx: 8, ...op(v * 0.55) }) + SV.rect(x, y, w, h, "ax", { rx: 8, fill: "none", ...op(v) }) +
    SV.text(x + 10, y - 7, name, "sm", op(v)) + SV.text(x + w / 2, y + h / 2 + 7, String(val), "lbl bd", { "text-anchor": "middle", style: "font-family:var(--mono);font-size:19px", ...op(v) });
}
/* a list of code lines; hl is the highlighted index (or -1) */
function codeList(x, y, lines, hl, v = 1, lh = 30, w = 230) {
  return lines.map((l, i) => SV.rect(x, y + i * lh, w, lh - 4, i === hl ? "cell-warn" : "cell", { rx: 4, ...op(v) }) + SV.text(x + 10, y + i * lh + 18, l, "lbl", { style: "font-family:var(--mono);font-size:14px;white-space:pre", ...op(v) })).join("");
}

/* Stepper A: server against swarm */
(function () {
  const draw = (s) => {
    const k = Math.round(s.i); let o = "";
    o += SV.text(190, 16, "One server", "lbl bd", { "text-anchor": "middle", style: "font-size:14px" }) + SV.text(570, 16, "BitTorrent swarm", "lbl bd", { "text-anchor": "middle", style: "font-size:14px" });
    o += SV.line(380, 8, 380, 232, "gr");
    const cx = [50, 140, 240, 330];
    o += SV.rect(130, 30, 120, 44, k >= 1 ? "cell-no" : "f3", { rx: 8 }) + SV.text(190, 57, "Server", "lbl bd", { "text-anchor": "middle" });
    cx.forEach((x, i) => { o += SV.rect(x - 28, 160, 66, 36, "cell", { rx: 8 }) + SV.text(x + 5, 183, "User " + "ABCD"[i], "lbl", { "text-anchor": "middle", style: "font-size:13px" }); if (k >= 1) o += SV.line(190, 74, x + 5, 160, "c2", { "stroke-width": 3, opacity: 0.8 }); });
    if (k >= 1) o += SV.text(190, 222, "the server sends 4 full copies", "lbl bd t2", { "text-anchor": "middle", style: "font-size:13px" });
    const px = [440, 520, 600, 680];
    o += SV.rect(530, 30, 80, 44, "f3", { rx: 8 }) + SV.text(570, 57, "Seed", "lbl bd", { "text-anchor": "middle" });
    px.forEach((x, i) => { o += SV.rect(x - 30, 160, 66, 36, k >= 2 ? "f3" : "cell", { rx: 8 }) + SV.text(x + 3, 183, "Peer " + "ABCD"[i], "lbl", { "text-anchor": "middle", style: "font-size:13px" }); if (k >= 1) o += SV.line(570, 74, x + 3, 160, "c3", { "stroke-width": 1.5, opacity: 0.6 }); });
    if (k >= 2) { for (let i = 0; i < 3; i++) o += arrow(px[i] + 38, 172, px[i + 1] - 32, 172, "r", "c3", 1) + arrow(px[i + 1] - 32, 186, px[i] + 38, 186, "l", "c3", 1); o += SV.text(570, 222, "peers send each other pieces", "lbl bd t3", { "text-anchor": "middle", style: "font-size:13px" }); }
    return o;
  };
  Lib.stepper($("#stA"), { w: 760, h: 240, label: "A server against a swarm", base: { i: 0 }, draw, tween: 250, dwell: 3200, steps: [
    { cap: "Four users want the same large file. On the left it is on one <b>server</b>; on the right one <b>seed</b> has it.", s: { i: 0 } },
    { cap: "With a server, every user downloads a <b>full copy from the same place</b>. The server has to upload the file four times, so each user gets a share of its bandwidth. With a seed, each peer receives only <b>some pieces</b> from it.", s: { i: 1 } },
    { cap: "In the swarm, peers pass the pieces they already have to each other. The seed uploads each piece roughly <b>once</b>, and <b>every downloader is also an uploader</b>. Adding more users adds more sources.", s: { i: 2 } }] });
})();

/* Stepper B: a download */
(function () {
  const box = (x, y, w, h, t, on, cls) => SV.rect(x, y, w, h, on ? cls : "cell", { rx: 8, ...op(on ? 1 : 0.55) }) + SV.text(x + w / 2, y + h / 2 + 5, t, "lbl bd", { "text-anchor": "middle", style: "font-size:13px", ...op(on ? 1 : 0.7) });
  const draw = (s) => {
    const k = Math.round(s.i); let o = "";
    o += box(20, 110, 120, 50, "New peer E", true, "f1");
    o += box(300, 14, 150, 50, "Tracker", k >= 2, "f4");
    o += box(540, 14, 110, 44, "Seed A", true, "f3") + box(540, 80, 110, 44, "Peer B", k >= 3, "f3") + box(540, 146, 110, 44, "Peer C", k >= 3, "f3");
    o += SV.rect(660, 22, 94, 28, k < 1 ? "cell-warn" : "cell", { rx: 5, ...op(k < 1 ? 1 : 0.5) }) + SV.text(707, 41, "torrent file", "lbl", { "text-anchor": "middle", style: "font-size:12px" });
    if (k >= 1) o += SV.rect(20, 170, 104, 28, "cell-warn", { rx: 5 }) + SV.text(72, 189, "torrent file", "lbl", { "text-anchor": "middle", style: "font-size:12px" });
    if (k === 2) o += arrow(140, 118, 296, 50, "r", "c1", 1) + SV.text(210, 70, "who has this file?", "sm", { "text-anchor": "middle" });
    if (k === 3) o += arrow(296, 44, 144, 112, "l", "c3", 1) + SV.text(180, 60, "peers: A, B, C", "sm", { "text-anchor": "middle" });
    if (k >= 4) { o += arrow(536, 36, 144, 120, "l", "c3", k === 4 ? 1 : 0.35) + arrow(536, 102, 144, 135, "l", "c3", k === 4 ? 1 : 0.35) + arrow(536, 168, 144, 150, "l", "c3", k === 4 ? 1 : 0.35); o += SV.text(350, 112, "piece 1", "lbl bd t3", { style: "font-size:12px", ...halo }) + SV.text(350, 146, "piece 3", "lbl bd t3", { style: "font-size:12px", ...halo }) + SV.text(350, 180, "piece 2", "lbl bd t3", { style: "font-size:12px", ...halo }); }
    if (k >= 5) o += SV.text(80, 100, k === 5 ? "hash check: OK" : "all pieces: seed", "lbl bd t3", { "text-anchor": "middle", style: "font-size:13px" });
    return o;
  };
  Lib.stepper($("#stB"), { w: 760, h: 240, label: "A BitTorrent download", base: { i: 0 }, draw, tween: 250, dwell: 3400, steps: [
    { cap: "Seed A has the whole file. It has made a <b>torrent file</b>: the file's details, a hash for every piece, and the tracker's address.", s: { i: 0 } },
    { cap: "New peer E gets the torrent file, for example from a website. The website holds only this small file.", s: { i: 1 } },
    { cap: "E's BitTorrent program contacts the <b>tracker</b> named in the torrent file.", s: { i: 2 } },
    { cap: "The tracker replies with a list of the <b>peers in the swarm</b>. It holds only data about peers, never the file.", s: { i: 3 } },
    { cap: "E asks <b>several peers for different pieces at the same time</b>. Peers B and C have only some pieces, and that is enough.", s: { i: 4 } },
    { cap: "E checks each piece against its hash and keeps the good ones. Each verified piece can be shared at once.", s: { i: 5 } },
    { cap: "E has every piece. If it stays connected and keeps sharing, it is now a <b>seed</b>.", s: { i: 6 } }] });
})();

/* Stepper C: hash check */
(function () {
  const draw = (s) => {
    const k = Math.round(s.i); let o = "";
    for (let p = 0; p < 4; p++) {
      const bad = p === 2 && k < 3, got = p < 2 || k >= 1, x = 40 + p * 180;
      const cls = !got ? "cell" : bad ? (k >= 2 ? "cell-no" : "cell-warn") : "cell-ok";
      o += SV.rect(x, 40, 150, 60, cls, { rx: 8 }) + SV.text(x + 75, 66, "Piece " + (p + 1), "lbl bd", { "text-anchor": "middle" });
      o += SV.text(x + 75, 88, !got ? "waiting" : bad ? (k >= 2 ? "hash differs: rejected" : "arrived: checking") : "hash matches", "sm", { "text-anchor": "middle", style: "font-size:12px" });
    }
    if (k >= 2 && k < 3) o += SV.text(380, 150, "Piece 3 does not match its hash in the torrent file: discard it and ask another peer.", "lbl bd t2", { "text-anchor": "middle", style: "font-size:14px" });
    if (k >= 3) o += SV.text(380, 150, "Re-sent piece 3 matches: the finished file is correct.", "lbl bd t3", { "text-anchor": "middle", style: "font-size:14px" });
    return o;
  };
  Lib.stepper($("#stC"), { w: 760, h: 190, label: "Checking pieces against hashes", base: { i: 0 }, draw, tween: 250, dwell: 3200, steps: [
    { cap: "Pieces 1 and 2 have arrived and each matches the hash stored in the torrent file.", s: { i: 0 } },
    { cap: "Piece 3 arrives from another peer, but it has been damaged on the way (or the peer sent a bad copy).", s: { i: 1 } },
    { cap: "The program works out the hash of the piece it received. It <b>does not match</b> the hash in the torrent file, so the piece is thrown away.", s: { i: 2 } },
    { cap: "Piece 3 is requested again, from a different peer. This time the hash matches, so the finished file is correct.", s: { i: 3 } }] });
})();

/* Lab 1: swarm simulator */
(function () {
  const N = 8; let S = 1, P = 5, mode = "bt", have, round, seed;
  const rnd = () => { seed = (seed * 9301 + 49297) % 233280; return seed / 233280; };
  const total = () => S + P;
  const reset = () => { seed = 11; round = 0; have = Array.from({ length: total() }, (_, i) => (i < S ? new Set([...Array(N).keys()]) : new Set())); paint("Press Next round."); };
  const step = (h, m) => {
    const T = total(), snap = h.map((x) => new Set(x)), up = Array.from({ length: T }, (_, i) => (m === "bt" || i < S ? 1 : 0)); let moved = 0;
    const order = [...Array(P).keys()].map((i) => S + ((i + round) % P));
    order.forEach((i) => {
      const cand = [];
      for (let p = 0; p < N; p++) if (!snap[i].has(p)) { const src = []; for (let j = 0; j < T; j++) if (j !== i && snap[j].has(p) && up[j] > 0) src.push(j); if (src.length) cand.push({ p, src, c: [...Array(T).keys()].filter((j) => snap[j].has(p)).length }); }
      if (!cand.length) return;
      const min = Math.min(...cand.map((x) => x.c)), pool = cand.filter((x) => x.c === min), pick = pool[Math.floor(rnd() * pool.length)];
      const j = pick.src[Math.floor(rnd() * pick.src.length)]; up[j]--; h[i].add(pick.p); moved++;
    });
    return moved;
  };
  const sim = (m) => { const save = seed; seed = 11; const h = Array.from({ length: total() }, (_, i) => (i < S ? new Set([...Array(N).keys()]) : new Set())); let r = 0; const sr = round; while (!h.slice(S).every((x) => x.size === N) && r < 300) { round = r; step(h, m); r++; } round = sr; seed = save; return r; };
  const paint = (msg) => {
    const done = have.slice(S).every((h) => h.size === N);
    $("#sdT").innerHTML = '<div class="tw"><table class="t mono"><tr><th>Node</th>' + Array.from({ length: N }, (_, i) => `<th>P${i + 1}</th>`).join("") + "<th>Has</th></tr>" + have.map((h, i) => "<tr><td>" + (i < S ? "Seed " + (i + 1) : "Peer " + String.fromCharCode(65 + i - S)) + "</td>" + Array.from({ length: N }, (_, p) => `<td style="${h.has(p) ? "background:var(--good-soft)" : ""}">${h.has(p) ? "✓" : ""}</td>`).join("") + `<td>${h.size}/${N}</td></tr>`).join("") + "</table></div>";
    $("#sdM1").classList.toggle("pri", mode === "bt"); $("#sdM2").classList.toggle("pri", mode === "sv");
    const a = sim("bt"), b = sim("sv");
    $("#sdV").innerHTML = (done ? `Everyone has the whole file after <b>${round}</b> rounds. ` : `Round ${round}. `) + msg + `<br>For ${P} downloaders and ${S} seed${S > 1 ? "s" : ""}: seeds only needs <b>${b}</b> rounds, BitTorrent needs about <b>${a}</b>.`;
  };
  const doRound = () => { if (have.slice(S).every((h) => h.size === N)) return; round++; const m = step(have, mode); paint(mode === "bt" ? `${m} pieces were downloaded, some from other peers.` : `${m} pieces were downloaded, all from seeds.`); };
  $("#sdN").onclick = doRound;
  $("#sdA").onclick = () => { let g = 0; while (!have.slice(S).every((h) => h.size === N) && g++ < 300) { round++; step(have, mode); } paint("Finished."); };
  $("#sdR").onclick = reset;
  $("#sdM1").onclick = () => { mode = "bt"; reset(); };
  $("#sdM2").onclick = () => { mode = "sv"; reset(); };
  Lib.slider($("#sdS"), { id: "sds", label: "Seeds ", min: 1, max: 3, value: S, onInput: (v) => { S = v; have && reset(); } });
  Lib.slider($("#sdP"), { id: "sdp", label: "Downloaders ", min: 2, max: 10, value: P, onInput: (v) => { P = v; have && reset(); } });
  reset();
})();

/* Lab 2: server against swarm times */
(function () {
  let F = 4, n = 100, us = 100, u = 10, d = 50;
  const fmt = (sec) => sec < 120 ? Math.round(sec) + " seconds" : sec < 7200 ? (sec / 60).toFixed(1) + " minutes" : (sec / 3600).toFixed(1) + " hours";
  const paint = () => {
    const bits = F * 8000, cs = Math.max(n * bits / us, bits / d), p2p = Math.max(bits / us, bits / d, n * bits / (us + n * u));
    $("#cmO").innerHTML = `<div><small>One server</small><strong>${fmt(cs)}</strong></div><div><small>Swarm</small><strong>${fmt(p2p)}</strong></div><div><small>Swarm is faster by</small><strong>${(cs / p2p).toFixed(1)}×</strong></div>`;
    $("#cmV").textContent = n === 1 ? "With one downloader there is nothing to share: the swarm has no advantage." : `With ${n} downloaders the server must upload ${(F * n).toLocaleString()} GB in total. In the swarm every downloader also uploads, so the extra demand brings extra supply.`;
  };
  Lib.slider($("#cmF"), { id: "cmf", label: "File size (GB) ", min: 1, max: 50, value: F, onInput: (v) => { F = v; paint(); } });
  Lib.slider($("#cmN"), { id: "cmn", label: "People downloading it ", min: 1, max: 1000, value: n, onInput: (v) => { n = v; paint(); } });
  Lib.slider($("#cmU"), { id: "cmu", label: "Server upload speed (Mbps) ", min: 50, max: 1000, step: 50, value: us, onInput: (v) => { us = v; paint(); } });
  Lib.slider($("#cmP"), { id: "cmp", label: "Each peer's upload speed (Mbps) ", min: 1, max: 40, value: u, onInput: (v) => { u = v; paint(); } });
  Lib.slider($("#cmD"), { id: "cmd", label: "Each peer's download speed (Mbps) ", min: 10, max: 200, step: 10, value: d, onInput: (v) => { d = v; paint(); } });
})();

/* Lab 3: availability */
(function () {
  const N = 6, nodes = [["Seed A", [0, 1, 2, 3, 4, 5]], ["Peer B", [0, 1, 2]], ["Peer C", [2, 3, 4]], ["Peer D", [0, 4, 5]]], on = nodes.map(() => true);
  const paint = () => {
    $$("#avB button").forEach((b, i) => { b.classList.toggle("pri", on[i]); b.textContent = nodes[i][0] + (on[i] ? ": online" : ": offline"); });
    const cnt = Array.from({ length: N }, (_, p) => nodes.filter((n, i) => on[i] && n[1].includes(p)).length), miss = cnt.map((c, p) => (c ? -1 : p + 1)).filter((x) => x > 0);
    $("#avO").innerHTML = '<div class="tw"><table class="t mono"><tr><th>Piece</th>' + cnt.map((_, p) => `<th>P${p + 1}</th>`).join("") + "</tr><tr><td>Online peers with it</td>" + cnt.map((c) => `<td style="${c ? "background:var(--good-soft)" : "background:var(--bad-soft)"}">${c}</td>`).join("") + "</tr></table></div>" +
      `<div class="verdict">${miss.length ? "Piece " + miss.join(", ") + " " + (miss.length > 1 ? "are" : "is") + " held by nobody who is online, so a new downloader would <b>stall at " + Math.round(((N - miss.length) / N) * 100) + "%</b> until someone with it returns." : "Every piece is held by at least one online peer, so a new downloader can <b>finish</b>, even though no single peer is needed on its own."}</div>`;
  };
  $("#avB").innerHTML = nodes.map((_, i) => `<button class="b" data-i="${i}"></button>`).join("");
  $$("#avB button").forEach((b) => (b.onclick = () => { on[+b.dataset.i] = !on[+b.dataset.i]; paint(); }));
  paint();
})();
Lib.match($("#m2"), { prompt: "Match the term to its meaning.", pairs: [["Peer", "A computer that downloads and uploads pieces in the swarm"], ["Seed", "A peer that has every piece and keeps sharing"], ["Swarm", "All the peers sharing one file"], ["Tracker", "Holds data about the peers, not the file"], ["Torrent file", "Describes the file, with a hash for every piece"], ["Piece", "One equal-sized part of the file"]], done: "Learn these terms." });
Lib.classify($("#cl1"), { prompt: "Which part of BitTorrent is described?", buckets: [{"label": "Seed"}, {"label": "Tracker"}, {"label": "Torrent file"}, {"label": "Piece"}], items: [{"text": "Has every piece of the file and keeps sharing it", "b": 0}, {"text": "Gives a new peer a list of the peers in the swarm", "b": 1}, {"text": "Small file holding the hash of every piece", "b": 2}, {"text": "One equal-sized part of the shared file", "b": 3}, {"text": "Never holds any of the shared file", "b": 1}, {"text": "Contains the tracker's address", "b": 2}, {"text": "Downloaded from several peers at the same time", "b": 3}, {"text": "The first one must hold the whole file", "b": 0}], done: "Seed: all pieces. Tracker: data about peers. Torrent file: describes the file. Piece: a part of the file." });
Lib.classify($("#cl2"), { prompt: "Client and server, or BitTorrent?", buckets: [{"label": "Client and server"}, {"label": "BitTorrent"}], items: [{"text": "One machine uploads the file to everyone", "b": 0}, {"text": "Downloaders also upload", "b": 1}, {"text": "More users makes the file slower to get", "b": 0}, {"text": "More users can make the file faster to get", "b": 1}, {"text": "A tracker lists the peers", "b": 1}, {"text": "If the server is down, nobody can download", "b": 0}, {"text": "All the computers have equal status", "b": 1}, {"text": "Pieces arrive from many different computers", "b": 1}], done: "A server is the single source. In BitTorrent every peer is a source for the pieces it has." });
Lib.order($("#o1"), { prompt: "Put the BitTorrent download in order.", items: ["The user gets the torrent file", "The program contacts the tracker", "The tracker sends a list of peers in the swarm", "The program downloads different pieces from several peers at once", "Each piece is checked against its hash", "With every piece received, the user becomes a seed"], done: "Torrent file, tracker, peer list, pieces from many peers, hash check, seed." });
Lib.calc($("#c1"), { qs: [
  {"q": "A 1200 MB file is split into pieces of 4 MB. How many pieces are there?", "a": 300, "unit": "", "tol": 0.01, "hint": "1200 ÷ 4.", "sol": "<b>300</b> pieces."},
  {"q": "A peer has 36 of the 120 pieces of a file. How many pieces does it still need?", "a": 84, "unit": "", "tol": 0.01, "hint": "120 − 36.", "sol": "<b>84</b> pieces."},
  {"q": "A peer has 36 of the 120 pieces. What percentage of the file has it downloaded?", "a": 30, "unit": "%", "tol": 0.01, "hint": "36 ÷ 120 × 100.", "sol": "<b>30%</b>."},
  {"q": "A web server uploads at 100 Mbps. A file of 800 megabits (100 MB) is downloaded by 20 users, all from the server. In total, how many seconds does the server need to upload all 20 copies?", "a": 160, "unit": "s", "tol": 0.01, "hint": "20 × 800 ÷ 100.", "sol": "20 × 800 = 16 000 megabits; 16 000 ÷ 100 = <b>160 seconds</b>."},
  {"q": "A file has 10 pieces. Seed A has all 10. Peers B and C each hold 5 different pieces, so between them they hold all 10. If A leaves, can a new peer still complete the file? Answer 1 for yes and 0 for no.", "a": 1, "unit": "", "tol": 0.01, "hint": "Do B and C together hold every piece?", "sol": "<b>1 (yes)</b>. Every piece still exists in the swarm."},
] });
Lib.quiz($("#qz1"), { qs: [
  { q: "What does the tracker hold?", opts: ["The whole file", "Data about the peers in the swarm", "Only the first piece", "The hash of the user's password"], a: 1, why: "Data about peers; never the file." },
  { q: "What does a seed have?", opts: ["No pieces", "Some of the pieces", "Every piece of the file", "Only the torrent file"], a: 2, why: "A seed has the complete file and keeps sharing." },
  { q: "Why is a file split into pieces?", opts: ["So it can be downloaded from many peers at once", "To make it smaller", "To hide it", "So it travels faster than light"], a: 0, why: "Different pieces can come from different peers at the same time." },
  { q: "Why does a peer check each piece against a hash?", opts: ["To compress it", "To detect a damaged or altered piece", "To find the tracker", "To count the peers"], a: 1, why: "A piece that does not match is discarded and requested again." },
  { q: "What is a swarm?", opts: ["The tracker and its backups", "All the peers sharing one file", "A group of web servers", "A virus"], a: 1, why: "The set of peers sharing the file." },
  { q: "A BitTorrent download stops at 98%. Which is the most likely cause?", opts: ["The tracker holds the file", "No online peer has one or more of the missing pieces", "The torrent file is too small", "Too many peers are online"], a: 1, why: "A missing piece that nobody online has." },
  { q: "BitTorrent is best described as a...", opts: ["website", "peer-to-peer file sharing protocol", "web browser", "type of malware"], a: 1, why: "It is a protocol, not a website." },
  { q: "As a peer receives pieces, it...", opts: ["can share them with other peers", "must delete them", "sends them to the tracker", "stops downloading"], a: 0, why: "Each verified piece can be uploaded to others." },
] });
Lib.cards($("#fc1"), { cards: [
  ["BitTorrent", "Peer-to-peer file sharing in pieces."],
  ["Peer", "A computer taking part in the swarm."],
  ["Seed", "A peer with every piece that keeps sharing."],
  ["Swarm", "All the peers sharing one file."],
  ["Tracker", "Holds data about the peers; never the file."],
  ["Torrent file", "Describes the file: size, piece hashes, tracker address."],
  ["Piece", "An equal-sized part of the file."],
  ["Hash", "A fingerprint used to check a piece is correct."],
] });
