"""Cost and revenue curves for the theory of the firm posters. Values are in plot fractions.
A demand (AR) line is (a, b) for p = a - b*q; its MR is (a, 2b). Marginal curves are derived from the
average ones, so MC always cuts AVC and ATC at their lowest points."""
from poster_common import *


def path(p, f, u0, u1, colour, width=4, dash=False):
    """A smooth curve v = f(u), clipped to the plot."""
    pts = [(u, f(u)) for u in (u0 + (u1 - u0) * i / 200 for i in range(201))]
    pts = " ".join("%.1f,%.1f" % p.xy(u, v) for u, v in pts if -0.01 <= v <= 0.96)
    d = ' stroke-dasharray="7 6"' if dash else ""
    svg.append(f'<polyline points="{pts}" fill="none" stroke="{colour}" stroke-width="{width}" stroke-linecap="round"{d}/>')


def solve(f, lo, hi):
    """Where f crosses zero, by bisection."""
    sign = f(lo) > 0
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if (f(mid) > 0) == sign else (lo, mid)
    return lo


def end_label(p, f, u, name, colour):
    p.label(u + 0.015, f(u) - 0.015, name, colour, 18)


def dot(p, u, v, colour=INK):
    x, y = p.xy(u, v)
    svg.append(f'<circle cx="{x}" cy="{y}" r="5" fill="{colour}"/>')


def drop(p, u, v, xl="", yl=""):
    """Dashed guides to the axes from (u, v)."""
    p.guide(u, v, xl, yl)


def revenue(p, a, b, ar="AR", mr="MR", u1=0.82):
    path(p, lambda q: a - b * q, 0.05, u1, BLUE)
    end_label(p, lambda q: a - b * q, u1, ar, BLUE)
    stop = min(u1, (a - 0.02) / (2 * b))
    path(p, lambda q: a - 2 * b * q, 0.05, stop, PURPLE)
    end_label(p, lambda q: a - 2 * b * q, stop, mr, PURPLE)
