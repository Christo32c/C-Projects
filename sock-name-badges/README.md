# Holly-leaf iron-on sock name badges

One STL per name in `stl/`. Each badge is a single solid piece measuring 78.7 × 37.6 × 1.6 mm, so it fits inside the 80 × 40 mm limit.

- 0.6 mm green holly-leaf backing: this is the part that melts into the sock
- 1.0 mm raised name in the Mountains of Christmas Bold font (SIL Open Font License), with strokes widened to at least 1.5 mm
- The letters are fused to the backing, so nothing comes loose

## Print (PLA)
- 0.2 mm layers, 100% infill, print flat on the bed with no supports
- For two colours, add a filament change at **0.6 mm** (layer 4): green backing, then white or red letters

## Iron on
1. Put a piece of cardboard inside the sock.
2. Lay the badge on the sock, letters facing up, and cover it with baking paper.
3. Iron on the cotton setting with no steam. Press for 10–15 s and don't slide the iron.
4. For less risk of smudging, turn the sock inside out and iron from the inside instead, so the heat reaches the backing and not the letters.
5. Let it cool fully before you move it.

Note: PLA is stiff once it has cooled and doesn't stretch with the sock. If a badge lifts, a dab of fabric glue under the backing will help. TPU filament flexes much better.

Regenerate the badges with `python make_badges.py`. You'll need shapely, trimesh, manifold3d, matplotlib and scipy installed.
