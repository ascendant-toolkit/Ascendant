"""Poster template: rows of panels on the A3 canvas, with text that wraps and a check that it fits.
A panel is (relative width, title, syllabus ref, colour, [blocks]); a block is a function (x, y, w, k) -> new y,
where k scales the text. Each row of panels gets the largest k that fits, and any spare height is shared between blocks."""
from poster_common import *

LEFT, WIDTH, TOP, BOTTOM, GAP = 24, 1140, 170, 1564, 16


def wrap(s, w, size, bold=False):
    limit = max(8, int(w / (size * (0.57 if bold else 0.52))))
    rows, cur = [], ""
    for word in s.split():
        if cur and len(cur) + 1 + len(word) > limit:
            rows.append(cur)
            cur = word
        else:
            cur = f"{cur} {word}".strip()
    return rows + [cur]


def para(s, size=20, fill=INK, bold=False, centre=False):
    def block(x, y, w, k, size=size):
        size *= k
        for r in wrap(s, w, size, bold):
            y += size * 1.28
            text(x + w / 2 if centre else x, y, r, size, fill, bold, "middle" if centre else "start")
        return y + 8
    return block


def terms(items, colour, size=19):
    """Bold term with its meaning underneath."""
    def block(x, y, w, k):
        for head, body in items:
            y = para(head, size + 1, colour, True)(x, y, w, k) - 8
            y = para(body, size)(x, y, w, k)
        return y
    return block


def bullets(items, colour, size=19):
    def block(x, y, w, k):
        for s in items:
            rect(x, y + size * k * 0.62, 9, 9, colour, rx=2)
            y = para(s, size)(x + 20, y, w - 20, k) - 3
        return y + 6
    return block


def boxed(s, colour, size=22):
    def block(x, y, w, k, size=size):
        size *= k
        rows = wrap(s, w - 24, size, True)
        h = len(rows) * size * 1.28 + 18
        rect(x, y + 4, w, h, PAPER, colour, 8)
        for i, r in enumerate(rows):
            text(x + w / 2, y + 4 + 9 + size * (1 + 1.28 * i), r, size, colour, True, "middle")
        return y + h + 14
    return block


def columns(cards, size=18):
    """Side by side cards: (heading, colour, [lines of text])."""
    def block(x, y, w, k, size=size):
        size *= k
        cw = (w - 12 * (len(cards) - 1)) / len(cards)
        inner = [[wrap(p, cw - 24, size) for p in body] for _, _, body in cards]
        heads = [wrap(h, cw - 24, size + 3, True) for h, _, _ in cards]
        hh = max(len(h) for h in heads) * (size + 3) * 1.25 + 14
        h = hh + max(sum(len(r) * size * 1.28 + 8 for r in c) for c in inner) + 8
        for i, (_, colour, _) in enumerate(cards):
            cx = x + i * (cw + 12)
            rect(cx, y + 6, cw, h, PAPER, "none", 8)
            rect(cx, y + 6, cw, hh, colour, rx=8)
            for j, r in enumerate(heads[i]):
                text(cx + cw / 2, y + 6 + (size + 3) * (1.2 + 1.25 * j), r, size + 3, "#fff", True, "middle")
            ty = y + 6 + hh + 4
            for rows in inner[i]:
                for r in rows:
                    ty += size * 1.28
                    text(cx + 12, ty, r, size)
                ty += 8
        return y + h + 18
    return block


def flow(steps, colour, size=20, h=76):
    """Boxes joined by arrows, left to right."""
    def block(x, y, w, k, size=size, h=h):
        size, h = size * k, h * k
        bw = (w - 44 * (len(steps) - 1)) / len(steps)
        longest = max(len(word) for s in steps for word in s.split())
        size = min(size, (bw - 16) / (longest * (0.72 if steps[0].isupper() else 0.6)))
        for i, s in enumerate(steps):
            bx = x + i * (bw + 44)
            rect(bx, y + 6, bw, h, colour, rx=10)
            rows = wrap(s, (bw - 16) * (0.8 if s.isupper() else 1), size, True)
            for j, r in enumerate(rows):
                text(bx + bw / 2, y + 6 + h / 2 + size * 0.36 + (j - (len(rows) - 1) / 2) * size * 1.2, r, size, "#fff", True, "middle")
            if i:
                arrow(bx - 40, y + 6 + h / 2, bx - 4, y + 6 + h / 2, colour, 5)
        return y + h + 20
    return block


def drawing(height, fn):
    """A hand-drawn diagram: fn(x, y, w) draws inside the given height."""
    def block(x, y, w, k):
        fn(x, y, w)
        return y + height
    return block


def table(head, rows, colour, first=0.24, size=18):
    def block(x, y, w, k, size=size):
        size *= k
        cws = [w * first] + [w * (1 - first) / (len(head) - 1)] * (len(head) - 1)
        rect(x, y + 4, w, size * 2.2, colour, rx=8)
        cx = x
        for cw, s in zip(cws, head):
            text(cx + 12, y + 4 + size * 1.5, s, min(size + 1, (cw - 18) / (len(s) * 0.58)), "#fff", True)
            cx += cw
        y += size * 2.2 + 10
        for n, row in enumerate(rows):
            cells = [wrap(s, cw - 22, size, i == 0) for i, (cw, s) in enumerate(zip(cws, row))]
            h = max(len(c) for c in cells) * size * 1.28 + 16
            rect(x, y, w, h, PAPER if n % 2 == 0 else "#fff", rx=6)
            cx = x
            for i, (cw, c) in enumerate(zip(cws, cells)):
                for j, r in enumerate(c):
                    text(cx + 12, y + 8 + size + j * size * 1.28, r, size, colour if i == 0 else INK, i == 0)
                cx += cw
            y += h
        return y + 12
    return block


def poster(slug, num, title, lead, rows, exam, part=0):
    """rows: [(height weight, [panel, ...])]. exam: three short lines for the footer bar.
    part: 1 or 2 where a section needs two posters."""
    svg.clear()
    header(title, f"A Level Economics 9708  ·  Syllabus {num}  ·  the key ideas on one wall",
           min(52, int(860 / (len(title) * 0.56))))  # long titles shrink to clear the logo
    free = BOTTOM - TOP - GAP * (len(rows) - 1)
    total = sum(weight for weight, _ in rows)
    y, problems = TOP, []
    for weight, panels in rows:
        h = free * weight / total
        wsum = sum(p[0] for p in panels)
        widths = [(WIDTH - GAP * (len(panels) - 1)) * p[0] / wsum for p in panels]

        def used(blocks, w, k):
            """Height the blocks need at scale k, without keeping what they draw."""
            mark, cy = len(svg), 0
            for b in blocks:
                cy = b(0, cy, w - 40, k)
            del svg[mark:]
            return cy

        room = h - 62 - 12
        k = next((k / 100 for k in range(140, 89, -2)
                  if all(used(p[4], w, k / 100) <= room for p, w in zip(panels, widths))), 0.9)
        x = LEFT
        for (_, head, ref, colour, blocks), w in zip(panels, widths):
            panel(x, y, w, h, head, ref, colour)
            spare = room - used(blocks, w, k)
            if spare < 0:
                problems.append(f"{num} '{head}' overflows by {-spare:.0f}")
            gap = min(max(spare, 0) / len(blocks), 40)
            cy = y + 62
            for b in blocks:
                cy = b(x + 20, cy + gap / 2, w - 40, k) + gap / 2
            x += w + GAP
        print(f"  {num} row text scale {k:.2f}")
        y += h + GAP
    rect(LEFT, 1580, WIDTH, 82, INK)
    text(594, 1608, "In the exam", 20, "#34d37a", True, "middle")
    for i, s in enumerate(exam):
        text(594, 1632 + i * 22, s, 18, "#fff", anchor="middle")
    of = f" ({part} of 2)" if part else ""
    pdf, art = render(f"{num} poster{of} A3", f"Poster of the key ideas in {num}{of}")
    site_page(slug, f"{num} Classroom Poster{of}", f"A Level Economics · 9708 · Syllabus {num} · Poster", lead, art)
    return problems
