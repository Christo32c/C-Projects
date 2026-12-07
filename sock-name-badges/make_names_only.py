"""Cursive names on their own (no background), one solid piece per name.

Lobster script already joins most letters; anything still separate (i-dots,
hyphens, capitals that don't join) is tied to the nearest letter with a short
solid tab, so there are no loose letters. Fits inside 80 x 40 mm.

Usage:  python make_names_only.py
"""
import math
from pathlib import Path

from shapely import affinity
from shapely.geometry import LineString, box
from shapely.ops import unary_union, nearest_points

import make_badges
from make_badges import NAMES, extrude, thinnest_stroke, BOX_W, BOX_H

HERE = Path(__file__).parent
FONT = str(HERE / "fonts" / "Lobster-Regular.ttf")

THICK = 1.6        # total height: bottom melts into the sock, top keeps its shape
GROW = 0.3         # fatten hairlines so nothing is thinner than ~1.5 mm
TAB_W = 1.6        # width of tabs tying dots / hyphens to letters
MAX_W, MAX_H = 78.0, 38.0   # leave 1 mm spare inside the 80 x 40 box


def name_shape(name):
    raw = make_badges.text_shape(name, font=FONT)
    x0, y0, x1, y1 = raw.bounds
    s = min(MAX_W / (x1 - x0), MAX_H / (y1 - y0))
    for _ in range(3):  # account for the growth when scaling
        t = affinity.scale(raw, s, s, origin=(0, 0)).buffer(GROW, join_style="round")
        a, b, c, d = t.bounds
        s *= min(MAX_W / (c - a), MAX_H / (d - b), 1.0)
    t = affinity.scale(raw, s, s, origin=(0, 0)).buffer(GROW, join_style="round")
    a, b, c, d = t.bounds
    return affinity.translate(t, -(a + c) / 2, -(b + d) / 2)


def _intervals(geom, y, x0, x1):
    """x-intervals where a horizontal line at height y passes through geom."""
    hit = LineString([(x0, y), (x1, y)]).intersection(geom)
    segs = getattr(hit, "geoms", [hit])
    return [(min(g.coords[0][0], g.coords[-1][0]), max(g.coords[0][0], g.coords[-1][0]))
            for g in segs if g.geom_type == "LineString" and not g.is_empty]


def horizontal_tab(loose, main, X0, X1, base_y):
    """Shortest horizontal join between loose and main, favouring low joins."""
    ly0, ly1 = loose.bounds[1], loose.bounds[3]
    my0, my1 = main.bounds[1], main.bounds[3]
    lo, hi = max(ly0, my0) + TAB_W / 2, min(ly1, my1) - TAB_W / 2
    best = None
    y = lo
    while y <= hi:
        L, M = _intervals(loose, y, X0, X1), _intervals(main, y, X0, X1)
        for a0, a1 in L:
            for b0, b1 in M:
                if b0 >= a1:
                    gap, xa, xb = b0 - a1, a1, b0
                elif a0 >= b1:
                    gap, xa, xb = a0 - b1, b1, a0
                else:
                    continue
                score = gap + 0.25 * max(0.0, y - base_y)
                if gap <= 9 and (best is None or score < best[0]):
                    best = (score, xa, xb, y)
        y += 0.25
    if best is None:
        return None
    _, xa, xb, y = best
    return box(min(xa, xb) - 0.8, y - TAB_W / 2, max(xa, xb) + 0.8, y + TAB_W / 2)


def extend_hyphens(shape):
    """Stretch each hyphen sideways at its own height until it meets the
    letters on both sides, so it reads as a joining stroke."""
    if shape.geom_type != "MultiPolygon":
        return shape, 0
    X0, _, X1, _ = shape.bounds
    total = shape.area
    added = []
    for h in shape.geoms:
        hx0, hy0, hx1, hy1 = h.bounds
        if not (h.area < 0.03 * total and (hx1 - hx0) > 1.8 * (hy1 - hy0)):
            continue
        y = (hy0 + hy1) / 2
        others = shape.difference(h.buffer(0.01))
        xs = _intervals(others, y, X0 - 1, X1 + 1)
        left = max((b for a, b in xs if b <= hx0 + 0.01), default=None)
        right = min((a for a, b in xs if a >= hx1 - 0.01), default=None)
        th = min(TAB_W, hy1 - hy0)
        if left is not None and hx0 - left < 9:
            added.append(box(left - 0.8, y - th / 2, hx0 + 0.8, y + th / 2))
        if right is not None and right - hx1 < 9:
            added.append(box(hx1 - 0.8, y - th / 2, right + 0.8, y + th / 2))
    return unary_union([shape, *added]), len(added)


def tie_together(shape):
    shape, tabs = extend_hyphens(shape)
    X0, Y0, X1, Y1 = shape.bounds
    total = shape.area
    while shape.geom_type == "MultiPolygon":
        parts = sorted(shape.geoms, key=lambda p: p.area, reverse=True)
        main = parts[0]
        # baseline ~ where most letters sit: low edge of the main body's bulk
        base_y = main.bounds[1] + 0.25 * (main.bounds[3] - main.bounds[1])
        loose = min(parts[1:], key=lambda p: p.distance(main))
        lx0, ly0, lx1, ly1 = loose.bounds
        is_dot = loose.area < 0.03 * total and (lx1 - lx0) < 1.8 * (ly1 - ly0)
        tab = None if is_dot else horizontal_tab(loose, main, X0, X1, base_y)
        if tab is None:  # i-dots (or nothing level with it): drop straight on
            a, b = nearest_points(loose, main)
            dx, dy = b.x - a.x, b.y - a.y
            L = math.hypot(dx, dy) or 1
            ux, uy = dx / L, dy / L
            tab = LineString([(a.x - ux * 0.8, a.y - uy * 0.8),
                              (b.x + ux * 0.8, b.y + uy * 0.8)]).buffer(TAB_W / 2)
        shape = unary_union([shape, tab])
        tabs += 1
    return shape, tabs


def main():
    out = HERE / "stl_names_only"
    out.mkdir(exist_ok=True)
    results = []
    for n in NAMES:
        shape, tabs = tie_together(name_shape(n))
        solid = extrude(shape, 0, THICK)
        ext = solid.extents
        assert ext[0] <= BOX_W and ext[1] <= BOX_H, (n, ext)
        assert solid.is_watertight and solid.body_count == 1, n
        solid.export(out / f"{n}.stl")
        sw = thinnest_stroke(shape)
        results.append((n, shape, ext))
        print(f"{n:11s} size {ext[0]:.1f} x {ext[1]:.1f} x {ext[2]:.1f} mm | tabs {tabs} | "
              f"thinnest stroke ~{sw:.2f} mm | pieces 1")
    preview(results, HERE / "preview_names_only.png")


def preview(results, path):
    import matplotlib.pyplot as plt
    import shapely.plotting as sp
    from shapely.geometry import box

    cols = 4
    rows = math.ceil(len(results) / cols)
    fig, axes = plt.subplots(rows, cols, figsize=(cols * 4, rows * 2.3))
    for ax, (n, shape, ext) in zip(axes.flat, results):
        sp.plot_polygon(box(-40, -20, 40, 20), ax=ax, facecolor="none", edgecolor="#999",
                        linestyle="--", linewidth=0.6, add_points=False)
        sp.plot_polygon(shape, ax=ax, facecolor="#b3122e", edgecolor="#6d0a1b", linewidth=0.5,
                        add_points=False)
        ax.set_xlim(-41, 41); ax.set_ylim(-21, 21); ax.set_aspect("equal"); ax.axis("off")
        ax.set_title(f"{n}  ({ext[0]:.0f}×{ext[1]:.0f} mm)", fontsize=9)
    for ax in list(axes.flat)[len(results):]:
        ax.axis("off")
    fig.suptitle("Cursive names only, one piece each — dashed = 80 × 40 mm limit", fontsize=12)
    fig.tight_layout()
    fig.savefig(path, dpi=160)


if __name__ == "__main__":
    main()
