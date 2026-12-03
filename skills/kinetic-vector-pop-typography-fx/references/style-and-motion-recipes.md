# Style & Motion Recipes (`kinetic-vector-pop-typography-fx`)

Drop-in mathematical React/Remotion + SVG techniques matching every visual primitive in `2.mp4`.

---

## 1. Overshoot Pop Curve (Every `0.390s` Hit)

Rather than sluggish linear easing, pops hit fast within **`4–6 frames`** (`0.13–0.20s` @ `30fps`) with a crisp **`5–8%` scale overshoot**:

```ts
const popSpring = (f: number, hitFrame: number) =>
  spring({
    fps: 30,
    frame: Math.max(0, f - hitFrame),
    config: { damping: 13, stiffness: 280, mass: 0.65 },
  });
```

---

## 2. Square-to-Numeral Counter (`Shot #1`, `0.00–2.04s`)

- Render 4 centered boxes (`size = 38px` @ 1080p ~ `72px`), gap `56px`.
- On each beat (`0.50, 0.89, 1.28, 1.67s`), box `i` performs a rapid vertical squash (`scaleY: 1 -> 0.15 -> 1.15 -> 1.0` over `5 frames`) and swaps from a solid `#FFFFFF` square fill into bold white numeral `5 + i`.
- Simultaneously, a huge background numeral (`440px` @ 1080p, `#A9243A` / `#DA3147` 65% opacity) slides clockwise along corner quadrants (`TL -> TR -> BL -> BR`).

---

## 3. Tilting Card & Sweeping Vector `:)` Smiley (`Shot #2`, `2.04–3.52s`)

- The center coral square scales from full-bleed `1080px` down to `~680px` with slight tilt `-3.5°` -> `0°` -> `+14°` exit rotation.
- **Slate-Indigo Smiley (`#605D8C`) SVG** (`viewBox="0 0 320 320"`):
  - Two clean solid circles (`cx=110, cy=105, r=24` and `cx=180, cy=75, r=24`) + thick round-capped or flat-capped crescent path (`d="M 85 180 A 110 110 0 0 0 245 85"`, `stroke="#605D8C"`, `strokeWidth={34}`, `fill="none"`).
  - Animate orbital rotation (`-45deg` -> `+22deg`) anchored near the square's upper-right vertex so it appears to hug and spin the square into Shot #3.

---

## 4. Quarter-Circle Wedge & Double-Stroked Sticker Numerals (`Shots #3–#4`)

- Clip-path or SVG `<circle r={canvas * 0.92} cx={canvas} cy={0} fill="#FC3755" />` sweeps inward from top-right (`scale` `0.6 -> 1.18 -> 0.85`).
- Center numeral (`1`, `2`, `3`, `4`) uses SVG layered strokes for zero ragged artifacts:
  1. Bottom layer: `<text stroke="#000000" strokeWidth={28} strokeLinejoin="round">`
  2. Middle layer: `<text stroke="#FFFFFF" strokeWidth={16} strokeLinejoin="round">` (or `#FC3755` inner glow stroke)
  3. Top fill: `<text fill="#FFFFFF">`
- Outer Cherry Border (`Shot #4`): animate `borderWidth` (or inset scale of inner stage `1.0 -> 0.86 -> 0.72` over `#B62B44` cherry field) on beats `2, 3, 4` before zooming to `0`.

---

## 5. Crisp Vector Faux-3D Block Extrusion & Liquid Splash (`Shot #5`)

- **No blur shadows**: Generate crisp 2D solid stepped block extrusion on `IF / YOU / WANT`:

```tsx
const layers = Array.from({ length: 24 }, (_, i) => `${0}px ${i + 1}px 0 ${i < 12 ? '#FC3755' : '#FE687C'}`).join(',');
```

  Render black/coral `#FC3755` stroke border via SVG `<text stroke="#FC3755" strokeWidth={8} fill="#FFFFFF" />` ABOVE the extruded copy so edges never muddy.
- **Liquid Ink Tendrils**: Draw 2–3 sweeping organic cubic-bezier `<path>` splines radiating diagonally from center (`NE` & `SW` / `NW` & `SE`) using `strokeDashoffset` / path morphing + `14–18` tiny circular droplets (`r = 3..9px`) popping outward radially on `easeOutCubic`.

---

## 6. Modular `3×3` Grid & Pixel-Stepped Stamp Card (`Shots #6–#8`)

- **Shot #6a (`3×3` Grid)**: `3` columns × `3` rows (`tileSize = 230px` @ 1080p, `gap = 14px`). Reveal tiles column-by-row with crisp `3-frame` bounce; contrast `#000000` ink on Row 1 & Row 3 vs `#FFFFFF` on Row 2.
- **Shots #6b–#8 (Stepped Pixel Stamp Border + Stretch-Smear Headers)**:
  - Render the white inner frame using an explicit stepped staircase SVG `<polygon>` / `<path>` (`18–26` orthogonal tooth steps along left/right edges at discrete `24px` increments) — authentic early-2000s / After Effects Mosaic border pop!
  - **Horizontal Stretch-Smear Header Transition** (`FIVE -> SIX -> SEVEN -> EIGHT`): Over `3 frames` (`6.92s`, `7.40s`, `7.88s`), stretch outgoing word `scaleX: 1 -> 4.2`, `opacity: 1 -> 0` while incoming word snaps `scaleX: 3.4 -> 1.0`.

---

## 7. Optional Chibi Character Integration (If Requested by User)

1. **Zero Clutter Rule**: Only add chibi cameos (`0–4` heroes max) in beats with breathing room (**Shots #2, #3–#4 rim, #5 perimeter, #7–#8 frame**, plus dedicated `1–4` hero intro bars if extending to `15–20s`). Keep **`Shot #1`** counter boxes & **`Shot #6a`** `3×3` tile grid 100% unobstructed so typography reads instantaneously.
2. **Visual Integration**: Apply crisp `#FFFFFF` or `#000000` sticker die-cut outline (`4–6px` solid contour, zero blurred halo) OR clean drop-in studio matte extracted via CPU-safe `birefnet-general-lite` + `decontaminate_edges_rgba` so characters sit seamlessly atop flat `#FC3755` coral and `#FFFFFF` surfaces.
3. **Proportion Guard**: Keep mascot characters true chibi (`~1:1` head-to-body), rounded fingers intact (no webbing), and goggles above eyes if worn.
