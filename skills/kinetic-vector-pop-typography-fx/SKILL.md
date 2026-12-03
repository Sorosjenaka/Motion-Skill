---
name: kinetic-vector-pop-typography-fx
description: >-
  High-velocity Pop-Swiss Flat Vector Kinetic Typography & Graphic Counter Editing System
  (1:1 1080x1080, 9:16 1080x1920, or 16:9 1920x1080 @ 30fps, 9.72s native 153.85 BPM / 0.390s
  beat-grid or extended 16–20s loop) reverse-engineered frame-by-frame via rea-video from
  media_1795566973399_6671235e.mp4 (2.mp4, code / template render 100%). Use whenever creating
  crisp Coral (#FC3755) / Pure White (#FFFFFF) / Cherry (#B62B44) / Slate Indigo (#605D8C)
  kinetic lyric edits, vocal countdown promos, interactive brand bumpers, or 0–4 chibi cameo
  kinetic typography showcases featuring bouncing square-to-numeral counters, rotating vector
  smiley arcs, quarter-circle corner sweeps with double-stroked sticker numerals, SVG liquid
  splashes with faux-3D extruded typography, 3x3 modular tile reveals, pixel-stepped stamp frames
  with horizontal stretch-smear headers, and CPU-safe Windows Remotion + SoundCraft rendering.
---

# Kinetic Vector Pop Typography (`kinetic-vector-pop-typography-fx`)

Reverse-engineered via **`rea-video`** + direct visual inspection across all 9 shots (`576x576 @ 25fps`, `9.72s`, **`code / template render 100%`**, `49.4 cuts/min`) and sample-accurate audio onset analysis (`0.390s` beat grid = **`153.85 BPM`** double-time / **`77.1 BPM`** half-time, `C major`).

---

## 1. End-to-End 5-Stage Production Pipeline

1. **Stage 1 — Rhythm & Copy Script (`0.390s` Beat Grid)**
   - Break copy into punchy, rhythm-matched vocal phrases fitting 4-beat bars:
     - **Bar 1 (`0.00–2.04s`)**: 4-count teaser + ambient micro-whispers (e.g., `5 6 7 8` / core step tags)
     - **Bar 2 (`2.04–3.52s`)**: Core Hero Statement (`IM READY to ELEVATE` / product tagline) + playful `:)` vector arc
     - **Bar 3 (`3.52–4.88s`)**: 4-beat rapid escalation (`1-2-3-4` corner arc + tightening border)
     - **Bar 4a (`4.88–5.68s`)**: Liquid ink release + extruded hero phrase (`IF YOU WANT`)
     - **Bar 4b (`5.68–6.48s`)**: Modular 3×3 block grid payoff (`I'LL GIVE / Y O U / M OR E`)
     - **Bar 5 (`6.48–8.40s`)**: Climax 4-beat stepped pixel-stamp countdown (`FIVE 55 -> SIX 66 -> SEVEN 77 -> EIGHT 88`)
     - **Outro (`8.40–9.72s`)**: Solid coral minimal brand credit hold (`scrap edit` / brand handle).

2. **Stage 2 — Pure Vector & Typography Assembly (`./references/style-and-motion-recipes.md`)**
   - Build all cards, arcs, confetti droplets, liquid splashes, faux-3D letter extrusions, and pixel-stepped cutout frames as **crisp mathematical SVG / CSS primitives** inside Remotion (`#FC3755` vs `#FFFFFF`, zero blurry raster screenshots).
   - Never apply CSS `filter: blur()` to faux-3D text shadows — step solid `#FC3755` / `#FE687C` offsets so extrusion edges stay graphic-sharp at 1080p/4K.

3. **Stage 3 — Optional Chibi Character Cameos (0–4 Heroes Max)**
   - **Native baseline (`0` characters)**: Pure graphic typography gives maximum kinetic punch and readability.
   - **Branded Mascot Edition (`2–4` characters max)**: When integrating brand mascots without cluttering negative space:
     - **Ideal**: `2` characters (Hero Duo) or `3–4` characters appearing **one per beat** (peeking over the tilted `IM READY` card, riding the `1-2-3-4` quarter-arc edge, flanking the `IF YOU WANT` outer rim, or popping at corners of `SEVEN 77` — **never** inside the tight `3×3` grid cells!).
     - Use CPU-safe **`birefnet-general-lite`** + RGB edge decontamination for spotless silhouettes on white `#FFFFFF` & coral `#FC3755`, keeping compact mascots true chibi-proportioned (`~1:1` head-to-body ratio) with clean rounded fingers and goggles above brows.

4. **Stage 4 — Vocal & Beat-Locked Audio (`soundcraft-cli.exe`)**
   - Preserve the full original track (`vocals + beat` in `stems/original.wav`), never strips to karaoke when replicating a lyric count edit.
   - When keeping native `9.80s–10.00s` duration, resample at `48 kHz` and master cleanly via `soundcraft-cli.exe --normalize` + `ffmpeg loudnorm=I=-14:TP=-1.5` (`max_volume <= -1.0 dB`). When extending to `15s–20s`, splice strictly on exact `0.390s` beat kick peaks with `12ms` equal-power `sin/cos` crossfades.

5. **Stage 5 — CPU-Safe Render & Zero-Defect Pre-Completion Hard Gate**
   - Scale production output to sharp **`1080x1080` (1:1)**, **`1080x1920` (9:16)**, or **`1920x1080` (16:9)** at `30fps` (mapping `0.390s/beat` = `11.7 frames/beat`).
   - Always pass `--out-dir` on `remotion bundle`, `--concurrency=2` on `remotion render`, and `-threads 4` on `ffmpeg`.
   - Verify via `qc_frame_crosscheck.py --interval 0.20` + inspect contact sheets and `.mp4` directly via `read_file` before completion.

---

## 2. Exact Measured Color Tokens & Typography Stack

| Role | HEX | Usage Across Beats |
| :--- | :--- | :--- |
| **Electric Coral-Red** | `#FC3755` | Primary background (`Shot 1, 9`), tilted card (`Shot 2`), corner arc (`Shot 3–4`), liquid burst (`Shot 5`), `3×3` grid (`Shot 6`), inner window (`Shot 7–8`) |
| **Pure Studio White** | `#FFFFFF` | High-contrast flip backdrop (`Shot 2, 5, 6`), bouncing squares, negative-space wedges (`Shot 3–4`), stepped cutout frame & double digits (`55–88`) |
| **Deep Cherry Frame** | `#B62B44` | Tightening outer border vignette around the shrinking `1-2-3-4` card (`Shot 4`) |
| **Watermark Maroon** | `#DA3147` / `#A9243A` | Low-contrast giant corner numerals (`5, 6, 7, 8`) orbiting behind Shot 1 counter |
| **Coral Extrude Highlight** | `#FE687C` | Faux-3D underside extrusion tint on `IF YOU WANT` hero block type (`Shot 5`) |
| **Soft Slate Indigo** | `#605D8C` | Giant curved **`:)` vector smiley** (`two dots + arc`) contrasting coral + white (`Shot 2`) |
| **Pitch Ink Black** | `#000000` | Sticker double-stroke outlines (`1–4`), alternating `3×3` letters (`I'LL GI VE / M OR E`), stepped headers (`FIVE–EIGHT`) |

- **Offline Windows Font Stack**:
  1. Primary Heavy Display / Numerals: `'Segoe UI Black'`, `'Montserrat Black'`, `'Poppins Black'`, `'Arial Black'`, sans-serif (clean geometric Swiss weight — NOT tall condensed Impact!).
  2. Micro Corner Whispers / Credit: `'Segoe UI'`, `'Inter'`, sans-serif (`14–22px`, low weight, subtle lowercase `"uhhh hi"`, `"what you doing"`, `"scrap edit"`).

---

## 3. Detailed Reference Files

- [shot-map.md](./references/shot-map.md) — Exact 9-shot / 20-beat `0.390s`-locked choreography & `1:1` / `9:16` / `16:9` layout adaptations.
- [style-and-motion-recipes.md](./references/style-and-motion-recipes.md) — Spring math, `:)` smiley SVG, sticker outlines, liquid splash & faux-3D block extrusion, `3×3` grid, pixel-stepped stamp frame & stretch-smear morph, plus optional 0–4 chibi cameo recipes.
- [audio-and-qa.md](./references/audio-and-qa.md) — Measured `0.390s` (`153.85 BPM`) onset grid, SoundCraft CLI mastering, CPU-safe Windows flags, and Hard Gate checklist.
