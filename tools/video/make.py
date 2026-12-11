#!/usr/bin/env python3
"""Render an Ascendant social video from a spec in wide, square and vertical formats.

    tools/video/.venv/bin/python tools/video/make.py tools/video/specs/<spec>.json [wide square vertical]

Paths in a spec are relative to the 'Media/Social Videos' folder (git-ignored). The contact
email lives in 'Media/Social Videos/local.json' ({"email": "..."}), never in the repo.
"""
import json, subprocess, sys, tempfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent / "Media" / "Social Videos"
B = json.loads((HERE / "brand.json").read_text())
LOCAL = json.loads((ROOT / "local.json").read_text()) if (ROOT / "local.json").exists() else {}
C = {k: tuple(v) if isinstance(v, list) else v for k, v in B["colors"].items()}
FPS = B["fps"]

# box = area a screen recording is fitted into (w, h, top); cap = caption pill (font, y, height)
FORMATS = {
    "wide":     dict(W=1920, H=1080, box=(1840, 950, 20),  cap=(44, 934, 96), fg_dy=0),
    "square":   dict(W=1080, H=1080, box=(1040, 880, 20),  cap=(38, 956, 84), fg_dy=0),
    "vertical": dict(W=1080, H=1920, box=(1040, 900, 410), cap=(38, 1340, 84), fg_dy=-100),
}


def sh(*cmd):
    subprocess.run([str(c) for c in cmd], check=True)


def dur(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                       capture_output=True, text=True, check=True)
    return float(r.stdout)


def font(kind, size, bold=False):
    return ImageFont.truetype(B["fonts"][kind], size, index=1 if bold else 0) if kind == "body" else ImageFont.truetype(B["fonts"][kind], size)


def caption_png(text, f, out, y=None):
    size, y0, h = f["cap"]; W, H = f["W"], f["H"]
    if y is not None: y0 = y
    ft = font("heading", size)
    while ft.getlength(text) + 80 > W - 40:
        size -= 2; ft = font("heading", size)
    w = int(ft.getlength(text)) + 80
    im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im)
    d.rounded_rectangle(((W - w) // 2, y0, (W + w) // 2, y0 + h), radius=h // 2, fill=C["pill"])
    d.text((W / 2, y0 + h / 2), text, font=ft, fill=C["white"], anchor="mm")
    im.save(out)


def outro_pngs(name, tmp, minimal=False, logo_mode=False):
    W, H = name_f = FORMATS[name]["W"], FORMATS[name]["H"]
    o = B["outro"]; email = LOCAL.get("email", "")
    layers = [Image.new("RGBA", (W, H)) for _ in range(3)]
    d = [ImageDraw.Draw(i) for i in layers]
    cx = W / 2
    if name == "wide":
        y_head, y_sub, y_url, sub_lines = 330, [430], 580, [" ".join(o["sub"])]
        hs, ss, us, rows_y, email_y, cols = 104, 42, 100, [790, 850], 930, 2
    else:
        vert = name == "vertical"
        y_head, y_sub, y_url = (560, [650, 700], 850) if vert else (290, [375, 425], 550)
        sub_lines = o["sub"]; hs, ss, us = 78, 38, 82
        rows_y = [1000 + 66 * i for i in range(4)] if vert else [700 + 58 * i for i in range(4)]
        email_y = 1290 if vert else 950; cols = 1
    d[0].text((cx, y_head), o["headline"], font=font("heading", hs), fill=C["white"], anchor="mm")
    for y, t in zip(y_sub, sub_lines):
        d[0].text((cx, y), t, font=font("body", ss), fill=C["soft"], anchor="mm")
    if logo_mode:
        from cover import logo
        fw = ImageFont.truetype("/System/Library/Fonts/Supplemental/Georgia Bold.ttf", 100)
        ls = 118; tw = d[1].textlength("Ascendant", font=fw); x0 = (W - (ls + 26 + tw)) / 2
        logo(d[1], x0, y_url - ls / 2, ls)
        d[1].text((x0 + ls + 26, y_url), "Ascendant", font=fw, fill=C["white"], anchor="lm")
    else:
        fu = font("body", us, True)
        l, t, r, b = d[1].textbbox((cx, y_url), B["url"], font=fu, anchor="mm")
        d[1].rounded_rectangle((l - 50, t - 34, r + 50, b + 34), radius=24, outline=C["green"], width=4, fill=(10, 22, 34, 170))
        d[1].text((cx, y_url), B["url"], font=fu, fill=C["green"], anchor="mm")
    fb, fr = font("body", 38, True), font("body", 38)
    socials = [] if minimal else B["socials"]
    groups = [socials[i:i + cols] for i in range(0, len(socials), cols)]
    for y, grp in zip(rows_y, groups):
        widths = [d[2].textlength(p + "  ", font=fb) + d[2].textlength(h, font=fr) for p, h in grp]
        x = (W - (sum(widths) + 70 * (len(grp) - 1))) / 2
        for (p, h), w in zip(grp, widths):
            d[2].text((x, y), p + "  ", font=fb, fill=C["white"], anchor="lm")
            d[2].text((x + d[2].textlength(p + "  ", font=fb), y), h, font=fr, fill=C["soft"], anchor="lm")
            x += w + 70
    if logo_mode:   # full address as plain text under the socials, then the email, same size
        ly = {"vertical": 1290, "square": 950, "wide": 920}[name]
        d[2].text((cx, ly), "https://" + B["url"], font=fr, fill=C["green"], anchor="mm")
        email_y = ly + 60
    if email and not minimal:
        d[2].text((cx, email_y), email, font=fr, fill=C["white"], anchor="mm")
    paths = []
    for i, im in enumerate(layers):
        p = tmp / f"outro_{name}_{i}.png"; im.save(p); paths.append(p)
    return paths


def pain_png_layers(p, name, tmp):
    """Tag chip plus one transparent layer per line, so lines can fade in one after another."""
    f = FORMATS[name]; W, H = f["W"], f["H"]; k = min(W, H) / 1080
    from cover import wrap
    hexc = p.get("color", "#ff7a70").lstrip("#"); accent = tuple(int(hexc[i:i + 2], 16) for i in (0, 2, 4)) + (255,)
    ft = ImageFont.truetype("/System/Library/Fonts/Supplemental/Georgia Bold.ttf", int(98 * k))
    fr = ImageFont.truetype("/System/Library/Fonts/Supplemental/Georgia.ttf", int(88 * k))
    max_w = min(W - 140 * k, 940 * k if name != "wide" else 1300)
    items = p["lines"]; last = len(items) - 1
    wrapped = [wrap(t, ft if i == last else fr, max_w) for i, t in enumerate(items)]
    lh, gap = 120 * k, 72 * k
    total = sum(len(w) * lh for w in wrapped) + gap * last
    y = H / 2 - total / 2 + 60 * k
    paths = []
    chip = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(chip)
    fc = font("body", int(40 * k), True); tag = p.get("tag", "THE PAIN").upper()
    l, t, r, b = d.textbbox((W / 2, y - 150 * k), tag, font=fc, anchor="mm")
    d.rounded_rectangle((l - 36 * k, t - 18 * k, r + 36 * k, b + 18 * k), radius=40 * k, fill=accent)
    d.text((W / 2, y - 150 * k), tag, font=fc, fill=(23, 32, 42, 255), anchor="mm")
    pc = tmp / f"pain_{name}_tag.png"; chip.save(pc); paths.append(pc)
    for i, lines in enumerate(wrapped):
        im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im)
        for ln in lines:
            d.text((W / 2, y), ln, font=ft if i == last else fr, fill=accent if i == last else C["white"], anchor="mm")
            y += lh
        y += gap
        pp = tmp / f"pain_{name}_{i}.png"; im.save(pp); paths.append(pp)
    return paths


def pain_segment(p, name, tmp, globe):
    f = FORMATS[name]; W, H = f["W"], f["H"]; sec = p.get("seconds", 11)
    layers = pain_png_layers(p, name, tmp)
    first, step = p.get("first", 1.3), p.get("step", 2.4)
    ins = ["-loop", "1", "-i", globe]
    for lp in layers:
        ins += ["-loop", "1", "-t", sec, "-i", lp]
    fc = [f"[0:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},gblur=sigma=22,eq=brightness=-0.3,"
          f"zoompan=z='1+0.0006*on':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={int(sec * FPS)}:s={W}x{H}:fps={FPS},format=yuv420p[v0]"]
    for i in range(len(layers)):
        t0 = 0.4 if i == 0 else first + (i - 1) * step
        fc.append(f"[{i + 1}:v]format=rgba,fade=t=in:st={t0:.2f}:d=0.45:alpha=1[l{i}]")
        fc.append(f"[v{i}][l{i}]overlay=x=0:y='34*max(0,1-(t-{t0:.2f})/0.45)':format=auto[v{i + 1}]")
    out = tmp / f"{name}_pain.mp4"
    sh("ffmpeg", "-y", "-v", "error", *ins, "-filter_complex", ";".join(fc), "-map", f"[v{len(layers)}]",
       "-t", sec, "-an", "-pix_fmt", "yuv420p", "-c:v", "libx264", "-crf", "18", out)
    return out


def _hexc(h, a=255):
    h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (a,)


def _ease(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)


def journey_segment(j, name, tmp, globe):
    """Animated climb (the About page's mountain): path draws stop by stop, flag at the top,
    with a pain / fix / outcome caption under it that changes at each stop."""
    from cover import wrap
    f = FORMATS[name]; W, H = f["W"], f["H"]; sec = j.get("seconds", 11)
    stages = j["stages"]
    HILL = [(0, 200), (95, 95), (135, 130), (220, 35), (320, 165), (320, 200)]
    PATH = [(20, 188), (80, 165), (110, 135), (160, 125), (195, 82), (220, 38)]
    STOPS = [(80, 165), (160, 125), (195, 82)]
    sc = min(W * 0.88 / 320, H * 0.44 / 200); ss = 2
    mw, mh = 320 * sc, 200 * sc; mx, my = (W - mw) / 2, H * (0.22 if name != "wide" else 0.06)
    bg = Image.open(globe).convert("RGB")
    k = max(W / bg.width, H / bg.height); bg = bg.resize((int(bg.width * k) + 1, int(bg.height * k) + 1))
    bg = bg.crop(((bg.width - W) // 2, (bg.height - H) // 2, (bg.width - W) // 2 + W, (bg.height - H) // 2 + H))
    from PIL import ImageFilter, ImageEnhance
    bg = ImageEnhance.Brightness(bg.filter(ImageFilter.GaussianBlur(22))).enhance(.32).convert("RGBA")
    # cumulative path length
    seg = [((PATH[i][0] - PATH[i - 1][0]) ** 2 + (PATH[i][1] - PATH[i - 1][1]) ** 2) ** .5 for i in range(1, len(PATH))]
    cum = [0]
    for q in seg: cum.append(cum[-1] + q)
    total = cum[-1]; stop_at = [cum[1], cum[3], cum[4]]          # path length at each numbered stop
    # timeline (seconds): reach time of each stop, then the flag
    t_stop = [j.get("t1", 1.6), j.get("t2", 4.8), j.get("t3", 7.8)]; t_flag = j.get("t_flag", 9.0)
    keys = [(0.5, 0.0)] + [(t, l) for t, l in zip(t_stop, stop_at)] + [(t_flag, total)]

    def drawn(t):
        for (t0, l0), (t1, l1) in zip(keys, keys[1:]):
            if t < t1: return l0 + (l1 - l0) * _ease((t - t0) / (t1 - t0)) if t > t0 else l0
        return total

    def point_at(L):
        for i in range(1, len(cum)):
            if L <= cum[i]:
                u = (L - cum[i - 1]) / seg[i - 1]
                return (PATH[i - 1][0] + (PATH[i][0] - PATH[i - 1][0]) * u, PATH[i - 1][1] + (PATH[i][1] - PATH[i - 1][1]) * u)
        return PATH[-1]

    pad = 30
    bw, bh = int(mw + 2 * pad), int(mh + 2 * pad)
    fnum = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", int(13 * sc * ss), index=1)
    ftag = font("body", int(40 * min(W, H) / 1080), True)
    fbig = ImageFont.truetype("/System/Library/Fonts/Supplemental/Georgia Bold.ttf", int(70 * min(W, H) / 1080))
    max_w = min(W - 140, 940 if name != "wide" else 1300)
    st_bounds = [(0.0, t_stop[1] - 0.2), (t_stop[1] - 0.2, t_stop[2] - 0.2), (t_stop[2] - 0.2, 99)]
    frames = tmp / f"{name}_journey"; frames.mkdir(exist_ok=True)
    for n in range(int(sec * FPS)):
        t = n / FPS
        L = Image.new("RGBA", (bw * ss, bh * ss)); d = ImageDraw.Draw(L)
        P = lambda x, y: ((x * sc + pad) * ss, (y * sc + pad) * ss)
        a = int(255 * _ease(t / 0.8))
        d.polygon([P(*p) for p in HILL], fill=(255, 255, 255, int(a * 0.13)))
        cur = drawn(t); step = 12.0; x = 0.0
        while x < cur:
            e = min(x + 7.0, cur); (x0, y0), (x1, y1) = point_at(x), point_at(e)
            d.line([P(x0, y0), P(x1, y1)], fill=_hexc("#34d37a"), width=int(2.6 * sc * ss))
            x += step
        for i, (sx, sy) in enumerate(STOPS):
            u = _ease((t - t_stop[i] + 0.25) / 0.35)
            if u <= 0: continue
            r = 11 * sc * ss * (0.6 + 0.4 * u) * (1 + 0.18 * max(0, 1 - abs(t - t_stop[i]) / 0.5))
            cx, cy = P(sx, sy); col = _hexc(stages[i]["color"])
            d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=col)
            d.text((cx, cy), str(i + 1), font=fnum, fill=(23, 32, 42, 255), anchor="mm")
        fu = _ease((t - t_flag) / 0.7)
        if fu > 0:
            d.line([P(220, 38), P(220, 38 - 30 * fu)], fill=(255, 255, 255, 255), width=int(2.4 * sc * ss))
            wf = 34 * fu
            d.polygon([P(220, 8), P(220 + wf, 8), P(220 + wf - 9 * fu, 17), P(220 + wf, 26), P(220, 26)], fill=(212, 135, 60, 255)) if fu > 0.15 else None
        L = L.resize((bw, bh), Image.LANCZOS)
        fr = bg.copy(); fr.alpha_composite(L, (int(mx - pad), int(my - pad)))
        for i, stg in enumerate(stages):
            t0, t1 = st_bounds[i]
            al = _ease((t - t0 - 0.25) / 0.35) * (1 - _ease((t - (t1 - 0.2)) / 0.3) if i < len(stages) - 1 else 1)
            if al <= 0: continue
            tl = Image.new("RGBA", (W, H)); td = ImageDraw.Draw(tl)
            y = my + mh + 70; col = _hexc(stg["color"])
            l_, t_, r_, b_ = td.textbbox((W / 2, y), stg["tag"].upper(), font=ftag, anchor="mm")
            td.rounded_rectangle((l_ - 34, t_ - 16, r_ + 34, b_ + 16), radius=36, fill=col)
            td.text((W / 2, y), stg["tag"].upper(), font=ftag, fill=(23, 32, 42, 255), anchor="mm")
            y += 100
            for ln in wrap(stg["text"], fbig, max_w):
                td.text((W / 2, y), ln, font=fbig, fill=C["white"], anchor="mm"); y += 88
            r_, g_, b_, a_ = tl.split(); tl.putalpha(a_.point(lambda v: int(v * al)))
            fr.alpha_composite(tl)
        fr.convert("RGB").save(frames / f"{n:04d}.png")
    out = tmp / f"{name}_journey.mp4"
    sh("ffmpeg", "-y", "-v", "error", "-framerate", FPS, "-i", frames / "%04d.png", "-pix_fmt", "yuv420p", "-c:v", "libx264", "-crf", "18", out)
    return out


def render(spec, name, out_dir, tmp):
    f = FORMATS[name]; W, H = f["W"], f["H"]; paper = "0x" + C["paper"][1:]
    bw, bh, top = f["box"]
    fit = (f"scale={bw}:{bh}:force_original_aspect_ratio=decrease,"
           f"pad={W}:{H}:(ow-iw)/2:{top}+({bh}-ih)/2:{paper},fps={FPS},format=yuv420p")
    segs, intro = [], None
    globe = ROOT / spec["globe"] if spec.get("globe") else None   # backdrop for the end card (and a non-wide intro)
    if spec.get("intro"):
        intro = ROOT / spec["intro"]
        # clean globe frame for backgrounds: a still from the spec ("globe": png) or the intro's first frames
        if not globe:
            globe = tmp / "globe.png"
            sh("ffmpeg", "-y", "-v", "error", "-ss", "0.1", "-i", intro, "-frames:v", "1", globe)
    cover_spec = spec.get("cover")
    if cover_spec:
        # The cover is the first frame, so apps that only let you pick a frame as the cover can still use it.
        from cover import cover
        png = tmp / f"{name}_cover.png"; s = tmp / f"{name}_cover.mp4"
        cover(cover_spec["category"], cover_spec["title"], cover_spec.get("subject", ""), name).save(png)
        sh("ffmpeg", "-y", "-v", "error", "-loop", "1", "-t", spec.get("cover_seconds", 1.2), "-i", png, "-vf",
           f"scale={W}:{H}:flags=lanczos,fps={FPS},format=yuv420p", "-an", "-c:v", "libx264", "-crf", "18", s)
        segs.append(s)
    if spec.get("journey"):
        if not globe:
            raise SystemExit('a "journey" section needs a "globe" image for its backdrop')
        segs.append(journey_segment(spec["journey"], name, tmp, globe))
    if spec.get("pain"):
        if not globe:
            raise SystemExit('a "pain" section needs a "globe" image for its backdrop')
        segs.append(pain_segment(spec["pain"], name, tmp, globe))
    if intro:
        s = tmp / f"{name}_intro.mp4"
        if name == "wide":
            fc = f"[0:v]scale={W}:{H}:flags=lanczos,fps={FPS},format=yuv420p"
        else:
            fc = (f"[1:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},gblur=sigma=25,eq=brightness=-0.25,"
                  f"loop=loop=400:size=1,fps={FPS}[bg];[0:v]scale={W}:-1[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2+({f['fg_dy']}):shortest=1,fps={FPS},format=yuv420p")
        sh("ffmpeg", "-y", "-v", "error", "-i", intro, "-i", globe, "-filter_complex", fc, "-an", "-c:v", "libx264", "-crf", "18", s)
        segs.append(s)
    for i, c in enumerate(spec["clips"]):
        s = tmp / f"{name}_clip{i}.mp4"
        # "captions": [{"text", "from", "to"}] show one at a time; a plain "caption" shows throughout
        tall = c.get("tall"); tall = tall if isinstance(tall, dict) else ({"h": 1260, "top": 70} if tall else None)
        tall_cap_y = tall.get("cap_y") if tall else None   # {"h", "top", "cap_y"} centres a tall clip and its caption
        caps = c.get("captions") or [{"text": c["caption"], "from": 0, "to": 999}]
        cpaths = []
        for j, cp in enumerate(caps):
            pth = tmp / f"{name}_cap{i}_{j}.png"; caption_png(cp["text"], f, pth, tall_cap_y if name == "vertical" else None); cpaths.append(pth)
        trim = f"trim=start={c.get('trim_start', 0)},setpts=(PTS-STARTPTS)/{c.get('speed', 1)}"
        cfit = fit; frame_box = (bw, bh, top)
        if tall and name == "vertical":   # portrait recording: use the height above the caption
            th, tt = tall["h"], tall["top"]; frame_box = (1040, th, tt)
            cfit = (f"scale=1040:{th}:force_original_aspect_ratio=decrease,"
                    f"pad={W}:{H}:(ow-iw)/2:{tt}+({th}-ih)/2:{paper},fps={FPS},format=yuv420p")
        ins, fcs, cur = [], [], "b0"
        if c.get("freeze_at") is not None:
            # still of the starting state, then the moving part, then a held last frame
            fa, ps, pe = c["freeze_at"], c.get("freeze_seconds", 3), c.get("hold_seconds", 4)
            end = f":end={c['trim_end']}" if c.get("trim_end") else ""
            fcs.append("[0:v]split=2[fa][fb]")
            fcs.append(f"[fa]trim=start={fa}:end={fa + 0.1},setpts=PTS-STARTPTS,fps={FPS},tpad=stop_mode=clone:stop_duration={ps}[f1]")
            fcs.append(f"[fb]trim=start={c.get('trim_start', 0)}{end},setpts=(PTS-STARTPTS)/{c.get('speed', 1)},fps={FPS},tpad=stop_mode=clone:stop_duration={pe}[f2]")
            fcs.append(f"[f1][f2]concat=n=2:v=1:a=0,{cfit}[b0]")
        else:
            fcs.append(f"[0:v]{trim},{cfit}[b0]")
        # green frames over parts of the recording, given in the recording's own pixels
        boxes = c.get("boxes", [])
        if boxes:
            pr = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", str(ROOT / c["file"])],
                                capture_output=True, text=True, check=True).stdout.strip().split(",")
            cw, ch = int(pr[0]), int(pr[1]); fbw, fbh, ftop = frame_box
            sf = min(fbw / cw, fbh / ch); dx = (W - cw * sf) / 2; dy = ftop + (fbh - ch * sf) / 2
            for n_, bx in enumerate(boxes):
                x, y, w, h = bx["x"] * sf + dx, bx["y"] * sf + dy, bx["w"] * sf, bx["h"] * sf
                fcs.append(f"[{cur}]drawbox=x={x:.0f}:y={y:.0f}:w={w:.0f}:h={h:.0f}:color=0x34d37a:t=7:"
                           f"enable='between(t,{bx['from']},{bx['to']})'[bx{n_}]")
                cur = f"bx{n_}"
        for j, (cp, pth) in enumerate(zip(caps, cpaths)):
            ins += ["-loop", "1", "-i", pth]
            fcs.append(f"[{j + 1}:v]format=rgba,fade=t=in:st={cp['from']}:d=0.3:alpha=1[c{j}]")
            fcs.append(f"[{cur}][c{j}]overlay=enable='between(t,{cp['from']},{cp['to']})':shortest=1:format=auto[b{j + 1}]")
            cur = f"b{j + 1}"
        lim = ["-t", c["seconds"]] if c.get("seconds") else []
        sh("ffmpeg", "-y", "-v", "error", "-i", ROOT / c["file"], *ins, "-filter_complex", ";".join(fcs), "-map", f"[{cur}]",
           *lim, "-an", "-pix_fmt", "yuv420p", "-c:v", "libx264", "-crf", "18", s)
        segs.append(s)
    card = spec.get("card")
    if card:
        s = tmp / f"{name}_card.mp4"; cap = tmp / f"{name}_capcard.png"
        caption_png(card["caption"], f, cap)
        m = card.get("trim_margin", 0.0)
        im = Image.open(ROOT / card["image"]); iw, ih = im.size
        crop = f"crop={int(iw * (1 - 2 * m))}:{ih}:{int(iw * m)}:0"
        sh("ffmpeg", "-y", "-v", "error", "-loop", "1", "-t", card.get("seconds", 6), "-i", ROOT / card["image"], "-loop", "1", "-i", cap,
           "-filter_complex", f"[0:v]{crop},scale={W if name != 'wide' else 1760}:-1,"
           f"pad={W}:{H}:(ow-iw)/2:(oh-ih)/2+({f['fg_dy']}):{paper},fps={FPS},format=yuv420p[a];"
           f"[1:v]format=rgba,fade=t=in:st=1:d=0.6:alpha=1[c];[a][c]overlay=shortest=1,format=yuv420p",
           "-t", card.get("seconds", 6), "-an", "-c:v", "libx264", "-crf", "18", s)
        segs.append(s)
    if spec.get("outro", True):
        s = tmp / f"{name}_outro.mp4"; l1, l2, l3 = outro_pngs(name, tmp, spec.get("outro_minimal", False), spec.get("outro_logo", False))
        sec = spec.get("outro_seconds", B["outro"]["seconds"]); k = spec.get('outro_k', sec / 5)  # fade timings scale with length; outro_k=1 animates at normal speed then holds
        bgsrc = globe
        if bgsrc is None:
            raise SystemExit('the outro needs a "globe" image or an intro file to take the backdrop from')
        sh("ffmpeg", "-y", "-v", "error", "-loop", "1", "-i", bgsrc, "-loop", "1", "-t", sec, "-i", l1, "-loop", "1", "-t", sec, "-i", l2, "-loop", "1", "-t", sec, "-i", l3,
           "-filter_complex",
           f"[0:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},gblur=sigma=22,eq=brightness=-0.2,"
           f"zoompan=z='1+0.0008*on':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={int(sec * FPS)}:s={W}x{H}:fps={FPS},format=yuv420p[bg];"
           f"[1:v]format=rgba,fade=t=in:st={0.3*k:.2f}:d={0.6*k:.2f}:alpha=1[a];[2:v]format=rgba,fade=t=in:st={1.1*k:.2f}:d={0.6*k:.2f}:alpha=1[b];"
           f"[3:v]format=rgba,fade=t=in:st={1.9*k:.2f}:d={0.6*k:.2f}:alpha=1[c];[bg][a]overlay[x];[x][b]overlay[y];[y][c]overlay,fade=t=out:st={sec - 0.7 * k:.2f}:d={0.7 * k:.2f},format=yuv420p",
           "-t", sec, "-an", "-c:v", "libx264", "-crf", "18", s)
        segs.append(s)
    # chain crossfades with exact offsets
    ds = [dur(s) for s in segs]; fades = [spec.get("xfade", B["xfade"])] * (len(segs) - 1)
    if spec.get("outro", True) and fades:
        fades[-1] = spec.get("outro_xfade", B["outro_xfade"])
    trans = spec.get("transitions", [])
    inputs, fc, cur, acc = [], [], "[0:v]", ds[0]
    for i, s in enumerate(segs):
        inputs += ["-i", s]
    for i in range(1, len(segs)):
        fc.append(f"{cur}[{i}:v]xfade=transition={trans[i - 1] if i - 1 < len(trans) else "fade"}:duration={fades[i-1]}:offset={acc - fades[i-1]:.3f}[x{i}]")
        cur = f"[x{i}]"; acc += ds[i] - fades[i - 1]
    total = acc
    fc = ";".join(fc) if fc else "[0:v]null[x1]"; cur = cur if len(segs) > 1 else "[x1]"
    # audio: intro's own sound, then music bed
    ai = len(segs); m = B["music"]; maps = ["-map", cur]
    ain = []
    if intro:
        ain += ["-i", intro]
    if spec.get("music"):
        ain += ["-i", ROOT / spec["music"]]
    audio = []; k = ai; labels = []
    # With a cover in front, all sound starts that much later.
    lead = ds[0] - fades[0] if cover_spec and intro and len(ds) > 1 else 0
    if intro:
        n_intro = 1 if cover_spec else 0
        audio.append(f"[{k}:a]afade=t=out:st={ds[n_intro] - B['xfade']}:d={B['xfade']},adelay={int(lead * 1000)}|{int(lead * 1000)},apad[ia]"); labels.append("[ia]"); k += 1
    if spec.get("music"):
        start = spec.get("music_start", m["start"]) + lead; L = total - start
        audio.append(f"[{k}:a]aformat=sample_rates=48000:channel_layouts=stereo,atrim=0:{L:.2f},asetpts=PTS-STARTPTS,volume={m['volume']},"
                     f"afade=t=in:st=0:d={spec.get('music_fade_in', m['fade_in'])},afade=t=out:st={L - m['fade_out']:.2f}:d={m['fade_out']},adelay={int(start * 1000)}|{int(start * 1000)}[mu]")
        labels.append("[mu]")
    if audio:
        audio.append("".join(labels) + f"amix=inputs={len(labels)}:duration=longest:normalize=0[au]")
        maps += ["-map", "[au]"]
    out = out_dir / f"{spec['name']}-{name}.mp4"
    sh("ffmpeg", "-y", "-v", "error", *inputs, *ain, "-filter_complex", ";".join([fc] + audio), *maps,
       "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-c:a", "aac", "-b:a", "192k", "-t", f"{total:.2f}", "-movflags", "+faststart", out)
    print(out, f"{total:.1f}s")


if __name__ == "__main__":
    spec = json.loads(Path(sys.argv[1]).read_text())
    names = sys.argv[2:] or ["wide", "square", "vertical"]
    out_dir = ROOT / spec.get("out", "out"); out_dir.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as t:
        for n in names:
            render(spec, n, out_dir, Path(t))
