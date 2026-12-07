"""Price/quantity diagrams for posters. Positions are fractions of the axes: (0, 0) is the origin, (1, 1) top right.
A straight curve is (a, b), meaning price = a + b * quantity."""
from poster_common import *


class Plot:
    def __init__(self, ox, oy, w, h, xl="Q", yl="P"):
        self.ox, self.oy, self.w, self.h = ox, oy, w, h
        line(ox, oy, ox + w, oy)
        line(ox, oy, ox, oy - h)
        text(ox + w, oy + 25, xl, 19, MUTED, True, "end")
        text(ox - 8, oy - h + 8, yl, 19, MUTED, True, "end")

    def xy(self, u, v):
        return self.ox + u * self.w, self.oy - v * self.h

    def seg(self, p, q, colour=INK, width=4, dash=False):
        line(*self.xy(*p), *self.xy(*q), colour, width, dash)

    def label(self, u, v, s, colour=INK, size=19, anchor="start"):
        text(*self.xy(u, v), s, size, colour, True, anchor)

    def curve(self, ab, name, colour, u0=0.08, u1=0.9, dash=False):
        a, b = ab
        u0, u1 = sorted((u0, u1))
        if b:  # keep the line inside the axes
            ends = sorted(((0.04 - a) / b, (0.94 - a) / b))
            u0, u1 = max(u0, ends[0]), min(u1, ends[1])
        self.seg((u0, a + b * u0), (u1, a + b * u1), colour, 4, dash)
        x, y = self.xy(u1, a + b * u1)
        text(x + 5, y + 6, name, 19, colour, True)

    def meet(self, d, s):
        u = (s[0] - d[0]) / (d[1] - s[1])
        return u, d[0] + d[1] * u

    def guide(self, u, v, xl="", yl=""):
        """Dashed lines from a point to both axes, with a dot."""
        self.seg((0, v), (u, v), MUTED, 1.8, True)
        self.seg((u, 0), (u, v), MUTED, 1.8, True)
        x, y = self.xy(u, v)
        svg.append(f'<circle cx="{x}" cy="{y}" r="5" fill="{INK}"/>')
        if xl:
            text(x, self.oy + 22, xl, 17, INK, True, "middle")
        if yl:
            text(self.ox - 6, y + 6, yl, 17, INK, True, "end")

    def area(self, points, colour):
        pts = " ".join("%.1f,%.1f" % self.xy(*p) for p in points)
        svg.append(f'<polygon points="{pts}" fill="{colour}" fill-opacity="0.28"/>')

    def arrow(self, p, q, colour):
        arrow(*self.xy(*p), *self.xy(*q), colour, 3.5)


def graphs(height, items, xl="Q", yl="P"):
    """Block: graphs side by side. items: [(title, caption, fn(plot))]."""
    def block(x, y, w, k):
        cw = w / len(items)
        for i, (title, caption, fn) in enumerate(items):
            left = x + i * cw
            text(left + cw / 2, y + 24, title, min(21, (cw - 8) / (len(title) * 0.57)), INK, True, "middle")
            rows = _wrap(caption, cw - 16, 18) if caption else []
            foot = 40 + 23 * len(rows)
            fn(Plot(left + 46, y + height - foot, cw - 90, height - foot - 58, xl, yl))
            for j, r in enumerate(rows):
                text(left + cw / 2, y + height - foot + 52 + j * 23, r, 18, MUTED, anchor="middle")
        return y + height
    return block


def _wrap(s, w, size):
    from poster_grid import wrap
    return wrap(s, w, size)
