// Monthly newsletter: the account's tick box on Profile, the unsubscribe page, and the admin's editor.
(function () {
  const S = window.Site;
  const $ = (s) => document.querySelector(s);
  const say = (el, text, ok) => { el.hidden = false; el.textContent = text; el.className = "msg " + (ok ? "ok" : "err"); };

  async function mount() {
    const el = $("#news-root");
    if (!el) return;
    const { data, error } = await S.sb.rpc("news_me");
    if (error) return;
    el.innerHTML = `<section class="card block"><h3>Newsletter</h3>
      <label class="chk"><input type="checkbox"${data ? " checked" : ""}> Email me the monthly newsletter: what is new, a study tip and offers.</label>
      <label class="chk" data-personal hidden><input type="checkbox"> Include my progress, scores and next steps in it.</label>
      <p class="msg" aria-live="polite" hidden></p></section>`;
    const box = el.querySelector("input"), msg = el.querySelector(".msg");
    const row = el.querySelector("[data-personal]"), mine = row.querySelector("input");
    const show = () => { row.hidden = !(box.checked && !S.me?.is_admin && !S.me?.is_teacher); };
    const { data: wants } = await S.sb.rpc("news_personal");
    mine.checked = wants !== false;
    show();
    mine.addEventListener("change", async () => {
      const { error: e } = await S.sb.rpc("news_set_personal", { _on: mine.checked });
      if (e) { mine.checked = !mine.checked; return say(msg, "That did not save. Please try again.", false); }
      say(msg, mine.checked ? "Your progress will be included." : "Your progress will be left out.", true);
    });
    box.addEventListener("change", async () => {
      const { error: e } = await S.sb.rpc("news_set", { _on: box.checked });
      if (e) { box.checked = !box.checked; return say(msg, "That did not save. Please try again.", false); }
      show();
      say(msg, box.checked ? "You are on the list." : "You will not get the newsletter.", true);
    });
  }
  window.News = { mount };

  const leave = $("#news-leave");
  if (leave) leave.addEventListener("click", async () => {
    const msg = $("#news-leave-msg"), token = new URLSearchParams(location.search).get("t");
    leave.disabled = true;
    const { error } = await S.sb.rpc("news_leave", { _token: token });
    if (error) { leave.disabled = false; return say(msg, "This link did not work. Reply to the newsletter and we will remove you.", false); }
    say(msg, "You are unsubscribed. No more newsletters.", true);
  });

  const editor = $("#news-admin");
  if (!editor) return;
  const f = $("#news-form"), msg = f.querySelector(".msg"), pick = $("#news-pick"), count = $("#news-count");
  const TEMPLATE = "Hello,\n\n## What's new\n- \n\n## Try this month\n\n## Coming up\n\n[Open Ascendant](https://ascendant.academy/)";
  let issues = [], current = null;

  const call = async (action) => {
    const { data, error } = await S.sb.functions.invoke("newsletter", { body: { action, id: current?.id, subject: f.subject.value, body: f.body.value } });
    if (!error) return data;
    let why = error.message;
    try { why = (await error.context.json()).error || why; } catch (e) {}
    throw new Error(why);
  };

  async function show(issue) {
    current = issue;
    f.subject.value = issue?.subject || "";
    f.body.value = issue?.body || TEMPLATE;
    pick.value = issue ? String(issue.id) : "";
    $("#news-preview").hidden = true;
    const { data } = await S.sb.rpc("admin_news_count", { _issue: issue?.id || 0 });
    count.textContent = data ? `${data.subscribers} subscriber${data.subscribers === 1 ? "" : "s"}, ${data.waiting} still to get this issue.` : "";
  }

  async function load(keep) {
    const { data, error } = await S.sb.from("newsletter_issues").select("*").order("id", { ascending: false });
    if (error) return say(msg, "Could not load the issues.", false);
    issues = data;
    pick.innerHTML = '<option value="">New issue</option>';
    issues.forEach((i) => pick.add(new Option(`${i.subject}${i.sent_at ? " (sent)" : " (draft)"}`, i.id)));
    await show(issues.find((i) => i.id === keep) || issues[0] || null);
  }

  // Saves what is on screen, so the send uses exactly this text.
  async function save() {
    const row = { subject: f.subject.value.trim(), body: f.body.value.trim() };
    if (!row.subject || !row.body) throw new Error("Add a subject and some text.");
    const q = current ? S.sb.from("newsletter_issues").update(row).eq("id", current.id) : S.sb.from("newsletter_issues").insert(row);
    const { data, error } = await q.select().single();
    if (error) throw error;
    await load(data.id);
  }

  async function run(button, job) {
    button.disabled = true;
    say(msg, "Working…", true);
    try { say(msg, await job(), true); }
    catch (e) { say(msg, e.message, false); }
    button.disabled = false;
  }

  // Fills a new issue from assets/newsletter.json. A tip or thought already in a sent issue is not used again.
  async function build() {
    const res = await fetch("../assets/newsletter.json", { cache: "no-store" });
    if (!res.ok) throw new Error("Could not read the content bank.");
    const bank = await res.json();
    const sent = issues.filter((i) => i.sent_at);
    const since = sent.map((i) => i.sent_at.slice(0, 10)).sort().pop() || "";
    const fresh = (list) => list.find((t) => !sent.some((i) => i.body.includes(t)));
    const news = bank.news.filter((n) => n.date > since), tip = fresh(bank.tips), thought = fresh(bank.thoughts);
    const parts = ["Hello. Here is what is new on Ascendant, and something to try."];
    if (news.length) parts.push("## On the site | What's new\n" + news.map((n) => "- " + n.text).join("\n") + "\n\n[See your dashboard](https://ascendant.academy/dashboard/)");
    if (tip) parts.push("## Study skills | Try this\n" + tip + "\n\n[Choose a lesson](https://ascendant.academy/)");
    parts.push(`## Exams | Countdown\n{countdown ${bank.exam.date} | ${bank.exam.words}}\n${bank.exam.note}`);
    if (thought) parts.push("## Education | Thought of the week\n> " + thought);
    await show(null);
    f.subject.value = "Ascendant: " + new Date().toLocaleDateString("en-GB", { day: "numeric", month: "long" });
    f.body.value = parts.join("\n\n");
    const gaps = [!news.length && "no site news since the last send", !tip && "no unused tip", !thought && "no unused thought"].filter(Boolean);
    return "Issue built. Read it through, then Save." + (gaps.length ? ` Left out: ${gaps.join(", ")}.` : "");
  }

  $("#news-build").addEventListener("click", (e) => run(e.target, build));
  pick.addEventListener("change", () => show(issues.find((i) => String(i.id) === pick.value) || null));
  f.addEventListener("submit", (e) => e.preventDefault());
  $("#news-save").addEventListener("click", (e) => run(e.target, async () => { await save(); return "Saved."; }));
  $("#news-see").addEventListener("click", (e) => run(e.target, async () => {
    const { html } = await call("preview");
    const frame = $("#news-preview");
    frame.srcdoc = html; frame.hidden = false;
    return "Preview below.";
  }));
  $("#news-test").addEventListener("click", (e) => run(e.target, async () => `Test sent to ${(await call("test")).to}.`));
  $("#news-send").addEventListener("click", (e) => run(e.target, async () => {
    await save();
    const { data } = await S.sb.rpc("admin_news_count", { _issue: current.id });
    if (!data?.waiting) return "Nobody is waiting for this issue.";
    if (!confirm(`Send "${current.subject}" to ${Math.min(data.waiting, 100)} subscriber(s) now? This cannot be undone.`)) return "Not sent.";
    const { sent } = await call("send");
    await load(current.id);
    return `Sent to ${sent}.${data.waiting > sent ? ` ${data.waiting - sent} still to go: press Send again tomorrow.` : ""}`;
  }));

  S.whoami().then(() => {
    if (!S.me?.is_admin) return;
    $("#news-gate").hidden = true;
    editor.hidden = false;
    load();
  });
})();
