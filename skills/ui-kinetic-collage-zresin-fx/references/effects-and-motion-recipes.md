# Effects & Motion Recipes (V2 Production Standard)

## 1. Motion & Easing Curves
- **Snap Pop / Overshoot**: `Easing.out(Easing.back(1.5))` over `6–9 frames` (`0.20–0.30s`) for Caution Triangle slam, iOS Call Banner drop, Tapback ⚡ badge, and sticker mascot pops.
- **UI Sweep / Anchor Box Drag**: `Easing.out(Easing.cubic)` over `8–16 frames` for iMessage sweep, live anchor box stretch (`640px -> 1185px` with live `W x H px` monospace tag), and cursor movement.
- **Camera Impact Shake (8–10 frames)**: `amp = 20 * Math.exp(-f * 0.32)`, `dx = amp * Math.sin(f * 3.1)`, `dy = amp * Math.cos(f * 3.9)`.
- **Anti-Freeze Subtle Life**: Modulate Beat 12 cobalt radial halo scale/opacity (`0.28 + 0.07 * Math.sin(f * 0.16)`) and gentle logo settle (`1.09 -> 1.0` + `1 + Math.sin(f * 0.14) * 0.005`) so `qc_frame_crosscheck.py` finds `frozen_runs: []`.

## 2. Upgraded V2 VFX Recipes
1. **`TactileSurfaceOverlay` (Pre-Baked TextureCraft PBR Maps)**:
   - Shift pre-baked `1024x1024` PBR maps at **12fps stepped timing** (`step = Math.floor(frame / 2.5)`) instead of slow Chromium SVG `feTurbulence` filters.
   - `paper`: `tex_paper_albedo.png` (`multiply`) + subtle `tex_sign_worn_roughness.png` (`soft-light`).
   - `cobalt`: `tex_cobalt_roughness.png` (`soft-light`) + `tex_sign_worn_roughness.png` (`overlay`). *(Never overlay `tex_sign_worn_albedo.png` on blue/amber — its rust tones shift clean hues.)*
   - `obsidian`: `tex_obsidian_albedo.png` (`screen`) + `tex_obsidian_roughness.png` (`soft-light`).
2. **`ImpactRgbFlash` (3-Frame Transition Split)**:
   - Radial screen flash (`wash: 0.55 -> 0`) paired with left Cyan (`rgba(0,240,255,0.85)`) and right Magenta (`rgba(255,48,112,0.85)`) edge splits over local frames `0..3`.
3. **Live Curve Trace & Cursor Anchor-Drag (`Beats 05–06`)**:
   - Draw glowing white spline directly across the telemetry chart via `strokeDasharray`/`strokeDashoffset` in Beat 05.
   - Drag the top-right/bottom-right corner anchor node of a `2px solid #0044E5` Figma bounding box while updating a cobalt `W x H px` pill (`Consolas`).
4. **Dynamic Island `LiveWaveformBars` (`Beat 07`)**:
   - 5 vertical sky-blue equalizer bars modulated with phase-offset sine waves inside the expanding `Ethereum Mainnet` call banner over the die-cut white-halo sticker mascot.
5. **Clipped 45° Diagonal 3D Corner Page-Peel (`Beat 09`)**:
   - Place two exact triangular layers inside a square top-right wrapper (`width = height = 270 * peelCurl`) inside the `overflow: hidden` rounded card (`borderRadius: 56`):
     - Void reveal triangle: `clipPath: 'polygon(0 0, 100% 0, 100% 100%)'`, `backgroundColor: '#05070E'`
     - Curled metallic flap: `filter: 'drop-shadow(-12px 14px 16px rgba(0,0,0,0.48))'` wrapping `clipPath: 'polygon(0 0, 100% 100%, 0 100%)'` with `linear-gradient(225deg, #FFFFFF 0%, #E2E8F0 46%, #94A3B8 100%)`.
   - *(Avoid single-element rectangular `boxShadow` linear-gradients — they leave faint square corner shadows over underlying cards.)*
6. **Beat 11 Caution Slam & Clear Word Bracketing (`f552–594`)**:
   - Use flex-column `justifyContent: 'space-between'` (`height: 830`, `fontSize: 205`) so stacked lines (`ZERO MISSED` above, `SLOTS` below) sit cleanly clear of the central TextureCraft worn-metal `RLNC SPEED` triangle (`triScale` settling around `0.86–0.92`), framed by the spray brush ring (`rx="450" ry="375"`), 12 radial burst lines, and a 2-frame inverted impact strobe (`f === 12 || f === 13`).
7. **Beat 12 `AnamorphicFlareSweep` & Alpha-Masked Metallic Sheen (`f594–660`)**:
   - Fire a horizontal light flare (`width: 1400, height: 14`, sky-blue/white screen glow) at `f0..24`.
   - Constrain the diagonal cyan specular sheen (`rotate(24deg)`) strictly to the transparent PNG logo's exact alpha silhouette using `WebkitMaskImage` / `maskImage` matching `docs_logo_dark.png` with `maskSize: 'contain'`, `maskPosition: 'center'`, `inset: 0`.
