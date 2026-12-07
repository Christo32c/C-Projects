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

---

# Cut-out present version (single-colour printers)

One STL per name in `stl_present_cutout/`, with a preview in `preview_present.png`. Each badge is 78.6 × 39.6 × 1.2 mm and one solid piece.

- A gift box (box, lid and bow) with the name **cut through** it, so the sock colour shows through the letters. You get two colours from one filament.
- Font: Emilys Candy (SIL Open Font License), with plain round dots on the "i".
- The centres of letters such as a, b, e, o and R are held in by small stencil bridges, so no pieces fall out.
- The plate is at least 1.2 mm wide everywhere, including between letters, so it won't tear or melt shut.

## Print
- 0.2 mm layers, 100% infill, flat on the bed with no supports. Red, green or white PLA all work. Pick one that contrasts with the sock.
- Peel the badge off the bed carefully, and remove any stringing from inside the letters.

## Iron on
- Put cardboard inside the sock, lay the badge flat and cover it with baking paper.
- Iron on the cotton setting with no steam. Press straight down for 10–15 s without sliding the iron, then let it cool completely.
- Ironing from the inside of the sock (turned inside out) keeps the letter edges sharpest.

Regenerate with `python make_presents.py`.

---

# Cursive present version

Same cut-out gift box as the version above, with the name in joined-up **Lobster** script (SIL Open Font License). The STLs are in `stl_present_cursive/` (also zipped as `present-badges-cursive-stl.zip`), with a preview in `preview_cursive.png`. Each badge is 78.6 × 39.6 × 1.2 mm and one solid piece. Print and iron them the same way as the version above.

Regenerate with `python make_cursive.py`.

---

# Cursive names only (no background)

Just the name in Lobster script, one solid piece per name. The STLs are in `stl_names_only/` (also zipped as `names-only-cursive-stl.zip`), with a preview in `preview_names_only.png`.

- Each name is scaled to fill up to 78 × 38 mm, inside the 80 × 40 mm limit. Long names are shorter in height, for example Chantalle at about 17 mm.
- 1.6 mm thick, and no stroke is thinner than about 1.6 mm.
- Pieces that would come loose are joined on: i-dots sit on their stem, hyphens extend into the letters on both sides, and capitals that don't join the next letter get a short stroke near the bottom.

## Print and iron
- 0.2 mm layers, 100% infill, flat with no supports.
- Iron the same way as the other versions: cardboard inside the sock, baking paper on top, cotton setting with no steam, and press straight down for 10–15 s without sliding. Let it cool before you move it.

Regenerate with `python make_names_only.py`.
