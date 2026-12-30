// Daily tip: one modal, opening by itself once a day for signed-in users only (visitors use the footer link), on the pages build.py lists (never on lessons or assessments).
// TIPS has one Economics and one Computer Science tip per day from START. Links are chapter pages: [IGCSE, A-Level].
// After the last day the list repeats, so add to it (keep hooks fairly timeless).
(function () {
  const START = [2026, 11, 30]; // year, month (0 = January), day

  // [headline, hook + tip, common mistake, try this, question, [options], right option, why, [ig path, a path]]
  const TIPS = {
    econ: [
      ["Do sales always raise revenue?", "Year-end sales are everywhere. If demand is price elastic, a lower price is likely to raise total revenue.",
        "Saying a price cut always raises revenue.", "State the PED, then link it to revenue.",
        "PED is -0.4 and price falls. Revenue is likely to…", ["Rise", "Fall"], 1, "Demand is inelastic, so quantity rises by proportionally less than price falls.", ["section-2/s2-6", "as/s2-2"]],
      ["What does your New Year plan cost?", "An hour of revision could mean an hour less of sport or sleep. Opportunity cost is the next best alternative given up.",
        "Listing every alternative, or only giving a money cost.", "Name the one next best alternative.",
        "You choose revision over football, your second choice, and TV, your third. The opportunity cost is…", ["Football", "Football and TV"], 0, "Only the next best alternative counts.", ["section-1/s1-3", "as/s1-1"]],
      ["Shift or movement?", "A change in the good's own price moves you along the demand curve. A change in something else, such as income or tastes, may shift it.",
        "Shifting the curve because the price changed.", "Ask: did the good's own price cause this?",
        "Coffee becomes more popular. Its demand curve…", ["Shifts right", "Has a movement along it"], 0, "Tastes are not the good's own price, so the whole curve shifts.", ["section-2/s2-2", "as/s2-1"]],
      ["Turn 'explain' answers into chains", "Mock season is close. Each link in a chain of reasoning could earn credit: cause, then effect, then effect on the thing asked about.",
        "Jumping from cause to conclusion.", "Use 'which means' at least twice.",
        "Which is the stronger explanation?", ["Higher income raises demand.", "Higher income raises spending power, so more may be bought at each price."], 1, "It shows how the cause leads to the effect.", ["section-7/skills", "as/exam-skills"]],
      ["Is falling inflation good news for prices?", "Headlines often say inflation has fallen. That usually means prices are still rising, only more slowly.",
        "Writing that lower inflation means lower prices.", "Say 'prices are rising more slowly'.",
        "Inflation drops from 6% to 2%. Prices are likely to be…", ["Lower than before", "Higher than before"], 1, "A positive inflation rate means the average price level is still rising.", ["section-4/s4-7", "as/s4-6"]],
      ["Who pays a sugar tax?", "An indirect tax raises firms' costs, so supply shifts left. The burden is usually shared between buyers and sellers.",
        "Shifting demand instead of supply.", "Shift supply, then compare the new price with the tax.",
        "Demand is price inelastic. More of the tax is likely to fall on…", ["Consumers", "Producers"], 0, "Consumers respond little to price, so firms can pass on more of the tax.", ["section-2/s2-5", "as/s3-2"]],
      ["Strong currency, cheap holidays?", "A depreciation could make exports cheaper to foreign buyers and imports dearer at home.",
        "Mixing up which price changes for whom.", "Convert one export price before and after.",
        "Your currency depreciates. Imports are likely to become…", ["Cheaper", "More expensive"], 1, "Each unit of your currency buys less foreign currency.", ["section-6/s6-3", "as/s6-4"]],
      ["How do you evaluate?", "Evaluation weighs things up. 'It depends' only helps when you say what it depends on and why that matters.",
        "Listing points for and against with no judgement.", "End with: it depends mainly on… because…",
        "Which is the better judgement?", ["It depends on many factors.", "It may work if demand is elastic, because quantity would then respond more."], 1, "It names the condition and explains it.", ["section-7/skills", "as/exam-skills"]],
      ["Inside the curve", "A point inside a PPC suggests some resources are unemployed or used inefficiently.",
        "Calling a move towards the curve economic growth of capacity.", "Capacity growth shifts the whole curve outwards.",
        "Unemployed workers find jobs. The economy is likely to…", ["Move towards the PPC", "Shift the PPC outwards"], 0, "Existing resources are being used; capacity has not changed.", ["section-1/s1-4", "as/s1-5"]],
      ["Why do interest rates make the news?", "A higher interest rate could reduce borrowing and raise saving, which may slow spending and inflation.",
        "Stopping at 'interest rates rise so inflation falls'.", "Include borrowing, spending and total demand.",
        "Interest rates rise. Spending on homes and cars is likely to…", ["Fall", "Rise"], 0, "Borrowing becomes more expensive.", ["section-4/s4-3", "as/s5-3"]],
      ["Costs someone else pays", "Traffic pollution affects people who are not driving. That external cost may lead a free market to overproduce.",
        "Treating private cost and social cost as the same.", "Social cost = private cost + external cost.",
        "Which is an external cost of a factory?", ["Wages it pays", "Smoke harming neighbours"], 1, "It falls on third parties.", ["section-2/s2-9", "as/s3-1"]],
      ["Two deficits, two meanings", "A current account deficit is about trade and income flows with other countries. A budget deficit is about government spending and tax.",
        "Swapping them in an essay.", "Underline 'current account' or 'budget' in the question.",
        "Imports of goods rise a lot. This directly affects the…", ["Current account", "Government budget"], 0, "Imports are recorded in the current account.", ["section-6/s6-4", "as/s6-3"]],
      ["Why can't supply respond at once?", "Crops take time to grow. Supply is likely to be more price elastic when firms have longer to respond.",
        "Saying supply is inelastic without a reason.", "Give time, spare capacity or stocks as the reason.",
        "A firm has plenty of spare capacity. Its supply is likely to be…", ["More elastic", "Less elastic"], 0, "It can raise output quickly when price rises.", ["section-2/s2-7", "as/s2-3"]],
      ["Richer, or just dearer?", "Nominal GDP can rise because prices rise. Real GDP removes the effect of inflation.",
        "Using nominal GDP to show growth.", "Use real GDP, and real GDP per head for living standards.",
        "Nominal GDP rises 5% and prices rise 5%. Real GDP has…", ["Grown about 5%", "Stayed about the same"], 1, "All of the rise is due to prices.", ["section-4/s4-5", "as/s4-1"]]
    ],
    cs: [
      ["Trace tables without the muddle", "Give each variable its own column, plus one for output. Write a value only when it changes.",
        "Filling in the loop from memory instead of line by line.", "Point at each line as you trace it.",
        "FOR i ← 1 TO 3 … how many times does the loop body run?", ["2", "3"], 1, "Cambridge pseudocode includes both end values.", ["ch-07", "as/s12-3"]],
      ["A revision plan that may stick", "Starting the year with a plan? Short, spaced sessions are likely to beat one long cram.",
        "Re-reading notes and calling it revision.", "Close the book and write what you remember.",
        "Which is likely to help memory more?", ["Three 20-minute quizzes on different days", "One hour of highlighting"], 0, "Recalling and spacing both help.", ["exam-skills", "as"]],
      ["Binary to hex in one step", "Split the byte into two groups of four bits. Each group becomes one hex digit.",
        "Grouping from the left when bits are missing.", "Pad with zeros on the left first.",
        "1010 1111 in hex is…", ["AF", "FA"], 0, "1010 is A and 1111 is F.", ["ch-01", "as/s1-1"]],
      ["Logic circuits: add the middle columns", "Add a truth table column for each gate before the final output.",
        "Working out the output in your head.", "Label each gate output on the diagram.",
        "A AND (NOT B), with A = 1 and B = 1, gives…", ["1", "0"], 1, "NOT B is 0, and 1 AND 0 is 0.", ["ch-10", "as/s3-2"]],
      ["Which loop?", "Use FOR when the number of repeats is known. WHILE checks before the body; REPEAT checks after it.",
        "Using FOR to wait for valid input.", "Ask whether the body must run at least once.",
        "Which loop always runs its body at least once?", ["WHILE", "REPEAT … UNTIL"], 1, "Its condition is tested at the end.", ["ch-08", "as/s11-2"]],
      ["Why your video arrives in pieces", "In packet switching, data is split into packets that may take different routes and be reassembled.",
        "Saying packets arrive in order.", "Mention packet numbers and reordering.",
        "What helps the receiver put packets back in order?", ["The packet number", "The IP address alone"], 0, "The header carries the sequence number.", ["ch-02", "a-level/s14-2"]],
      ["Valid is not the same as correct", "Validation checks data is reasonable. Verification checks it was copied accurately.",
        "Saying validation makes sure data is true.", "Give a check by name, such as a range check.",
        "Typing a password twice is…", ["Validation", "Verification"], 1, "It checks the two entries match.", ["ch-07", "as/s6-2"]],
      ["Answer the context, not just the term", "If the question is about a school library, your points will usually need to mention it.",
        "Writing a textbook definition and stopping.", "Name something from the scenario in each point.",
        "Brand names such as a particular search engine usually…", ["Earn credit", "Do not earn credit"], 1, "Describe the type of hardware or software instead.", ["exam-skills", "as"]],
      ["Off by one", "Check the first and last index of an array before writing the loop.",
        "Assuming every array starts at 0.", "Read the DECLARE line.",
        "ARRAY[1:10] holds how many elements?", ["10", "9"], 0, "Both 1 and 10 are included.", ["ch-08", "as/s10-2"]],
      ["Choosing a primary key", "A primary key identifies each record uniquely.",
        "Choosing a name, which two people may share.", "Look for, or add, an ID field.",
        "Best primary key for students?", ["Surname", "StudentID"], 1, "IDs are designed to be unique.", ["ch-09", "as/s8-1"]],
      ["Spot the fake login", "Phishing uses a message to trick you. Pharming redirects you to a fake site, even from a correct address.",
        "Describing both as 'a fake email'.", "Say how the victim reaches the fake site.",
        "Malicious code sends your correct web address to a fake site. This is…", ["Phishing", "Pharming"], 1, "The redirect happens without a lure to click.", ["ch-05", "as/s6-1"]],
      ["RAM or ROM?", "RAM is volatile and holds what is in use. ROM keeps its contents without power.",
        "Calling RAM permanent storage.", "Use the words volatile and non-volatile.",
        "The start-up instructions are usually held in…", ["ROM", "RAM"], 0, "They must survive power off.", ["ch-03", "as/s3-1"]],
      ["Compiler or interpreter?", "A compiler translates the whole program first. An interpreter translates and runs it a line at a time.",
        "Saying one is always better.", "Match it to the job: developing or distributing.",
        "While debugging, which may be more convenient?", ["Interpreter", "Compiler"], 0, "It stops where the error occurs.", ["ch-04", "as/s5-2"]],
      ["Smaller files, at what cost?", "Lossless compression can rebuild the original exactly. Lossy compression removes some data for good.",
        "Using lossy for a program file.", "Ask whether every bit must survive.",
        "Best for source code?", ["Lossy", "Lossless"], 1, "Losing data would break the program.", ["ch-01", "as/s1-3"]]
    ]
  };

  const KEY = "site.tip", COURSE = { "ig-econ": "IGCSE Economics", "a-econ": "A-Level Economics", "ig-cs": "IGCSE Computer Science", "a-cs": "A-Level Computer Science" };
  const root = new URL("../", document.currentScript.src).href;
  const esc = (s) => String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
  const now = new Date();
  const day = Math.round((Date.UTC(now.getFullYear(), now.getMonth(), now.getDate()) - Date.UTC(...START)) / 864e5);
  const stamp = `${now.getFullYear()}-${now.getMonth() + 1}-${now.getDate()}`;
  let dlg, email = null;

  // A signed-in answer counts once a day towards points and quests (rewards.js). Kept on this device too, per account.
  function record() {
    if (!email) return;
    const d = `${now.getFullYear()}-${String(now.getMonth() + 1).padStart(2, "0")}-${String(now.getDate()).padStart(2, "0")}`;
    try {
      const k = `site.tip.days:${email}`, days = JSON.parse(localStorage.getItem(k) || "[]");
      if (!days.includes(d)) localStorage.setItem(k, JSON.stringify([...days, d]));
    } catch (e) {}
    window.Site.sb?.from("tip_answers").upsert({ email, day: d }, { onConflict: "email,day", ignoreDuplicates: true }).then(() => {});
    document.dispatchEvent(new CustomEvent("tip-answered", { detail: d }));
  }

  const PREF = "site.tip.course", ALL = Object.keys(COURSE);
  const get = (k) => { try { return localStorage.getItem(k); } catch (e) { return null; } };
  const put = (k, v) => { try { localStorage.setItem(k, v); } catch (e) {} };

  // The account's own subjects (or the ones it has asked for); visitors and new accounts have none yet.
  async function account() {
    let me = null;
    try { me = await Promise.race([window.Site.whoami(), new Promise((r) => setTimeout(r, 10000))]); } catch (e) {}
    email = (me && me.email) || null;
    const own = (me && me.subjects) || [], asked = (me && me.requested) || [];
    return { signedIn: !!me, mine: (own.length ? own : asked).filter((c) => COURSE[c]) };
  }

  // Only ever one of the account's subjects. The page you are on wins, then your last choice. null means "ask".
  function pickCourse(mine) {
    const here = (location.pathname.match(/\/(ig-econ|ig-cs|a-econ|a-cs)\//) || [])[1], saved = get(PREF);
    const allowed = mine.length ? mine : ALL;
    if (allowed.includes(here)) return here;
    if (allowed.includes(saved)) return saved;
    return mine.length ? mine[((day % mine.length) + mine.length) % mine.length] : null;
  }

  function show(label, accent, html) {
    const date = now.toLocaleDateString("en-GB", { weekday: "short", day: "numeric", month: "long" });
    dlg?.remove();
    dlg = document.createElement("dialog");
    dlg.className = "tip-pop";
    if (accent) dlg.dataset.accent = accent;
    dlg.setAttribute("aria-label", label);
    dlg.innerHTML = `<div class="tip-head"><span>Daily tip · ${esc(date)}</span><button type="button" class="tip-x" aria-label="Close">✕</button></div><div class="tip-body">${html}</div><div class="tip-foot"><button type="button" class="tip-done">Close</button></div>`;
    dlg.addEventListener("click", (e) => { if (e.target === dlg || e.target.closest(".tip-x, .tip-done")) dlg.close(); });
    document.body.appendChild(dlg);
    dlg.showModal();
  }

  function ask(mine) {
    show("Choose your subject", "", `<h2>What do you study or teach?</h2><p>Your tips will match it.</p>
      <div class="tip-opts">${ALL.map((c) => `<button type="button" data-course="${c}">${COURSE[c]}</button>`).join("")}</div>`);
    dlg.querySelectorAll("[data-course]").forEach((b) => b.addEventListener("click", () => {
      put(PREF, b.dataset.course);
      build(b.dataset.course, mine);
    }));
  }

  function build(course, mine) {
    const list = TIPS[course.endsWith("cs") ? "cs" : "econ"];
    const [title, tip, mistake, fix, q, opts, right, why, paths] = list[((day % list.length) + list.length) % list.length];
    const choices = mine.length ? mine : ALL;
    const subject = choices.length > 1
      ? `<select class="tip-subject" aria-label="Subject for tips">${choices.map((c) => `<option value="${c}"${c === course ? " selected" : ""}>${COURSE[c]}</option>`).join("")}</select>`
      : COURSE[course];
    show(title, { "ig-econ": "amber", "a-econ": "plum", "ig-cs": "teal", "a-cs": "indigo" }[course],
      `<p class="tip-kicker">${subject} · 40 seconds</p><h2>${esc(title)}</h2><p>${esc(tip)}</p>
      <div class="tip-pair"><p class="tip-box tip-bad"><b>✕ Common mistake</b>${esc(mistake)}</p><p class="tip-box tip-good"><b>✓ Try this</b>${esc(fix)}</p></div>
      <p class="tip-q"><span>Quick check</span>${esc(q)}</p><div class="tip-opts">${opts.map((o, i) => `<button type="button" data-i="${i}">${esc(o)}</button>`).join("")}</div>
      <p class="tip-why" aria-live="polite"></p>
      <a class="tip-link" href="${root}${course}/${paths[course.startsWith("ig") ? 0 : 1]}/">Open the lessons for this topic →</a>`);
    dlg.querySelector(".tip-subject")?.addEventListener("change", (e) => {
      put(PREF, e.target.value);
      build(e.target.value, mine);
      dlg.querySelector(".tip-subject").focus();
    });
    dlg.querySelectorAll("[data-i]").forEach((b) => b.addEventListener("click", () => {
      dlg.querySelectorAll("[data-i]").forEach((x) => x.removeAttribute("aria-pressed"));
      b.setAttribute("aria-pressed", "true");
      record();
      dlg.querySelector(".tip-why").textContent = (Number(b.dataset.i) === right ? "Yes. " : "Not quite. ") + why;
    }));
  }

  // Opens by itself once a day, and only for a signed-in account.
  async function open(auto) {
    const { signedIn, mine } = await account();
    const mark = `${stamp}|in`;
    if (auto && (!signedIn || get(KEY) === mark)) return;
    // Never on top of another popup; try again on the next page instead.
    if (auto && document.querySelector("dialog[open]")) return;
    const course = pickCourse(mine);
    if (course) build(course, mine); else ask(mine);
    if (signedIn) put(KEY, mark);
  }

  const foot = document.querySelector("footer.site p");
  if (foot) {
    const b = document.createElement("button");
    b.type = "button";
    b.className = "tip-open";
    b.textContent = "Daily tip";
    b.addEventListener("click", () => open(false));
    foot.append(" · ", b);
  }

  // Email sign-up and password links are left alone. Other #s (dashboard tabs) still get the tip.
  if (!location.hash.includes("type=")) setTimeout(() => open(true), 800);
  // Signing in does not always load a new page (the admin stays on Profile), so watch for it too.
  // The delay lets the page move on first, and Supabase must not be called from inside this callback.
  window.Site?.sb?.auth.onAuthStateChange?.((event) => { if (event === "SIGNED_IN") setTimeout(() => open(true), 1500); });
})();
