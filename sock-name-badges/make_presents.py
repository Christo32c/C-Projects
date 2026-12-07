"""Single-colour CUT-OUT gift-box badges.

The name is cut THROUGH a present-shaped plate, so the sock colour shows
through the letters. Letter centres (inside of a, e, o, ...) are held in with
small stencil bridges, so every badge is ONE piece. Fits inside 80 x 40 mm.

Usage:  python make_presents.py
"""
import math
from pathlib import Path

from shapely import affinity
from shapely.geometry import Point, LineString, box, Polygon
from shapely.ops import unary_union, nearest_points

from functools import partial

import make_badges
from make_badges import NAMES, extrude, BOX_W, BOX_H

HERE = Path(__file__).parent
# Emilys Candy (SIL OFL): chunky, upright, open letter-centres, heart i-dots.
FONT = str(HERE / "fonts" / "EmilysCandy-Regular.ttf")
_font_shape = partial(make_badges.text_shape, font=FONT)


def text_shape(ch):
    """Glyph outline; the font's heart i-dot is swapped for a plain round dot."""
    g = _font_shape(ch)
    if ch == "i" and g.geom_type == "MultiPolygon":
        parts = sorted(g.geoms, key=lambda p: p.bounds[1])
        stem, heart = unary_union(parts[:-1]), parts[-1]
        hx0, hy0, hx1, hy1 = heart.bounds
        sx0, _, sx1, _ = stem.bounds
        r = min(hx1 - hx0, hy1 - hy0) * 0.42
        cx = (sx0 + sx1) / 2
        g = unary_union([stem, Point(cx, hy0 + r).buffer(r, quad_segs=32)])
    return g

PLATE_T = 1.2        # single thickness plate (6 layers @0.2)
LETTER_GAP = 1.3     # min plate material left between neighbouring letters (mm)
TEXT_GROW = 0.3      # widen letter slots so the sock still shows after melting
BRIDGE_W = 1.2       # stencil bridge width (mm)
MARGIN = 2.6         # plate border kept around the name
MAX_TEXT_H = 17.0


def present():
    """Gift box: body + wider lid + bow with two loops, centred at origin."""
    body = box(-36.5, 0, 36.5, 24).buffer(-1.2).buffer(1.2)
    lid = box(-39.3, 23, 39.3, 30.5).buffer(-1.2).buffer(1.2)
    loops = []
    for side in (-1, 1):
        outer = affinity.scale(Point(0, 0).buffer(1, quad_segs=32), 8, 4.6)
        outer = affinity.rotate(outer, side * -18)
        outer = affinity.translate(outer, side * 7.6, 34.6)
        hole = affinity.scale(Point(0, 0).buffer(1, quad_segs=32), 4.6, 1.8)
        hole = affinity.rotate(hole, side * -18)
        hole = affinity.translate(hole, side * 8.4, 35.0)
        loops.append(outer.difference(hole))
    knot = Point(0, 33.2).buffer(3.2, quad_segs=32)
    shape = unary_union([body, lid, *loops, knot])
    shape = shape.buffer(0.4).buffer(-0.4)  # smooth the joins
    # fill tiny pinholes where bow meets lid; keep the big bow-loop holes
    shape = Polygon(shape.exterior, [r for r in shape.interiors if Polygon(r).area > 6])
    minx, miny, maxx, maxy = shape.bounds
    dx, dy = -(minx + maxx) / 2, -(miny + maxy) / 2
    return affinity.translate(shape, dx, dy), affinity.translate(body, dx, dy)


def spaced_text(name, gap_raw):
    """Lay glyphs out one by one with a fixed ink gap so letters never touch."""
    parts, x = [], 0.0
    for ch in name:
        g = text_shape(ch)
        if g.is_empty:
            continue
        minx, _, maxx, _ = g.bounds
        parts.append(affinity.translate(g, x - minx, 0))
        x += (maxx - minx) + gap_raw
    t = unary_union(parts)
    minx, miny, maxx, maxy = t.bounds
    return affinity.translate(t, -(minx + maxx) / 2, -(miny + maxy) / 2)


def fit_name(name, area):
    cx, cy = area.centroid.x, area.centroid.y
    inner = area.buffer(-MARGIN)
    scale = 1.5
    for _ in range(3):  # gap depends on scale, so iterate
        raw = spaced_text(name, (LETTER_GAP + 2 * TEXT_GROW) / scale)
        minx, miny, maxx, maxy = raw.bounds
        lo, hi = 0.1, MAX_TEXT_H / (maxy - miny)
        for _ in range(40):
            mid = (lo + hi) / 2
            t = affinity.translate(affinity.scale(raw, mid, mid, origin=(0, 0)), cx, cy)
            ok = inner.contains(t.buffer(TEXT_GROW))
            lo, hi = (mid, hi) if ok else (lo, mid)
        scale = lo
    t = affinity.translate(affinity.scale(raw, scale, scale, origin=(0, 0)), cx, cy)
    return t.buffer(TEXT_GROW, join_style="round")


def add_bridges(plate, name_cut):
    """Connect every floating island (letter centres) back to the main plate.

    Stencil-style: each bridge must exit to plate OUTSIDE the letter's outline,
    so it never fills an inner stroke such as the bar of an 'e'. Vertical
    bridges are preferred; the shortest crossing wins.
    """
    letters = [name_cut] if name_cut.geom_type == "Polygon" else list(name_cut.geoms)
    n = 0
    while plate.geom_type == "MultiPolygon":
        polys = sorted(plate.geoms, key=lambda p: p.area, reverse=True)
        main, island = polys[0], polys[1]
        letter = next((l for l in letters if Polygon(l.exterior).contains(island)), None)
        hull = Polygon(letter.exterior) if letter is not None else island.buffer(0.01)
        best = None
        for k in range(24):
            th = 2 * math.pi * k / 24
            ux, uy = math.cos(th), math.sin(th)
            pts = list(island.exterior.coords)
            px, py = max(pts, key=lambda q: q[0] * ux + q[1] * uy)
            # side offsets so the whole bridge width is checked
            for off in (0.0,):
                ray = LineString([(px - ux * 0.3, py - uy * 0.3), (px + ux * 25, py + uy * 25)])
                hit = ray.intersection(main)
                if hit.is_empty:
                    continue
                d = min(Point(px, py).distance(g) for g in getattr(hit, "geoms", [hit]))
                ex, ey = px + ux * (d + 0.05), py + uy * (d + 0.05)
                outside = not hull.contains(Point(ex, ey))
                score = d + (0 if outside else 100) + 0.6 * abs(ux)
                if best is None or score < best[0]:
                    best = (score, px, py, ux, uy, d)
        _, px, py, ux, uy, d = best
        bar = LineString([(px - ux * 0.6, py - uy * 0.6),
                          (px + ux * (d + 0.6), py + uy * (d + 0.6))]).buffer(BRIDGE_W / 2, cap_style="flat")
        plate = unary_union([plate, bar])
        n += 1
    return plate, n


def thinnest_web(shape, step=0.05):
    d = 0.4
    while d < 4:
        if shape.difference(shape.buffer(-d / 2).buffer(d / 2)).area > 0.01 * shape.area:
            return d
        d += step
    return d


def main():
    outdir = HERE / "stl_present_cutout"
    outdir.mkdir(exist_ok=True)
    gift, body = present()
    results = []
    for n in NAMES:
        name_cut = fit_name(n, body)
        plate = gift.difference(name_cut)
        plate, nb = add_bridges(plate, name_cut)
        solid = extrude(plate, 0, PLATE_T)
        solid.merge_vertices()
        ext = solid.extents
        assert ext[0] <= BOX_W and ext[1] <= BOX_H, (n, ext)
        assert solid.is_watertight and solid.body_count == 1, n
        solid.export(outdir / f"{n}.stl")
        nminx, nminy, nmaxx, nmaxy = name_cut.bounds
        web = thinnest_web(plate)
        results.append((n, plate, ext))
        print(f"{n:11s} size {ext[0]:.1f} x {ext[1]:.1f} x {ext[2]:.1f} mm | name {nmaxx - nminx:4.1f} x "
              f"{nmaxy - nminy:4.1f} mm | bridges {nb} | thinnest plate web ~{web:.2f} mm | pieces 1")
    preview(results, HERE / "preview_present.png")


def preview(results, path):
    import matplotlib.pyplot as plt
    from matplotlib.patches import PathPatch
    from matplotlib.path import Path as MPath

    def patch(geom, **kw):
        polys = [geom] if geom.geom_type == "Polygon" else list(geom.geoms)
        verts, codes = [], []
        for p in polys:
            for ring in [p.exterior, *p.interiors]:
                c = list(ring.coords)
                verts += c
                codes += [MPath.MOVETO] + [MPath.LINETO] * (len(c) - 2) + [MPath.CLOSEPOLY]
        return PathPatch(MPath(verts, codes), **kw)

    cols = 4
    rows = math.ceil(len(results) / cols)
    fig, axes = plt.subplots(rows, cols, figsize=(cols * 4, rows * 2.3))
    for ax, (n, plate, ext) in zip(axes.flat, results):
        # light grey background = the sock showing through
        ax.add_patch(patch(Polygon([(-40, -20), (40, -20), (40, 20), (-40, 20)]),
                           fc="#d9d9d9", ec="#999", lw=0.6, ls="--"))
        ax.add_patch(patch(plate, fc="#b3122e", ec="#6d0a1b", lw=0.6))
        ax.set_xlim(-41, 41); ax.set_ylim(-21, 21); ax.set_aspect("equal"); ax.axis("off")
        ax.set_title(f"{n}  ({ext[0]:.0f}×{ext[1]:.0f} mm)", fontsize=9)
    for ax in list(axes.flat)[len(results):]:
        ax.axis("off")
    fig.suptitle("Cut-out present badges (one colour) — grey = sock showing through, dashed = 80 × 40 mm",
                 fontsize=12)
    fig.tight_layout()
    fig.savefig(path, dpi=160)


if __name__ == "__main__":
    main()
