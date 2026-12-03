# Style & VFX Recipes (`noir-ink-manga-psychological-amv-fx`)

CPU-safe Remotion / React / Canvas / SVG recipes for adapting the dark-noir manga/MMV aesthetic offline on Windows (`1920×1080 @ 30fps`, `--concurrency=2`, zero GPU stalls).

---

## 1. 8mm Vintage Film Paper & Ink-Void Substrates

- **8mm Distressed Paper (`Act I`, `Act IV` Stamp)**: Combine radial warm-ivory paper (`#F2F1F2` -> `#D2D0CE`) with:
  - Soft dark edge frame vignette (`boxShadow: 'inset 0 0 90px rgba(10,10,10,0.85)'`) simulating worn 8mm gate borders.
  - Per-frame procedural film grain & hairline vertical scratch `<svg>` jittering horizontally every `2–3` frames (`translateX(pseudoRand(Math.floor(f/2))*6)`), keeping GPU load zero.
- **Charcoal Void (`Act I Part B`, `Act II`, `Act IV Scales`)**: Deep textured matte `#0D1819` / `#020404` paired with subtle animated dust flecks and SVG turbulent ink-bleed edges (avoid heavy SVG `<feTurbulence>` filters on oversized full-screen bitmaps per-frame; bake noise plates statically or layer lightweight SVG primitives).

---

## 2. Distressed Eroded Typography & Macro Eye Flicker

- **Eroded / Sand-Flaking Typography**: Use bold condensed serif (`Cinzel` / `Cormorant Garamond` Bold/Black, uppercase tracking `+0.16em`), stack subtle horizontal jitter (`±1.5px`) plus circular radial reveal mask (`clipPath: circle(${r}px at 50% 50%)`) or textured SVG grunge splatter cutouts overlaid inside `mixBlendMode: 'screen'` / `'multiply'`.
- **Halftone Blinking Macro Eye (`2–3s` Burst)**: Clip a high-contrast B&W almond sclera (`M 120,540 Q 960,120 1800,540 Q 960,960 120,540 Z`), animate vertical `scaleY` rapidly between `0.05` (slit) and `1.0` (wide shock) with a sharp white-ringed iris darting left/right (`translateX`), toggling normal/inverted frames (`filter: invert(1)` for 2-frame strobe peaks).

---

## 3. Backlit Radial Halo Silhouettes & Antler Morphs

- **High-Contrast Hero Silhouette + Halo (`Shot #26–27`)**:
  - Render any clean RGBA character cutout (`birefnet-general-lite`) darkened into pure obsidian (`filter: brightness(0.03) contrast(1.4)` or tinted dark silhouette with rim highlight) centered over a breathing multi-stop warm spotlight (`radial-gradient(closest-side, #FFFDF0 0%, #F3DBAA 28%, rgba(163,107,78,0.45) 58%, rgba(0,0,0,0) 100%)`).
  - Animate floating dust specks and subtle radial rotation rays behind the cutout while cross-fading between two sequential hero poses for an eerie memory-morph transition.

---

## 4. 2.5D Puppet Master Double-Exposure & Glass Sphere (`Shots #33–35`)

- **Refractive Marble Containment (`Shot #33`)**: Mask Character B inside a circular `480×480px` glass orb (`borderRadius: '50%', overflow: 'hidden'`) layered with a crisp specular arc highlight + small cyan-blue (`#38BDF8`) emblem glow overhead, shrinking scale cleanly (`1.2 -> 0.55`) as giant silhouetted puppeteer hands descend from top frame with taut thin white SVG puppet strings (`stroke="rgba(255,255,255,0.72)"`, `strokeWidth={1.6}`) anchored cleanly to the hero's shoulders and wrists!
- **Half-Lit Face Split & Standoff (`Shot #34–35`)**: Overlay Character A's monochrome macro face portrait at `opacity: 0.42` with a hard diagonal shadow split across half the face, cross-dissolving directly into a wide horizon split (`Character A calm left` vs `Character B dynamic action right`) against warm amber-gold cloud layers (`#A36B4E` / `#F3DBAA`).

---

## 5. Chalk Scales of Justice, `"DEATH"` / Finale Stamp & Audio Gate

- **Chalk Balance Scales (`Shot #36–38`)**: Animate an SVG center beam tilting `rotate(${Math.sin(f * 0.14) * 6}deg)` with counter-swinging triangular pan chains cradling glowing ember icons/emblems before flashing `100%` `#EEEEEE` paper for crisp impact typography (`12–24` frames), then slam-cutting cleanly to `#000000` hold (`2–3s`) over the final echoed word.
- **Audio & Windows CPU-Safe Gate**:
  - Normalize stems cleanly in `SoundCraft CLI` / FFmpeg at **`48000 Hz`** stereo (preserve deep sub-bass drop + echoed vocal clarity around `-15.5 dB` mean / `-1.0 dB` max peak without `0.0 dBFS` hard clipping).
  - Verify `100%` unique cutouts (`0%` pose reuse, `0` dark edge halo), mux WITHOUT `-shortest` (`-af "apad=whole_dur=<exact_dur>"`), run `qc_frame_crosscheck.py --interval 0.25`, inspect EVERY contact sheet, and watch final `.mp4` via `read_file`.
