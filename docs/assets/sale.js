// Shows the sale banner while a sale window that has Paddle discount ids is running (dates are UTC, set in site_data.SALE).
(function () {
  const el = document.getElementById("sale-banner");
  if (!el) return;
  let d;
  try { d = JSON.parse(el.dataset.sale); } catch (e) { return; }
  const today = new Date().toISOString().slice(0, 10);
  const w = (d.wins || []).find((x) => x.until >= today);
  if (!w) return;
  const names = Object.keys(w.ids).map((k) => d.names[k] || k);
  const list = names.length >= Object.keys(d.names).length ? "All" : names.length > 1 ? names.slice(0, -1).join(", ") + " and " + names.slice(-1) : names[0];
  const end = new Date(w.until + "T00:00:00Z").toLocaleDateString("en-GB", { day: "numeric", month: "long", year: "numeric", timeZone: "UTC" });
  el.querySelector("b").textContent = w.pct + "% off";
  el.querySelector("span").textContent = list + " plans until " + end + ", discount applied automatically at checkout.";
  el.hidden = false;
})();
