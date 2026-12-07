// Join a class with a teacher's code (/join/?code=XXXX). Signed out: make a free student account with the code.
// Signed-in student: join the class straight away. Either way they land on their dashboard.
(function () {
  const S = window.Site, root = document.getElementById("join-root");
  if (!root) return;
  const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const clean = (c) => String(c || "").toUpperCase().replace(/[^A-Z0-9]/g, "");
  const say = (el, text, ok) => { el.textContent = text; el.className = "msg " + (ok ? "ok" : "err"); el.hidden = !text; };
  const errText = (e) => String(e?.message || e).replace(/^.*?:\s*(?=[A-Z])/, "");
  if (!S || !S.configured) { root.innerHTML = "<p>Accounts are not switched on yet.</p>"; return; }

  function codeForm(code, note) {
    root.innerHTML = `<form id="f-code" class="joinform">${note ? `<p class="msg err">${esc(note)}</p>` : ""}
      <label>Class code<input name="code" value="${esc(code)}" maxlength="12" autocomplete="off" autocapitalize="characters" required style="text-transform:uppercase;letter-spacing:.12em"></label>
      <button class="btn" type="submit">Continue</button></form>`;
    root.querySelector("#f-code").addEventListener("submit", (e) => { e.preventDefault(); go(clean(e.target.code.value)); });
  }

  async function go(code) {
    if (!code) return codeForm("");
    history.replaceState(null, "", "?code=" + code);
    const { data: c, error } = await S.sb.rpc("join_preview", { _code: code });
    if (error) return codeForm(code, "Could not check the code. Try again in a moment.");
    if (!c) return codeForm(code, "That code was not found. Check it with your teacher.");
    if (!c.open) return codeForm(code, "This class is not taking new students right now. Ask your teacher.");
    const what = `<p class="kicker">You are joining</p><h2 style="margin:4px 0 2px">${esc(c.class)}</h2><p class="hint">with ${esc(c.teacher || "your teacher")}</p>`;
    const me = (await S.session()) ? await S.whoami(true) : null;

    if (me) {
      if (me.is_admin || me.is_teacher || me.is_school_teacher) {
        root.innerHTML = what + `<p class="msg err">You are signed in with a teacher account. Students join with their own account.</p>`;
        return;
      }
      root.innerHTML = what + `<p>Signed in as <b>${esc(me.login || me.email)}</b>.</p><p><button class="btn" id="joinbtn">Join this class</button></p><p class="msg" hidden></p>`;
      root.querySelector("#joinbtn").addEventListener("click", async (ev) => {
        ev.target.disabled = true;
        const { error: e } = await S.sb.rpc("join_class", { _code: code });
        if (e) { ev.target.disabled = false; return say(root.querySelector(".msg"), errText(e), false); }
        location.href = S.base + "dashboard/";
      });
      return;
    }

    root.innerHTML = what + `<form id="f-join" class="joinform" style="margin-top:14px">
        <label>Your name<input name="name" autocomplete="name" maxlength="80" required></label>
        <label>Email<input name="email" type="email" autocomplete="email" maxlength="254" required></label>
        <label>Choose a password <span class="hint">(at least 8 characters)</span><input name="password" type="password" autocomplete="new-password" minlength="8" required></label>
        <button class="btn" type="submit">Create my account and join</button><p class="msg" hidden></p>
        <p class="hint">Free. Your teacher sees your name, your topic test and assessment scores, your lesson progress and your homework.
          Lessons beyond the free samples open with a student plan.</p>
        <p class="hint">Already have an account? <a class="lnk" id="signin" href="${S.profileUrl}">Sign in</a> and you come back here to join.</p></form>`;
    root.querySelector("#signin").addEventListener("click", () => { try { sessionStorage.setItem("site.next", location.href); } catch (e) {} });
    root.querySelector("#f-join").addEventListener("submit", async (e) => {
      e.preventDefault();
      const f = e.target, m = f.querySelector(".msg"), b = f.querySelector("button");
      const email = f.email.value.trim().toLowerCase(), password = f.password.value;
      b.disabled = true; say(m, "Creating your account…", true);
      const { error: e1 } = await S.sb.rpc("join_signup", { _code: code, _name: f.name.value, _email: email, _password: password });
      if (e1) { b.disabled = false; return say(m, errText(e1), false); }
      const { error: e2 } = await S.sb.auth.signInWithPassword({ email, password });
      if (e2) { b.disabled = false; return say(m, "Your account is ready. Sign in with your email and password.", true); }
      location.href = S.base + "dashboard/";
    });
  }

  go(clean(new URLSearchParams(location.search).get("code")));
})();
