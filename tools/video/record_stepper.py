#!/usr/bin/env python3
"""Turn a lesson's Next-button stepper into a clean screen clip, no manual recording.

    tools/video/.venv/bin/python tools/video/record_stepper.py <lesson-folder> "<out name>"

Needs a local server on docs/ (python3 -m http.server 8765 --bind 127.0.0.1 in docs/) and Chrome.
Edit PLAN for the lesson: the tab to open, the clip rectangle (CSS px), and how long each step shows.
"""
import subprocess, sys, tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent.parent / "Media" / "Social Videos"
PLAN = dict(tab="Watch", next="#btnNext", counter="#stepCounter",
            clip=dict(x=16, y=552, width=508, height=766),
            start_hold=15.0,                     # still of step 0 (green highlights are drawn over it later)
            slow_steps=6, slow_secs=1.0,         # first presses shown one by one
            fast_every=4, fast_secs=0.35,        # then fast-forward
            end_hold=4.5)


def main(lesson, name):
    with tempfile.TemporaryDirectory() as t, sync_playwright() as p:
        t = Path(t)
        b = p.chromium.launch(channel="chrome")
        pg = b.new_page(viewport={"width": 540, "height": 960}, device_scale_factor=2)
        pg.add_init_script("try{sessionStorage.setItem('pubcta',1)}catch(e){}")   # no sample-lesson pop-up
        pg.goto(f"http://127.0.0.1:8765/artifacts/{lesson}/index.html"); pg.wait_for_timeout(1500)
        pg.get_by_role("tab", name=PLAN["tab"]).click(); pg.wait_for_timeout(800)
        pg.add_style_tag(content="#pub-cta,.toc,.toc-btn,.toc-fab,[class*=toc]{display:none!important}")   # clean frame: no pop-up or floating menu
        pg.evaluate("document.querySelectorAll('body *').forEach(e=>{if(getComputedStyle(e).position==='fixed')e.style.display='none'})")
        pg.mouse.move(5, 5)
        total = int(pg.inner_text(PLAN["counter"]).split("/")[1]) - 1   # step 1 of N is the start
        shots = []

        def snap(secs):
            f = t / f"{len(shots):03d}.png"; pg.screenshot(path=f, full_page=True, clip=PLAN["clip"]); shots.append((f, secs))

        pg.wait_for_timeout(300); snap(PLAN["start_hold"])
        done = 0
        while done < total:
            slow = done < PLAN["slow_steps"]
            n = 1 if slow else min(PLAN["fast_every"], total - done)
            for _ in range(n):
                pg.click(PLAN["next"]); done += 1; pg.wait_for_timeout(80)
            pg.wait_for_timeout(450 if slow else 150)
            snap(PLAN["slow_secs"] if slow else PLAN["fast_secs"])
        shots[-1] = (shots[-1][0], PLAN["end_hold"])
        b.close()
        lst = t / "list.txt"
        lst.write_text("".join(f"file '{f}'\nduration {d}\n" for f, d in shots) + f"file '{shots[-1][0]}'\n")
        out = ROOT / f"{name}.mp4"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-vf", "fps=30,format=yuv420p",
                        "-c:v", "libx264", "-crf", "16", out], check=True)
        print(out, f"{sum(d for _, d in shots):.1f}s", f"{len(shots)} stills")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
