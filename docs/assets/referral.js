// Refer a friend: the account's own invite link and any free months it has earned. The same call records who invited a
// new account. Everything lives on the account, so it is the same on every device.
(function () {
  const esc = (s) => String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/"/g, "&quot;");
  const link = (code) => `${new URL(window.Site.base, location.href).href}?ref=${encodeURIComponent(code)}`;

  async function load() {
    let ref = null;
    try { ref = JSON.parse(localStorage.getItem("site.ref") || "null")?.code || null; } catch (e) {}
    const { data, error } = await window.Site.sb.rpc("referral_me", ref ? { _code: ref } : {});
    if (error) return null;
    // A Share badge earned before it was saved to the account moves across once.
    try {
      if (localStorage.getItem("site.shared")) {
        if (!data.shared) { await window.Site.sb.rpc("mark_shared"); data.shared = true; }
        localStorage.removeItem("site.shared");
      }
    } catch (e) {}
    return data;
  }

  async function mount(me) {
    const el = document.getElementById("refer-root");
    if (!el || !me || me.is_admin) return;
    const r = await load();
    if (!r) return;
    const url = link(r.code);
    const rewards = r.rewards.map((w) => `<li>${w.kind === "code"
      ? `One free month: code <b>${esc(w.code)}</b>. Enter it at checkout on a monthly plan. It works once.`
      : "One free month: your next payment was moved back a month."}</li>`).join("");
    el.innerHTML = `<section class="card block"><h3>Refer a friend</h3>
      <p>Share your link. When someone new joins through it and pays for a plan, you get one month free.</p>
      <form class="inline" onsubmit="return false"><label>Your link<input readonly value="${esc(url)}"></label>
      <button type="button" class="btn" data-copy>Copy link</button><p class="msg" aria-live="polite" hidden></p></form>
      <p class="hint">Your code is <b>${esc(r.code)}</b>. <a class="lnk" href="${window.Site.base}terms/">Terms apply</a>.</p>
      ${rewards ? `<ul>${rewards}</ul>` : ""}</section>`;
    el.querySelector("[data-copy]").addEventListener("click", async () => {
      const msg = el.querySelector(".msg");
      msg.hidden = false;
      try { await navigator.clipboard.writeText(url); msg.textContent = "Link copied."; }
      catch (e) { el.querySelector("input").select(); msg.textContent = "Press copy to take the selected link."; return; }
      window.Site.sb.rpc("mark_shared");
    });
  }

  window.Referral = { load, link, mount };
})();
