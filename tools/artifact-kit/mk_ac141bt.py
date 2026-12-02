"""A Level CS 14.1.4 resource: BitTorrent explained (pieces, torrent file, tracker, swarm, seeds), with a swarm simulator and a server-against-swarm calculator.
Run: python3 tools/artifact-kit/mk_ac141bt.py   (then python3 build.py)"""
import re
from ak20 import *
import mk_ac1414 as Q   # real BitTorrent questions

SUB = CBK("Chapter 14 · Communication and internet technologies, section 14.1 Protocols")

learn = '''
  <div class="card big"><h3>This page in five sentences</h3>
  <p><b>BitTorrent</b> is an Application layer protocol for <b>peer-to-peer file sharing</b>. The file is split into equal <b>pieces</b>, and a small <b>torrent file</b> describes it. A <b>tracker</b> gives a new peer a list of the other computers in the <b>swarm</b>, and the peer then downloads different pieces from many of them at the same time. Every piece it receives it can pass on, so a peer that has the whole file and keeps sharing it is a <b>seed</b>. No central server holds the file, which is why BitTorrent copes with thousands of users at once.</p></div>

  <h2>1 · The problem it solves</h2>
  <p>With HTTP or FTP, one server holds the file and every user downloads a full copy from it. If 1000 people want a 4 GB file, the server must upload 4000 GB, and everyone slows down together. BitTorrent turns each downloader into an uploader too, so <b>the more people want the file, the more places there are to get it from</b>.</p>
  <div class="tw"><table class="t">
    <tr><th></th><th>Client and server (HTTP, FTP)</th><th>BitTorrent (peer to peer)</th></tr>
    <tr><td><b>Where the file is</b></td><td>On one server</td><td>Spread across the peers in the swarm</td></tr>
    <tr><td><b>Who uploads</b></td><td>Only the server</td><td>Every peer that has a piece</td></tr>
    <tr><td><b>More users means</b></td><td>More load on the server, slower for everyone</td><td>More sources, so it can get faster</td></tr>
    <tr><td><b>If the source goes offline</b></td><td>Nobody can download</td><td>Downloads continue while the pieces exist somewhere in the swarm</td></tr>
    <tr><td><b>Status of the computers</b></td><td>Server and clients are different</td><td>All peers are of equal status</td></tr>
  </table></div>

  <h2>2 · The parts of BitTorrent</h2>
  <div class="tw"><table class="t">
    <tr><th>Part</th><th>What it is</th></tr>
    <tr><td><b>Piece</b></td><td>One of the equal-sized parts the file is split into. Pieces are downloaded separately and in any order</td></tr>
    <tr><td><b>Torrent file</b></td><td>A small descriptor file: the file's name and size, the size of each piece, a <b>hash</b> for every piece so it can be checked, and the address of the tracker. It does <b>not</b> contain the file</td></tr>
    <tr><td><b>Tracker</b></td><td>A server that keeps data about the peers in the swarm (their addresses). It never holds the file or any of its pieces</td></tr>
    <tr><td><b>Peer</b></td><td>Any computer taking part in the sharing: it downloads pieces it lacks and uploads pieces it has</td></tr>
    <tr><td><b>Seed</b></td><td>A peer that has every piece and keeps sharing. At least one seed (or a set of peers that together hold every piece) must exist for the file to be completed</td></tr>
    <tr><td><b>Swarm</b></td><td>All the peers sharing one particular file at the same time</td></tr>
  </table></div>

  <h2>3 · How a download works</h2>
  <ol>
    <li>A user who has the whole file creates a <b>torrent file</b>. The file is split into equal <b>pieces</b> and a hash of each piece is stored in the torrent file. That user is the first <b>seed</b>.</li>
    <li>A new user gets the torrent file, for example from a website. The website holds only this small file, not the large one.</li>
    <li>The user's BitTorrent program connects to the <b>tracker</b> named in the torrent file.</li>
    <li>The tracker replies with a list of <b>peers</b> in the <b>swarm</b>.</li>
    <li>The program connects to several of those peers and asks each for a <b>different piece</b>, so pieces arrive from many places at once.</li>
    <li>Each piece is <b>checked against its hash</b>. A piece that does not match is thrown away and requested again.</li>
    <li>Every verified piece can be <b>shared immediately</b> with other peers. When the user has all the pieces the file is complete, and by staying connected they become a <b>seed</b>.</li>
  </ol>
  <div class="tip"><b class="h">Beyond the syllabus</b>Real clients also use <b>magnet links</b> (a short link that identifies the file instead of a torrent file), <b>DHT</b> (a way of finding peers without a tracker), <b>rarest first</b> (asking for the piece fewest peers have, so every piece stays available) and <b>tit for tat</b> (uploading more to peers who upload to you). They are not named in the 14.1 syllabus, so do not rely on them in an answer.</div>

  <h2>4 · Advantages and disadvantages</h2>
  <div class="grid2">
    <div class="card"><h3>Advantages</h3><ul>
      <li>The load is <b>shared across the swarm</b>, so no single server is overloaded.</li>
      <li>Downloads can be <b>faster</b> because pieces arrive from many peers at once.</li>
      <li>No <b>single point of failure</b>: the file is still available if some peers leave.</li>
      <li>The cost of distributing a large file is spread over the users, so the publisher needs less bandwidth.</li>
      <li>Bad pieces are detected by the hash check, and a download can be paused and resumed.</li>
    </ul></div>
    <div class="card"><h3>Disadvantages</h3><ul>
      <li>Speed depends on the <b>number of seeds and peers</b> and their upload speeds; a rare file can be slow.</li>
      <li>If <b>no peer has some piece</b>, the download stalls and cannot finish.</li>
      <li>Peers use their own <b>upload bandwidth</b> and their IP addresses are visible to the swarm.</li>
      <li>Nobody controls the content, so it can be used to share <b>copyright material</b> illegally and files may contain <b>malware</b>.</li>
      <li>The tracker is a possible weak point if it goes offline (modern clients can find peers without it).</li>
    </ul></div>
  </div>

  <h2>5 · Common mistakes</h2>
  <ul>
    <li>Saying the tracker holds the file. It holds only <b>data about the peers</b>; the pieces come from the peers.</li>
    <li>Saying BitTorrent is "a website for downloading" or "illegal". It is a protocol, and it has many legal uses.</li>
    <li>Saying the file is sent in one stream from one place. It arrives as <b>pieces from many peers</b>.</li>
    <li>Describing a download without saying that <b>peers also upload</b>.</li>
  </ul>
'''

watch = '''
  <h2>1 · One server against a swarm</h2>
  <p>Four users want the same large file. Press Play, or click the steps.</p>
  <div id="stA"></div>
  <h2>2 · A download, step by step</h2>
  <div id="stB"></div>
  <h2>3 · Why every piece is checked</h2>
  <div id="stC"></div>
'''

explore = '''
  <h2>Lab 1 · Run a swarm</h2>
  <p>The file has 8 pieces. Every seed and every peer can upload <b>one piece per round</b>. Choose the seeds and the number of downloaders, then press Next round. Switch between a server that only the seeds provide and BitTorrent, where downloaders share what they have.</p>
  <div class="card"><div id="sdS"></div><div id="sdP"></div>
  <div class="btnrow"><button class="b pri" id="sdM1">BitTorrent: peers share</button><button class="b" id="sdM2">Seeds only (like a server)</button></div>
  <div id="sdT"></div><div class="btnrow"><button class="b pri" id="sdN">Next round</button><button class="b" id="sdA">Run to the end</button><button class="b" id="sdR">Reset</button></div><div class="verdict" id="sdV"></div></div>

  <h2>Lab 2 · How long does everyone wait?</h2>
  <p>An idealised comparison of one server with a swarm. It ignores delays, overheads and peers leaving, so use it to see the shape of the effect, not exact times.</p>
  <div class="card"><div id="cmF"></div><div id="cmN"></div><div id="cmU"></div><div id="cmP"></div><div id="cmD"></div>
  <div class="readout" id="cmO"></div><div class="verdict" id="cmV"></div></div>

  <h2>Lab 3 · Can the download finish?</h2>
  <p>A file has 6 pieces and the swarm has four peers. Click a peer to take it offline or bring it back, and see whether every piece is still available.</p>
  <div class="card"><div id="avB" class="btnrow"></div><div id="avO"></div></div>
'''

practise = '''
  <h2>1 · Key words</h2><div id="m2" class="card"></div>
  <h2>2 · Which part is it?</h2><div id="cl1" class="card"></div>
  <h2>3 · Client and server, or BitTorrent?</h2><div id="cl2" class="card"></div>
  <h2>4 · Put a download in order</h2><div id="o1" class="card"></div>
  <h2>5 · Pieces and peers</h2><div id="c1"></div>
  <h2>6 · Multiple choice</h2><div id="qz1"></div>
'''

real = RWNOTE + (
rw("Downloading a Linux distribution", "Projects that publish large installer images often offer a torrent as well as a normal download. Thousands of people fetch it at release time, and the swarm takes much of the load that would otherwise fall on the project's servers.", "BitTorrent: peer-to-peer file sharing; no central server holds the file.") +
rw("Sharing a large public dataset", "Archives and research groups offer very large datasets as torrents. Users who finish downloading keep sharing, so the archive pays for less bandwidth.", "Peers become sources for the pieces they have received; the load is spread.") +
rw("Distributing game updates", "A game publisher can push a large patch to millions of players by letting players' computers send pieces to each other, with each piece checked against its hash.", "Pieces from many peers at once; the hash check detects a damaged piece.") +
rw("When it goes wrong", "A torrent of a popular film that nobody is sharing legally is copyright infringement, and a file from an unknown source may contain malware. The protocol is neutral: what matters is what is shared and whether the owner allows it.", "BitTorrent is a protocol, not a website and not automatically illegal.")
)

# BitTorrent-specific real questions pulled from the 14.1.4 page
_parts = Q.past.split('  <details class="eq">')
_keep = [p for p in _parts if ("Q2(a)" in p[:200] and "Match" in p[:300]) or "Q2(c)" in p[:200] and "9618/32" in p[:200] or "Q3(b)" in p[:200] and "9618/32" in p[:200]]
past = '  <p class="note">BitTorrent is examined in Paper 3 as a name-and-describe or explain question. Questions are reworded from the papers; check the original paper and mark scheme for the exact wording.</p>\n' + "".join(
    '  <details class="eq">' + re.sub(r"\s*<h3>.*?</h3>\s*$", "\n", p, flags=re.S) for p in _keep)

where = [
  ("O/N 2023", "31, 33", "2(a)", "4", "Match four protocols to their uses, including BitTorrent"),
  ("M/J 2024", "32", "2(c)", "3", "The meaning of 'BitTorrent protocol provides peer-to-peer file sharing'"),
  ("O/N 2025", "32", "3(b)", "4", "How files are shared using BitTorrent")]

review = req("2 marks", "State", "State what the tracker does in a BitTorrent swarm.", "Data about peers, not the file.",
  "<p>" + mks(["It keeps data about the peers (computers) that are sharing the file.", "It gives a new peer a list of peers to connect to. It does not hold the file."]) + "</p>", "Saying the tracker holds the file.") + req("3 marks", "Describe", "Describe the purpose of the torrent file.", "Metadata, hashes, tracker.",
  "<p>" + mks(["It is a small file that describes the shared file: its name, size and the size of each piece.", "It contains a hash for each piece so a peer can check that the piece it received is correct.", "It gives the address of the tracker so a peer can find the swarm. It does not contain the file."]) + "</p>", None) + req("2 marks", "Explain", "Explain why a BitTorrent download can be faster than downloading the same file from one web server.", "Where do the pieces come from?",
  "<p>" + mks(["The pieces are downloaded from many peers at the same time, not from one source.", "Each peer also uploads pieces, so the load is spread and no single server is overloaded."]) + "</p>", None) + req("2 marks", "Explain", "A BitTorrent download stops at 97% and does not finish. Give one possible reason.", "Think about which pieces exist.",
  "<p>" + mks(["No peer currently online has one or more of the missing pieces (for example every seed has left).", "So the remaining pieces cannot be downloaded until a peer that has them reconnects."]) + "</p>", None) + req("2 marks", "Explain", "Explain why a peer checks each piece it receives against a hash.", "Is the piece correct?",
  "<p>" + mks(["To check the piece has not been damaged or changed on the way (or been sent by a faulty or dishonest peer).", "If it does not match it is discarded and requested again, so the finished file is correct."]) + "</p>", None) + req("2 marks", "Distinguish", "Distinguish between a seed and a peer that is still downloading.", "Does it have every piece?",
  "<p>" + mks(["A seed has all of the pieces of the file and keeps sharing them.", "A downloading peer has only some pieces; it uploads those while it fetches the rest."]) + "</p>", None)

exam = exam20("Part 1 is the real 9618 questions on BitTorrent (Paper 3), 2023 to 2025. Part 2 is a set of review questions on the whole protocol; they are not in exam format.", where, past, review)

tips = tips_html([
  ("Peer to peer, no central server.", "Say that users share the file directly and have equal status."),
  ("Pieces, from many peers at once.", "Equal-sized pieces, downloaded in parallel from different peers."),
  ("Peers upload as well as download.", "Every piece received can be passed on, so each peer becomes a source."),
  ("Tracker: data about peers.", "It never holds the file."),
  ("Seed: has every piece and keeps sharing.", "The first seed must hold the whole file."),
  ("Torrent file: describes the file.", "Name, size, piece hashes and the tracker address."),
], [
  ("what BitTorrent is", "BitTorrent is an Application layer protocol that provides peer-to-peer file sharing: users share pieces of a file directly with each other, with no central server holding the file."),
  ("how a file is shared", "The file is split into equal pieces and described by a torrent file. A new peer contacts the tracker, gets a list of peers in the swarm and downloads different pieces from several peers at once. Each piece it receives it can share, and a peer with all the pieces becomes a seed."),
  ("why it copes with many users", "Every downloader is also an uploader, so the load is spread across the swarm instead of falling on one server."),
], [("State / Identify", "Give the term or protocol."), ("Outline", "Give the main points briefly."), ("Describe", "Give the steps in order, using the key words."), ("Explain", "Give the meaning with reasons, or say why."), ("Distinguish", "Say how two things differ.")]) + FC

js = AKJS + AK20JS + r'''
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
''' + MATCH([
  ["Peer", "A computer that downloads and uploads pieces in the swarm"], ["Seed", "A peer that has every piece and keeps sharing"], ["Swarm", "All the peers sharing one file"], ["Tracker", "Holds data about the peers, not the file"], ["Torrent file", "Describes the file, with a hash for every piece"], ["Piece", "One equal-sized part of the file"]], "Learn these terms.").replace('$("#m1")', '$("#m2")') + CLASSIFY("cl1", "Which part of BitTorrent is described?", ["Seed", "Tracker", "Torrent file", "Piece"],
  [("Has every piece of the file and keeps sharing it", 0), ("Gives a new peer a list of the peers in the swarm", 1), ("Small file holding the hash of every piece", 2), ("One equal-sized part of the shared file", 3), ("Never holds any of the shared file", 1), ("Contains the tracker's address", 2), ("Downloaded from several peers at the same time", 3), ("The first one must hold the whole file", 0)],
  "Seed: all pieces. Tracker: data about peers. Torrent file: describes the file. Piece: a part of the file.") + CLASSIFY("cl2", "Client and server, or BitTorrent?", ["Client and server", "BitTorrent"],
  [("One machine uploads the file to everyone", 0), ("Downloaders also upload", 1), ("More users makes the file slower to get", 0), ("More users can make the file faster to get", 1), ("A tracker lists the peers", 1), ("If the server is down, nobody can download", 0), ("All the computers have equal status", 1), ("Pieces arrive from many different computers", 1)],
  "A server is the single source. In BitTorrent every peer is a source for the pieces it has.") + ORDER(
  "Put the BitTorrent download in order.",
  ["The user gets the torrent file", "The program contacts the tracker", "The tracker sends a list of peers in the swarm", "The program downloads different pieces from several peers at once", "Each piece is checked against its hash", "With every piece received, the user becomes a seed"],
  "Torrent file, tracker, peer list, pieces from many peers, hash check, seed.") + CALC([
  {"q": "A 1200 MB file is split into pieces of 4 MB. How many pieces are there?", "a": 300, "unit": "", "tol": 0.01, "hint": "1200 ÷ 4.", "sol": "<b>300</b> pieces."},
  {"q": "A peer has 36 of the 120 pieces of a file. How many pieces does it still need?", "a": 84, "unit": "", "tol": 0.01, "hint": "120 − 36.", "sol": "<b>84</b> pieces."},
  {"q": "A peer has 36 of the 120 pieces. What percentage of the file has it downloaded?", "a": 30, "unit": "%", "tol": 0.01, "hint": "36 ÷ 120 × 100.", "sol": "<b>30%</b>."},
  {"q": "A web server uploads at 100 Mbps. A file of 800 megabits (100 MB) is downloaded by 20 users, all from the server. In total, how many seconds does the server need to upload all 20 copies?", "a": 160, "unit": "s", "tol": 0.01, "hint": "20 × 800 ÷ 100.", "sol": "20 × 800 = 16 000 megabits; 16 000 ÷ 100 = <b>160 seconds</b>."},
  {"q": "A file has 10 pieces. Seed A has all 10. Peers B and C each hold 5 different pieces, so between them they hold all 10. If A leaves, can a new peer still complete the file? Answer 1 for yes and 0 for no.", "a": 1, "unit": "", "tol": 0.01, "hint": "Do B and C together hold every piece?", "sol": "<b>1 (yes)</b>. Every piece still exists in the swarm."}]) + MCQ([
  ("What does the tracker hold?", ["The whole file", "Data about the peers in the swarm", "Only the first piece", "The hash of the user's password"], 1, "Data about peers; never the file."),
  ("What does a seed have?", ["No pieces", "Some of the pieces", "Every piece of the file", "Only the torrent file"], 2, "A seed has the complete file and keeps sharing."),
  ("Why is a file split into pieces?", ["So it can be downloaded from many peers at once", "To make it smaller", "To hide it", "So it travels faster than light"], 0, "Different pieces can come from different peers at the same time."),
  ("Why does a peer check each piece against a hash?", ["To compress it", "To detect a damaged or altered piece", "To find the tracker", "To count the peers"], 1, "A piece that does not match is discarded and requested again."),
  ("What is a swarm?", ["The tracker and its backups", "All the peers sharing one file", "A group of web servers", "A virus"], 1, "The set of peers sharing the file."),
  ("A BitTorrent download stops at 98%. Which is the most likely cause?", ["The tracker holds the file", "No online peer has one or more of the missing pieces", "The torrent file is too small", "Too many peers are online"], 1, "A missing piece that nobody online has."),
  ("BitTorrent is best described as a...", ["website", "peer-to-peer file sharing protocol", "web browser", "type of malware"], 1, "It is a protocol, not a website."),
  ("As a peer receives pieces, it...", ["can share them with other peers", "must delete them", "sends them to the tracker", "stops downloading"], 0, "Each verified piece can be uploaded to others.")], "qz1") + CARDS([
  ("BitTorrent", "Peer-to-peer file sharing in pieces."), ("Peer", "A computer taking part in the swarm."), ("Seed", "A peer with every piece that keeps sharing."), ("Swarm", "All the peers sharing one file."),
  ("Tracker", "Holds data about the peers; never the file."), ("Torrent file", "Describes the file: size, piece hashes, tracker address."), ("Piece", "An equal-sized part of the file."), ("Hash", "A fingerprint used to check a piece is correct.")])

build("ac141r3", "ac-14-1-bittorrent-explained", "BitTorrent Explained", EYA("14.1") + " · Resource",
  "How BitTorrent shares a file peer to peer: pieces, the torrent file, the tracker, the swarm and seeds, with animations, a swarm simulator, a server-against-swarm calculator and the real 9618 questions.",
  dict(sub=SUB, **tabs(learn, watch, explore, practise, real, exam, tips)), js)
