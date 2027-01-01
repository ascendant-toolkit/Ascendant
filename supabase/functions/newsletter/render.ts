// The editor's plain text as email HTML: a header band, the opening words, then one numbered card per "## " heading.
// "## Label | Title" sets the small label above a title; a link alone on its line becomes a button;
// "> text" is set large for a thought; "{countdown 2027-04-26 | words}" counts the days left when it is sent.
// Tables and inline styles because Outlook and Gmail ignore most modern CSS.
const SITE = "https://ascendant.academy";
const HEADER = "#eaf0ff", INK = "#0f172a", MUTED = "#5b6478", BORDER = "#e6e9f0", BG = "#f4f6fa";
const COLOURS = ["#3b5bdb", "#0f8a6c", "#b45309", "#7c3aed"]; // cards take these in turn
const FONT = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif";
const LINK = /\[([^\]]+)\]\((https:\/\/[^\s)]+)\)/;

const esc = (s: string) => s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
// tag own-site links so sign-ups from the newsletter show up as a source
const tag = (url: string) => url.startsWith(SITE + "/") ? `${url}${url.includes("?") ? "&amp;" : "?"}utm_source=newsletter&amp;utm_medium=email` : url;
const inline = (s: string, colour: string) => esc(s)
  .replace(new RegExp(LINK, "g"), (_, words, url) => `<a href="${tag(url)}" style="color:${colour}">${words}</a>`)
  .replace(/\*\*([^*]+)\*\*/g, "<b>$1</b>");

const button = (words: string, url: string, colour: string) =>
  `<table role="presentation" cellpadding="0" cellspacing="0" style="margin:4px 0 12px"><tr><td style="background:${colour};border-radius:8px">` +
  `<a href="${tag(esc(url))}" style="display:inline-block;padding:11px 20px;font-size:14px;font-weight:700;color:#ffffff;text-decoration:none">${esc(words)}</a></td></tr></table>`;

function countdown(date: string, words: string, colour: string, now: number): string {
  const days = Math.ceil((Date.parse(date + "T00:00:00Z") - now) / 864e5);
  if (!(days > 0)) return "";
  return `<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="margin:0 0 12px"><tr><td align="center" style="background:${BG};border-radius:10px;padding:16px">` +
    `<div style="font-size:44px;line-height:1;font-weight:800;color:${colour}">${days}</div>` +
    `<div style="font-size:13px;color:${MUTED};margin-top:6px">${days === 1 ? "day" : "days"} ${esc(words)}</div></td></tr></table>`;
}

function blocks(lines: string[], colour: string, now: number): string {
  const out: string[] = [];
  let list: string[] = [], para: string[] = [];
  const text = `font-size:15px;line-height:1.65;color:${INK}`;
  const flush = () => {
    if (list.length) out.push(`<ul style="margin:0 0 12px;padding-left:20px;${text}">${list.map((l) => `<li style="margin:0 0 8px">${inline(l, colour)}</li>`).join("")}</ul>`);
    if (para.length) out.push(`<p style="margin:0 0 12px;${text}">${para.map((l) => inline(l, colour)).join("<br>")}</p>`);
    list = []; para = [];
  };
  for (const line of lines) {
    const alone = line.trim().match(new RegExp(`^${LINK.source}$`));
    const count = line.trim().match(/^\{countdown (\d{4}-\d{2}-\d{2}) \| ([^}]+)\}$/);
    if (!line.trim()) flush();
    else if (count) { flush(); out.push(countdown(count[1], count[2], colour, now)); }
    else if (line.startsWith("> ")) { flush(); out.push(`<p style="margin:0 0 12px;padding-left:14px;border-left:3px solid ${colour};font-size:15px;line-height:1.65;color:${INK}">&ldquo;${inline(line.slice(2), colour)}&rdquo;</p>`); }
    else if (alone) { flush(); out.push(button(alone[1], alone[2], colour)); }
    else if (line.startsWith("- ")) { if (para.length) flush(); list.push(line.slice(2)); }
    else { if (list.length) flush(); para.push(line); }
  }
  flush();
  return out.join("");
}

export function render(body: string, unsubscribe: string, now = Date.now(), personal = ""): string {
  const intro: string[] = [], sections: { head: string; lines: string[] }[] = [];
  for (const line of body.replace(/\r/g, "").split("\n")) {
    if (line.startsWith("## ")) sections.push({ head: line.slice(3), lines: [] });
    else (sections.length ? sections[sections.length - 1].lines : intro).push(line);
  }
  const cards = sections.map((s, i) => {
    const colour = COLOURS[i % COLOURS.length], bar = s.head.indexOf("|");
    const label = bar < 0 ? "" : s.head.slice(0, bar).trim(), title = s.head.slice(bar + 1).trim();
    return `<tr><td style="padding:0 16px 16px"><table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:#ffffff;border:1px solid ${BORDER};border-top:4px solid ${colour};border-radius:12px">` +
      `<tr><td style="padding:22px 22px 10px;font-family:${FONT}">` +
      `<div style="font-size:11px;letter-spacing:.12em;text-transform:uppercase;font-weight:700;color:${colour};margin-bottom:6px">${String(i + 1).padStart(2, "0")}${label ? ` &middot; ${esc(label)}` : ""}</div>` +
      `<h2 style="margin:0 0 12px;font-size:20px;font-weight:800;color:${INK}">${esc(title)}</h2>${blocks(s.lines, colour, now)}</td></tr></table></td></tr>`;
  }).join("");

  return `<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="color-scheme" content="light"></head>` +
    `<body style="margin:0;padding:0;background:${BG}"><table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:${BG}"><tr><td align="center">` +
    `<table role="presentation" width="600" cellpadding="0" cellspacing="0" style="width:100%;max-width:600px;text-align:left">` +
    `<tr><td bgcolor="${HEADER}" style="background:${HEADER} linear-gradient(120deg,#f8faff 40%,#dde7ff);border:1px solid #d5defa;border-top:0;border-radius:0 0 16px 16px;padding:36px 28px;font-family:${FONT}">` +
    `<a href="${tag(SITE + "/")}" style="text-decoration:none"><img src="${SITE}/assets/apple-touch-icon.png" width="44" height="44" alt="" style="display:block;border-radius:10px">` +
    `<div style="font-size:12px;letter-spacing:.14em;font-weight:700;color:#0f8a6c;margin-top:16px">STUDY BRIEFING</div>` +
    `<div style="font-size:34px;line-height:1.1;font-weight:800;color:${INK};margin:8px 0 10px">Ascendant</div>` +
    `<div style="font-size:14px;color:${MUTED}">IGCSE and A-Level Economics and Computer Science.</div></a></td></tr>` +
    `<tr><td style="padding:24px 24px 8px;font-family:${FONT}">${blocks(intro, COLOURS[0], now)}</td></tr>${personal}${cards}` +
    `<tr><td align="center" style="padding:12px 24px 34px;font-family:${FONT};font-size:12px;line-height:1.7;color:${MUTED}">` +
    `<p style="margin:0 0 10px">You are getting this because you asked for Ascendant news.</p>` +
    `<p style="margin:0"><a href="${SITE}/profile/" style="color:${MUTED}">Manage preferences</a> &middot; <a href="${esc(unsubscribe)}" style="color:${MUTED}">Unsubscribe</a></p>` +
    `</td></tr></table></td></tr></table></body></html>`;
}
