# Style & VFX Implementation Recipes (`OpenDesign HyperFrames / GSAP / CSS 3D / SVG`)

## 1. Act 1 — Triple-Layer Die-Cut 3D Sticker Typography
- Stack 3 synchronized layers (or SVG `<text>` with `paint-order: stroke fill`):
  1. **Outer White Die-Cut Contour**: `stroke: #FFFFFF; stroke-width: 34px; stroke-linejoin: round;`
  2. **Colored Neon Mid-Stroke**: `stroke: #F5DA0F` (or `#6404FC` / `#83002C`); `stroke-width: 24px; stroke-linejoin: round;`
  3. **Core Fill**: `fill: #000000;` (or solid `#FFFFFF` for the final punch word inside a `#000000` inner buffer).
  4. **3D Extrusion**: Add 6–10 stepped `1px` diagonal black drop-shadow layers beneath the outer contour before the final white wrap (`filter: drop-shadow(...)` or SVG `<feMorphology operator="dilate">`).

## 2. Act 2 — True 3D Y-Axis Flipping Street Signs + Rotating 7-Point Star
- Parent container: `perspective: 1100px; transform-style: preserve-3d;`.
- Build each sign with **front face + back face + 6–8 stacked `translateZ(-2px..-16px)` black extrusion slices** so when `rotateY` passes through `±80°` edge-on (`2.50s` & `3.25s`), real dark 3D thickness is visible!
- Animate Y-flip with GSAP: `tl.fromTo("#sign-1", { rotateY: -155, rotateZ: -38, scale: 0.72 }, { rotateY: 0, rotateZ: 10, scale: 1, duration: 0.62, ease: "back.out(1.35)" }, 2.27)`.
- Behind both signs, rotate an asymmetric 7-point `#222222` SVG starburst continuously (`rotation: 42`).

## 3. Act 3 — Double-Contour Comic Stack + Pre-Cut Horizontal Echo Glitch
- Comic word styling: `#000000` core -> `#F4BC04` `12px` inner gap -> `#000000` `26px` outer rounded contour.
- **2-Frame Horizontal Echo-Smear (`6.50s`)**: Render 2 duplicate translucent copies (`opacity: 0.42`, `x: -36px` & `x: +36px`, `filter: blur(2px)`) flashing for `66ms` (`2` frames) immediately prior to the `6.63s` hard cut.

## 4. Act 4 — Convex Barrel-Distorted CRT Screen + Spiky Starburst
- Draw the bulging CRT monitor with a cubic-Bezier SVG path (`M 150,150 Q 540,112 930,150 Q 968,540 930,930 Q 540,968 150,930 Q 112,540 150,150 Z`) filled `#000000`.
- Decorate the 4 outer `#F4BC04` corners with crisp stepped **8-bit pixel-cross SVG sparkles (`✦`)** scaling on `88.172 BPM` hi-hats (`scale: 0.6 -> 1.15`, `steps(3)`).
- At `8.25s`, expand a 14-point jagged `#F4BC04` SVG starburst clipped inside the CRT path while slamming giant `-16°` tilted `#000000` display type slightly past the bezel edges, paired with a smooth `1.0x -> 1.42x` camera push-in.

## 5. Act 5 — Sweeping 3D Perspective Ribbons
- Use `perspective: 900px` with `rotateX(12deg) rotateY(-24deg) rotateZ(-42deg -> -12deg)` on `#F4BC04` Ribbon #1 (include a continuously spinning 8-spoke thin-line SVG asterisk `✳` at right end) and `rotateY(18deg) rotateZ(-6deg -> +15deg)` on `#6404FC` Ribbon #2 (include the left 3-color vertical swatch bar: `#000000`, `#FFFFFF`, `#F8DC0F`).
- Ensure `translateZ(+60px)` on Ribbon #2 so it cleanly sweeps **in front of** Ribbon #1 during `12.25–13.75s`.

## 6. Act 6 — Minimalist Rotating Brand Monogram Dot Outro
- Animate a single centered container from `scale: 0.02, rotation: -180` -> `scale: 1.0, rotation: 0` (`back.out(1.25)`), hold subtly alive for `0.9s`, then counter-rotate `rotation: -145, scale: 0.015` into pure `#000000` hold with `0%` frozen-frame artifacts.
