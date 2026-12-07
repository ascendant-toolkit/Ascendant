const KEY = "ck-9-1", boxes = $$(".ck input");
let saved = [];
try { saved = JSON.parse(localStorage.getItem(KEY)) || []; } catch (e) {}
const update = () => {
  $("#count").textContent = boxes.filter((b) => b.checked).length + " of " + boxes.length + " ticked";
  try { localStorage.setItem(KEY, JSON.stringify(boxes.map((b) => b.checked))); } catch (e) {}
};
boxes.forEach((b, i) => { b.checked = !!saved[i]; b.addEventListener("change", update); });
$("#reset").addEventListener("click", () => { boxes.forEach((b) => (b.checked = false)); update(); });
$("#print").addEventListener("click", () => window.print());
update();
