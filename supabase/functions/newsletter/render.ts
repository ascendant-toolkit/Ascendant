// The editor's plain text (## headings, - lists, [words](https://link), blank-line paragraphs) as email HTML.
const esc = (s: string) => s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
const inline = (s: string) => esc(s).replace(/\[([^\]]+)\]\((https:\/\/[^\s)]+)\)/g, '<a href="$2" style="color:#3b5bdb">$1</a>');

export function render(body: string, unsubscribe: string): string {
  const blocks: string[] = [];
  let list: string[] = [], para: string[] = [];
  const flush = () => {
    if (list.length) blocks.push(`<ul>${list.map((l) => `<li>${inline(l)}</li>`).join("")}</ul>`);
    if (para.length) blocks.push(`<p>${para.map(inline).join("<br>")}</p>`);
    list = []; para = [];
  };
  for (const line of body.replace(/\r/g, "").split("\n")) {
    if (!line.trim()) flush();
    else if (line.startsWith("## ")) { flush(); blocks.push(`<h2 style="font-size:18px;margin:24px 0 8px">${inline(line.slice(3))}</h2>`); }
    else if (line.startsWith("- ")) { if (para.length) flush(); list.push(line.slice(2)); }
    else { if (list.length) flush(); para.push(line); }
  }
  flush();
  return `<div style="font-family:-apple-system,Segoe UI,Roboto,Arial,sans-serif;font-size:16px;line-height:1.55;color:#1a1f2b;max-width:560px;margin:0 auto;padding:16px">` +
    `<p style="font-weight:700;font-size:20px">Ascendant</p>${blocks.join("")}` +
    `<p style="font-size:13px;color:#6b7280;border-top:1px solid #e5e7eb;padding-top:12px;margin-top:28px">You are getting this because you asked for Ascendant news. ` +
    `<a href="${esc(unsubscribe)}" style="color:#6b7280">Unsubscribe</a></p></div>`;
}
