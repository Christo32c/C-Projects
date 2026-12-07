"""Generate iron-on holly-leaf name badges as STL files.

Each badge = holly-leaf backing plate + raised name, fused into ONE solid
(no loose letters). Everything fits inside an 80 x 40 mm box.

Usage:  python make_badges.py [font.ttf]
"""
import math
import sys
from pathlib import Path

import numpy as np
import trimesh
from matplotlib.font_manager import FontProperties
from matplotlib.textpath import TextPath
from shapely import affinity
from shapely.geometry import Polygon, Point
from shapely.ops import unary_union

HERE = Path(__file__).parent
FONT = sys.argv[1] if len(sys.argv) > 1 else str(HERE / "fonts" / "MountainsofChristmas-Bold.ttf")

NAMES = ["Lucille", "Ruan", "Chelsi", "Chantalle", "Mary-Jane", "Kristin",
         "Mandy-Joe", "Lize-Marie", "Tamzin", "Petri", "Saskia", "Laruchke",
         "Lorista", "Abigail", "Chantell", "Amy"]

# ---- dimensions (mm) -------------------------------------------------------
BOX_W, BOX_H = 80.0, 40.0   # hard limit
LEAF_L = 79.0               # leaf tip-to-tip (leaves 0.5 mm spare each side)
LEAF_W = 36.0               # leaf widest point
BASE_T = 0.6                # backing that melts into the sock (3 layers @0.2)
TEXT_T = 1.0                # raised letters above the backing
TEXT_GROW = 0.5             # fatten strokes so they survive heat (mm)
MARGIN = 2.2                # text keeps this far from the leaf edge
MAX_CAP = 15.0              # text height cap for very short names
TIP_ROUND = 1.0             # radius to blunt the spikes (no sharp points)


def holly_leaf(length=LEAF_L, width=LEAF_W, spikes=5):
    """Holly-leaf outline: pointed ends, scalloped edges with spikes."""
    half_l, half_w = length / 2, width / 2

    def body(x):  # half-width of the leaf body at x (0 at tips)
        t = 1 - (x / half_l) ** 2
        return half_w * max(t, 0) ** 0.75

    top = []
    # spike positions along the edge (exclude the tips)
    xs = np.linspace(-half_l, half_l, spikes + 2)
    for i in range(len(xs) - 1):
        a, b = xs[i], xs[i + 1]
        # spike point at a (protrudes), scallop dips inward between a and b
        for s in np.linspace(0, 1, 14, endpoint=False):
            x = a + (b - a) * s
            dip = math.sin(math.pi * s) * 0.30 * half_w * (body(x) / half_w) ** 0.5
            top.append((x, body(x) * 1.08 - dip))
    top.append((half_l, 0))
    bottom = [(x, -y) for x, y in reversed(top[1:-1])]
    leaf = Polygon(top + bottom).buffer(0)
    # blunt every spike so nothing pokes through the sock
    return leaf.buffer(-TIP_ROUND).buffer(TIP_ROUND).buffer(0.3).buffer(-0.3)


def text_shape(name, font=FONT):
    prop = FontProperties(fname=font)
    path = TextPath((0, 0), name, size=10, prop=prop)
    # Non-zero fill: outlines wound one way are ink, the other way are holes.
    # (Script fonts overlap letters at the joins; even-odd would cut those out.)
    rings = [Polygon(p) for p in path.to_polygons() if len(p) >= 3]
    rings = [r for r in rings if r.is_valid or r.buffer(0).area > 0]
    if not rings:
        return Polygon()
    signed = [Polygon(r.exterior).area * (1 if r.exterior.is_ccw else -1) for r in rings]
    outer_sign = 1 if signed[max(range(len(rings)), key=lambda i: abs(signed[i]))] > 0 else -1
    ink = unary_union([r.buffer(0) for r, a in zip(rings, signed) if a * outer_sign > 0])
    holes = unary_union([r.buffer(0) for r, a in zip(rings, signed) if a * outer_sign < 0])
    return ink.difference(holes)


def fit_text(name, leaf):
    raw = text_shape(name)
    minx, miny, maxx, maxy = raw.bounds
    raw = affinity.translate(raw, -(minx + maxx) / 2, -(miny + maxy) / 2)
    inner = leaf.buffer(-MARGIN)
    lo, hi = 0.1, MAX_CAP / (maxy - miny)
    for _ in range(40):  # largest scale that still fits inside the leaf
        mid = (lo + hi) / 2
        t = affinity.scale(raw, mid, mid, origin=(0, 0)).buffer(TEXT_GROW)
        lo, hi = (mid, hi) if inner.contains(t) else (lo, mid)
    return affinity.scale(raw, lo, lo, origin=(0, 0)).buffer(TEXT_GROW, join_style="round")


def thinnest_stroke(shape, step=0.05):
    """Approximate minimum stroke width: smallest d where opening by d/2 loses material."""
    d = 0.4
    while d < 5:
        opened = shape.buffer(-d / 2).buffer(d / 2)
        if shape.difference(opened).area > 0.02 * shape.area:
            return d
        d += step
    return d


def extrude(poly, z0, h):
    parts = [poly] if poly.geom_type == "Polygon" else list(poly.geoms)
    meshes = []
    for p in parts:
        m = trimesh.creation.extrude_polygon(p, h)
        m.apply_translation((0, 0, z0))
        meshes.append(m)
    return trimesh.util.concatenate(meshes)


def build(name, outdir):
    leaf = holly_leaf()
    text = fit_text(name, leaf)
    base = extrude(leaf, 0, BASE_T)
    letters = extrude(text, BASE_T - 0.05, TEXT_T + 0.05)  # overlap so they fuse
    solid = trimesh.boolean.union([base, letters], engine="manifold")
    solid.export(outdir / f"{name}.stl")
    return leaf, text, solid


def main():
    outdir = HERE / "stl"
    outdir.mkdir(exist_ok=True)
    results = []
    for n in NAMES:
        leaf, text, solid = build(n, outdir)
        ext = solid.extents
        assert ext[0] <= BOX_W and ext[1] <= BOX_H, (n, ext)
        assert solid.is_watertight and solid.body_count == 1, n
        tminx, tminy, tmaxx, tmaxy = text.bounds
        results.append((n, leaf, text, ext, tmaxy - tminy, thinnest_stroke(text)))
        print(f"{n:11s} size {ext[0]:.1f} x {ext[1]:.1f} x {ext[2]:.1f} mm | "
              f"text height {tmaxy - tminy:4.1f} mm | thinnest stroke ~{results[-1][5]:.2f} mm | "
              f"pieces: {solid.body_count}")
    preview(results, HERE / "preview.png")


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
    for ax, (n, leaf, text, ext, th, sw) in zip(axes.flat, results):
        ax.add_patch(patch(leaf, fc="#1f6f3a", ec="#0d3b1e", lw=1))
        ax.add_patch(patch(text, fc="#f4f1e8", ec="#b3122e", lw=0.6))
        ax.add_patch(patch(Polygon([(-40, -20), (40, -20), (40, 20), (-40, 20)]),
                           fc="none", ec="#999", lw=0.6, ls="--"))
        ax.set_xlim(-41, 41); ax.set_ylim(-21, 21); ax.set_aspect("equal"); ax.axis("off")
        ax.set_title(f"{n}  ({ext[0]:.0f}×{ext[1]:.0f} mm)", fontsize=9)
    for ax in list(axes.flat)[len(results):]:
        ax.axis("off")
    fig.suptitle("Holly-leaf iron-on name badges — dashed box = 80 × 40 mm limit", fontsize=12)
    fig.tight_layout()
    fig.savefig(path, dpi=160)


if __name__ == "__main__":
    main()
