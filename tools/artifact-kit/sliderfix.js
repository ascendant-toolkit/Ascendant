// Some Chrome sessions stop driving a range slider's thumb with a real mouse, although the pointer events
// still arrive. For mouse input, move the thumb here instead. Touch, pen and keyboard stay native.
(function () {
  if (window.__sliderFix) return;
  window.__sliderFix = 1;
  addEventListener("pointerdown", (e) => {
    const r = e.target;
    if (!(r instanceof HTMLInputElement) || r.type !== "range" || r.disabled || e.pointerType !== "mouse" || e.button !== 0) return;
    e.preventDefault(); // no native drag, so it cannot fight this one
    r.focus({ preventScroll: true });
    r.setPointerCapture(e.pointerId);
    const min = parseFloat(r.min) || 0, max = r.max === "" ? 100 : parseFloat(r.max);
    const step = r.step === "any" ? 0 : parseFloat(r.step) || 1;
    const set = (ev) => {
      const b = r.getBoundingClientRect(), pad = 8; // half the thumb, so the ends line up with the native slider
      const f = Math.max(0, Math.min(1, (ev.clientX - b.left - pad) / (b.width - 2 * pad)));
      let v = min + f * (max - min);
      if (step) v = min + Math.round((v - min) / step) * step;
      v = +Math.max(min, Math.min(max, v)).toFixed(10);
      if (String(v) !== r.value) { r.value = v; r.dispatchEvent(new Event("input", { bubbles: true })); }
    };
    const up = () => {
      r.removeEventListener("pointermove", set);
      r.removeEventListener("pointerup", up);
      r.removeEventListener("pointercancel", up);
      r.dispatchEvent(new Event("change", { bubbles: true }));
    };
    set(e);
    r.addEventListener("pointermove", set);
    r.addEventListener("pointerup", up);
    r.addEventListener("pointercancel", up);
  }, true);
})();
