"""Single-colour CUT-OUT gift-box badges with the name in joined-up cursive.

Same present shape as make_presents.py, but the name keeps the script font's
own joins (letters flow into each other). Enclosed bits (inside of a, e, o,
and loops of l, h, k ...) are held in with stencil bridges -> ONE piece.

Usage:  python make_cursive.py [font.ttf]
"""
import sys
from pathlib import Path

from shapely import affinity

import make_badges
import make_presents as mp
from make_badges import NAMES, extrude, BOX_W, BOX_H

HERE = Path(__file__).parent
FONT = sys.argv[1] if len(sys.argv) > 1 else str(HERE / "fonts" / "Lobster-Regular.ttf")

TEXT_GROW = 0.1      # script fonts are already bold; keep loops open
MAX_TEXT_H = 22.0    # script has tall ascenders/descenders


def fit_name(name, area, font=FONT):
    raw = make_badges.text_shape(name, font=font)
    minx, miny, maxx, maxy = raw.bounds
    raw = affinity.translate(raw, -(minx + maxx) / 2, -(miny + maxy) / 2)
    cx, cy = area.centroid.x, area.centroid.y
    inner = area.buffer(-mp.MARGIN)
    lo, hi = 0.1, MAX_TEXT_H / (maxy - miny)
    for _ in range(40):
        mid = (lo + hi) / 2
        t = affinity.translate(affinity.scale(raw, mid, mid, origin=(0, 0)), cx, cy)
        lo, hi = (mid, hi) if inner.contains(t.buffer(TEXT_GROW)) else (lo, mid)
    t = affinity.translate(affinity.scale(raw, lo, lo, origin=(0, 0)), cx, cy)
    return t.buffer(TEXT_GROW, join_style="round")


def build_all(font=FONT, outdir=None, preview_path=None, quiet=False):
    gift, body = mp.present()
    results = []
    for n in NAMES:
        cut = fit_name(n, body, font)
        plate, nb = mp.add_bridges(gift.difference(cut), cut)
        solid = extrude(plate, 0, mp.PLATE_T)
        ext = solid.extents
        assert ext[0] <= BOX_W and ext[1] <= BOX_H, (n, ext)
        assert solid.is_watertight and solid.body_count == 1, n
        if outdir:
            solid.export(outdir / f"{n}.stl")
        x0, y0, x1, y1 = cut.bounds
        web = mp.thinnest_web(plate)
        results.append((n, plate, ext))
        if not quiet:
            print(f"{n:11s} size {ext[0]:.1f} x {ext[1]:.1f} x {ext[2]:.1f} mm | name {x1 - x0:4.1f} x "
                  f"{y1 - y0:4.1f} mm | bridges {nb} | thinnest plate web ~{web:.2f} mm | pieces 1")
    if preview_path:
        mp.preview(results, preview_path)
    return results


if __name__ == "__main__":
    out = HERE / "stl_present_cursive"
    out.mkdir(exist_ok=True)
    build_all(FONT, out, HERE / "preview_cursive.png")
