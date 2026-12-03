# Technical Reference & Forensic Bible — `ae-volumetric-3d-kinetic-text-fx` (`12.mp4`)

- **Forensic Source (`rea-video` merged)**: `12.mp4` (`1024×576`, `16:9`, `30.0 fps`, `45.97s`, `24 shots`, `132.5 BPM`, `Verdict: code / template render 93% + 3D render 7%`, `Confidence: 0.904`).
- **Forensic Report**: `D:\Video Experiment\rea_video_12_mp4\report.html` & `VIDEO.md`
- **Production Reference Code (60fps HD)**:
  - `D:\Video Experiment\shortform-9x16-studio\src\components\ae_text\AeVolumetricTextModules.tsx`
  - `D:\Video Experiment\shortform-9x16-studio\src\compositions\OptimumKineticTextMastery16x9.tsx`

## 1. Mathematical Recipe for Zero-Banding Trapcode Shine on CPU Canvas
1. Render sharp animated glyphs onto `glyphCanvas` (`1920×520`).
2. Composite full-width opaque metallic/crystal gradient via `globalCompositeOperation = 'source-in'`.
3. Switch immediately to **`globalCompositeOperation = 'source-atop'`** before painting crystal facets, marble veins, chrome horizon ripples, or sweeping rainbow specular bands — guarantees 0% hollow outer glyphs!
4. Stroke `rgba(255,255,255,0.92)` (`lineWidth = 3.2`) for crisp specular metallic rim bevel.
5. Downscale `glyphCanvas` to `1/3` resolution (`640×173`) onto `raySrc` with **`rctx.filter = 'blur(5px)'`** (equivalent to `15px` blur at full HD — wider than the `4.5px` max sample step!).
6. Tint `raySrc` via `source-atop` with the style's volumetric color (`rgba(255,68,212,0.78)`, `rgba(92,225,255,0.78)`, `rgba(96,158,255,0.78)`, `rgba(210,174,255,0.78)`).
7. Sweep light origin `originX` from `28% → 72%` width across the shot duration and accumulate **72 radial samples** (`sc = 1.0 + (i/72) * 0.72`, `alpha = Math.pow(1 - t, 1.9) * 0.064`) under `globalCompositeOperation = 'lighter'`.
8. Overlay a `blur(14px)` `screen` Deep Glow pass (`alpha = 0.62`), then stamp the razor-sharp `glyphCanvas` on top.

## 2. Pure Additive SVG Laser Underline (Zero Dark Track)
Never apply CSS `box-shadow` to a `div` whose `background` fades to `transparent` at both ends (the browser renders a dark pill shadow behind the transparent ends!). Instead draw an `<svg>` `<rect>` filled with a horizontal `<linearGradient>` (`stopOpacity: 0 → 1 → 1 → 0`) filtered by `<feGaussianBlur stdDeviation="8">` + `<feMerge>` under `mixBlendMode: 'screen'`.

## 3. Character & Footage Integration Guidelines
- **Best Default (0 Characters — Pure Text Anthology / Lyric Cinema)**: Authentic to `12.mp4`'s 100% black-void kinetic typography focus.
- **Optional 1–4 Hero Integration**: Pair with `ae-effect-stacks-hud-vfx` (as proven in `OptimumKineticTextMastery16x9.tsx`), using Part 1 & Part 2 as high-impact volumetric brand/metric openers and transitions between hero character showcase blocks, and using the 72-sample Holographic `TrapcodeShineCanvas` as the flagship 3D-emblem Outro!
