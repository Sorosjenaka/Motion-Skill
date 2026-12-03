# Style & Motion Recipes (`bauhaus-dither-kinetic-type-fx`)

Production-ready React / Remotion / SVG / CSS / Canvas recipes recreating every visual module of `4.mp4` natively on Windows CPU-safe headless rendering (no external AE plugins needed).

---

## 1. Act 1 — Black Void Bauhaus Monogram & 1-Bit Halftone Eye

- **Backdrop**: Pure Void Black `#000000`.
- **Stepped Center Burst (Luminance-Safe Pop-In)**: Start at `zoomScale = 0.38` on frame 0 and ease cleanly (`Easing.out(Easing.cubic)`) to `1.12` by `f55` — keeps the explosive central pop-in while guaranteeing frame 0 pixel luminance stays `>= 2.5` (passing `qc_frame_crosscheck.py` black-frame checks cleanly).
- **1-Bit Dithered Halftone Eye (SVG / Canvas Pattern)**:
  - Create crisp **2×2 / 4×4 Bayer ordered-dither pattern** or crisp SVG pixel `<rect>` grid (`shapeRendering="crispEdges"`) depicting an almond eye interior rendered strictly in pure `#FFFFFF` & `#000000` over `#E00042` Hot Magenta.
  - Pair asymmetrically with white serif lowercase `'o'` / `'p'`, `#D1D443` olive block, `10`-point hollow white SVG starburst (`fill="none" stroke="#FCFBFA" strokeWidth="3"`), radial `16`-spoke asterisk, and 1–2 tiled `_dither.png` mascot cards (`01 // HERO`, `02 // RIVAL`).

---

## 2. Act 2 — Hot Magenta Pixel-Ring Orbit + Wedge Fan Blades

- **Canvas**: Saturated `#E00042`.
- **Radiating Black Fan Blades**: Render `3–4` tapered black trapezoid/wedge polygons anchored offscreen left (`transformOrigin: '-120px 55%'`), fanning smoothly downward/upward between `f62..f153`.
- **Pixel-to-Vector Orbit Transition**:
  - Frames `0..28`: Render overlapping elliptical SVG/Canvas rings stroked via stepped quantized pixel dots (`strokeDasharray="6 6"`, crisp square caps / pixelated Canvas render) orbiting diagonally.
  - Frames `28..52`: Crossfade opacity `1->0` on dotted rings while crisp hairline smooth white ellipses (`strokeWidth="3"`, `fill="none"`) crossfade `0->1`!
- **Tilted Diagonal Bottom Credit Plank**: Long black rotated bar (`rotate(-6deg)` -> `rotate(+4deg)`) hosting kinetic bitmap-jitter -> crisp white sans word swap (`<BRAND_EVENT>` -> `<TAGLINE>`).

---

## 3. Act 3 — Single-Artboard Signal Yellow Bauhaus Camera Pan (V2 Collision-Safe Layout)

Instead of static screen cuts, render **one oversized virtual artboard (`width: 1960, height: 1180`, `#F6C60F`)** inside a `1080×1080` overflow-hidden camera wrapper animating smooth `(tx, ty, scale)` with **`camX: [10, -100, -440, -725]`, `camY: [0, -20, -45]`, `camScale: [0.98, 1.02, 1.07]`** (`transformOrigin: 'left center'`):
- **Safe-Zone Coordinates (Wide Hats / Mascot Arms Never Clip Serif Typography)**:
  - Left Anchor: `RLNC // MUMP2P` tag (`left: 115, top: 96`), spinning Magenta Halftone Eye disc (`left: 115, top: 325, 340×340`), serif `'solid'` (`left: 100, top: 710, fontSize: 175`), Hero A lower-left-center (`left: 505, top: 490, height: 465`).
  - Center Zone: Grotesque `'faster slots'` (`left: 520, top: 115, fontSize: 100`), Hero B upper-center (`left: 900, top: 70, height: 420`).
  - Right-Center Payoff Zone: Electric Violet beam (`left: 795, top: 530, 490×148, rotate(-34deg)`), crisp Georgia Bold `'memory'` (`left: 800, top: 515, fontSize: 138` -> spans `x = 800..1301`), subline `'92.8% faster · no fork'` (`left: 815, top: 690, fontSize: 40`).
  - Far-Right Margin: Double-striped Hot Magenta bookmark (`left: 1390, top: 56, 235×375`) stacked cleanly above Hero C (`left: 1390, top: 455, height: 485`) — preserves `~90px` yellow clearance from `'memory'` even for wide straw hats!

---

## 4. Act 4 — Pitch-Black 3D Extruded Multi-Color Sticker Typography (V2 Drop-3 Collision Guard)

Achieve crisp 3D extruded comic-sticker lettering **100% natively in SVG / CSS** (zero Blender needed):
1. Stack **back-to-front extrusion layers** (`steps = 10..11`) offset diagonally (`dx = -step * 1.45`, `dy = step * 1.55`) in `#000000` fill with thick `#FFFFFF` outer SVG `strokeWidth={18}` + `strokeLinejoin="round"`.
2. Render the **top face layer** cleanly in vibrant solid fill (`#E00042`, `#FCFBFA`, `#5F00E6`, `#F6C60F`) with inner black hairline stroke (`stroke="#000000"`, `strokeWidth="6"`).
3. **V2 Drop-3 Layout Guard (When Pairing Stacked Words + Leaping Hero)**:
   - Place inline side-by-side words in a flex row with explicit positive `gap: 14` (never negative `marginLeft`, which collides white sticker outlines between adjacent words).
   - Size left text wrapper around `x = 24..560` (`use` `128px/w245`, `fast` `128px/w275`, `deRAM` `132px/w475`, `now` `148px/w400`), place leaping hero at `right: 12, top: 235, height: 495, transformOrigin: 'right center'`, and cap late forward `surge` at **`1.14x`** (`hero * 0.35` extra) so outstretched fingers stay clean of `'M'`/`'t'` contours through the final frame!

---

## 5. Act 5 — Concentric Solar-Iris Eye Shrink + Clipped Stage-Bar Squad Finale

On pure `#000000` black (`scale: 1.18 -> 0.54`, `top: 235 -> 118`, `tilt: -7deg -> +7deg`):
1. **Concentric 5-Layer Solar Eye**: White upper crescent eyelid (`#FCFBFA`), Crimson almond sclera (`#C5053D`), Orange outer iris (`#EB770D`), Golden inner iris (`#F6D325`), rotating 20-point black gear pupil (`#000000`).
2. **CTA & 3-Color Bauhaus Stage Bar (`bottom: 112, height: 14`)**: Horizontal split `#E00042 | #F6C60F | #5F00E6` with roll-call strip (`bottom: 52`).
3. **Stage-Bar Pop-Up Clip Mask**: Always enclose the 4 outro celebration characters inside an `overflow: 'hidden'` wrapper pinned cleanly to `bottom: 122` (`right inside` the top edge of the stage bar). That way spring entrance offsets (`140px -> 0px`) emerge smoothly UP out of the stage bar without feet ever poking down across the footer roll-call text!

---

## 6. Character Pose Styling Rules (`character-pose-variety.md`)

- **On `#000000` & `#E00042` & `#F6C60F`**: Pre-bake crisp **`3px` black inner rim + `10px` white die-cut sticker border (`_sticker.png`)** via `scripts/prep_bauhaus_assets.py` (NO blind `binary_fill_holes` so hat/headband/arm cavities stay transparent), and **`_dither.png`** 1-bit Bayer halftone variants for Act 1!
- Run `scripts/audit_pose_variety.py --file <Comp.tsx> --strict` before bundling to guarantee **0% repeated poses** (`14/14` unique poses across a 4-squad production).
