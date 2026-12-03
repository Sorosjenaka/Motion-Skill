---
name: phonk-liquid-glass-ui-motion-fx
description: Full HD 1920x1080 @ 60fps (19.00s, 10-shot, 126.32 BPM) Drift Phonk x True Optical Liquid-Glass x Ultra-HD 4K-Supersampled Icon Interactive UI Product Showcase System. Use this skill whenever the user wants to create a dark-mode/frost-mode Drift Phonk UI motion-graphics reel featuring real optical convex-refraction liquid glass panels, prismatic Crimson/Violet/Ice-Cyan Fresnel rims, 4K (3840x2160) supersampled macro dock icons (zero blur), native high-res brand/chart embeds, selective beat-impact camera punch (91.7% rock-steady zero-shake clarity + 8.3% surgical drop/shatter/click impact slams), 48 kHz Memphis Drift Phonk audio with vinyl turntable tape-stop brakes and glass-shatter SFX, and 100% CPU-safe Windows headless rendering.
---

# Phonk Liquid-Glass UI Motion FX (`1080p60`, `19.00s`, `126.32 BPM`, Zero-Defect System)

Reusable 16:9 high-impact product, crypto, AI, and SaaS UI motion-graphics showcase pipeline combining OlafMotion's viral 10-shot match-cut choreography with **Drift Phonk aesthetics**, **true live-backdrop optical liquid-glass refraction**, **4K-supersampled Ultra-HD zero-blur icons**, and **selective drop-synced impact dynamics** (never nonstop camera vibration).

## 1. Visual Theme & Optical Liquid-Glass Architecture

### Dual-Polarity Drift Phonk Color Tokens
- **Dark Polarity (`bg_void` / `bg_void_rays`)**: Midnight Phonk Void (`#09060F`), Smoked Ultraviolet architectural grid (`#221438`), volumetric Crimson (`#FF1C58`) + Electric Drift Violet (`#A826FF`) corner glows, subtle 4px scanline depth, and horizontal neon anamorphic flares.
- **Light Polarity (`bg_frost`)**: Smoked Platinum-Ice Frost (`#E9E5F2`), Frosted Lavender-Silver grid (`#CCC4DE`), subtle rose/violet perimeter auroras, and **luminous translucent pastel glass bokeh glints** (NEVER dark opaque dots on light frost backgrounds).
- **Optical Fresnel & Typography Accents**: Neon Phonk Crimson (`#FF1C58`), Electric Drift Violet (`#A826FF`), Prismatic Ice Fresnel (`#66ECFF`), Liquid Mercury Chrome (`#E0E8F4`), Specular White (`#FAF8FF`), Deep Smoked Ink (`#100B1A`), Obsidian Lockup (`#07050B`).

### True Optical Liquid-Glass Engine (`draw_true_liquid_glass_panel`)
Every major UI container (wordmark stage, radial dial, node pills, magnifying lens bar, prism slabs, hardware dock, finale lockup plaque) uses live optical refraction instead of flat translucent rectangles:
1. Samples real live background pixels directly underneath the panel bounding box.
2. Applies convex bevel lens refraction displacement (`cv2.remap`) + curved-edge chromatic dispersion along the glass perimeter.
3. Blends velvety frosted Gaussian backdrop blur (`sigma = 14–22`) with smoked/frosted body tint.
4. Composites an animated diagonal specular light sheen, top glass caustic gloss, and 2-tone Crimson-to-Ice-Cyan Fresnel bevel rim (`2x` anti-aliased rounded mask) + ambient caustic under-glow.

### Ultra-HD Zero-Blur Icon & Asset Engineering Standard
1. **4K (`3840x2160`) Supersampled Macro Dock (`_render_dock_4k_layer` + `warp_25d_rgba(..., src_scale=0.5)`)**: Always draw Shot #7's tilted 2.5D hardware dock & vector icons natively at `2x` (`3840x2160`) before perspective warping down to `1080p`, guaranteeing 1:1 laser-sharp edges even during the `1.88x` macro click zoom.
2. **Strict Downscale-Only Brand Assets**: Extract icons/emblems from highest-resolution vector/7K brand masters (e.g., `docs_logo_dark.png` `7200x1700`) and downscale via `Image.LANCZOS`. NEVER upscale small `< 200px` rasters or thumbnails.
3. **Procedural 420px Ray-Shaded Liquid-Chrome Orbs (`_make_procedural_chrome_orb`)**: Generate crisp native specular 3D spheres with dual colored key lights and Fresnel rims rather than upscaling small orb PNGs.
4. **1:1 Face-Anchored Portrait Avatars (`_make_hd_partner_chip(..., cover_portrait=True)`)**: Cover-crop portrait photos anchored at upper-center (`14%` vertical offset) so circular avatars have zero sidebars or aspect distortion.
5. **Zero Heavy Orbit Blur**: Keep Shot #3 orbiting glass cards at `460px` native (`<= 0.72x` scale) with `0.0–0.8px` optical depth instead of muddy blur, and keep dark-mode ember sparks clear of center caption/footer corridors.

## 2. Selective Impact-Synced Beat & Shake Standard (CRITICAL)

**HARD RULE — NEVER shake the camera continuously from start to finish!**
High-craft Phonk edits hit harder through **contrast**: keep ~91.7% of frames rock-steady and razor-sharp, firing camera shake + RGB chromatic split ONLY on exact musical drop, glass-shatter, and button-click transients (`8.3%` of frames):

- **`beat_kick_pulse(t)` (Lighting & Glow Only)**: Smooth downbeat envelope (`beats 1 & 3`, strictly muted to `0.0` during vinyl tape-stop brakes `1.84–2.06s`, `8.26–8.49s`, `16.18–16.42s` and after `17.55s`). Drives ONLY anamorphic flares, glass caustics, and neon cursive aura brightness — **NEVER screen shake**.
- **`impact_hit(t, t_hit, dur)` & `multi_impact(t, events)` (Surgical Camera Hits Only)**: Single-hit physically damped envelope (`(1 - dt/dur)^2.6`) clamped strictly to `0.0` outside `[t_hit, t_hit + dur]`.
- **Zero-Softening Calm Bypass (`apply_phonk_post_fx`)**: When `shake_amp < 0.35`, `pulse_zoom < 0.0008`, and `rgb_split_px < 0.85`, return `rgb_arr` untouched (zero `cv2.warpAffine` bilinear softening -> peak native 1:1 HD clarity on all UI text, charts, and icons).

See `references/beat_impact_choreography.md` for the complete frame-exact 10-shot impact & audio transient map.

## 3. 10-Shot Choreography Overview (`19.000s = 1140 frames @ 60fps`)

1. **Shots #1–#2 (`0.000–2.067s`, Dark Smoked-Glass Wordmark)**: Kinetic 7-character multi-tool wordmark inside a live-refracting smoked-glass stage (`y = 290` eyebrow clearly above top rim); impact slams ONLY at `0.00s` (intro boom) & `0.50s` (halftone burst + `'m'` morph); dead-still glass admire (`0.76–1.95s`) + tape-stop brake (`1.84–2.06s`) + frost flash (`1.95–2.067s`).
2. **Shot #3 (`2.067–3.433s`, Ultra-HD Glass Cards Burst -> Vacuum Implode)**: Post-tape-stop drop slam (`2.067s`) launches 10 crisp beveled liquid-glass project cards outward; smooth zero-shake zoom-thump on downbeat `2.85s`; vacuum implodes cleanly into Light Frost polarity.
3. **Shot #4 (`3.433–5.633s`, Frosted Liquid-Glass Radial Wheel -> Pill Morph)**: Brief `0.16s` settle at `3.433s`, then **100% zero-shake precision**. Circular dial blooms FIRST before the 6 outer glass pills slide out (`tl >= 0.18s`, zero pill overlap); center `∞` hub pulses on 4 wheel clicks (`3.82, 4.24, 4.66, 5.08s`) before extruding seamlessly into the horizontal frosted glass pill (`5.31–5.633s`).
4. **Shot #5 (`5.633–8.500s`, Convex Optical Magnifying Glass Pill Metrics)**: **100% zero-shake** tilted 2.5D benchmark ladder refracting behind the curved frosted glass magnifying pill (`mump2p · 2–4x Faster` -> `93% Blocks First` -> `$7.7B+ ETH Boosted` -> `234ms P95 Lead`) with continuous background pan & drifting chrome orbs (zero `frozen_runs`), tactile badge bounce + `0.007` micro optical zoom on metric snaps (`5.90, 6.55, 7.25, 7.95s`), and calm tape-stop tension (`8.26–8.49s`).
5. **Shot #6 (`8.500–9.500s`, 5 Translucent Prism Liquid-Glass Slabs Wipe)**: Post-tape-stop drop slam at `8.500s` (`0.26s`), then **100% zero-shake** edge-to-edge sweep of 5 dense editorial glass slabs embedding crisp 2K charts, diagrams, and brand emblem to flip Frost -> Midnight Void, leaving a centered glowing glass icon tile.
6. **Shot #7 (`9.500–12.067s`, 4K Supersampled Glass Dock + 2.5D Macro Click Zoom)**: Gentle `0.15s` settle at `9.50s`, then **100% locked zero-shake** dock expansion + live 4K telemetry card + face-cropped avatar + partner chips + `Deploy` CTA; camera swoops into `1.88x` 2.5D tilted macro close-up; **MASSIVE single-hit impact slam right on click (`11.22s`, `0.30s`)** with expanding Crimson-Cyan shockwaves, then instant razor-sharp stillness (`11.52–12.067s`).
7. **Shot #8 (`12.067–16.433s`, Neon Plasma Cursive Write-On -> Organic Prism Iris)**: Seamless transition across `12.067s` (tilted 4K dock exits downward, top-right orb fades out while corner chrome orbs fade in, `@get_optimum` cursor glides uninterrupted from `(650, 360)` directly into stroke `'O'`). **100% zero-shake** neon cursive handwriting with downbeat aura breathing -> glowing `Deploy Signal` glass pill -> organic crimson-rimmed frost iris wipe (`15.99–16.433s`).
8. **Shot #9 (`16.433–17.200s`, 3D Wave-Warping Prismatic Ribbon CTA)**: Crisp `0.16s` iris land (`16.433s`) -> **rock-steady** sinusoidal ribbon flattening cleanly into `"Start on getoptimum.xyz"` glass pill -> tactile click micro-pop (`16.88s`, `0.13s`) -> clean fade to obsidian black.
9. **Shot #10 (`17.200–19.000s`, Obsidian Liquid-Glass Brand + Mascot Lockup)**: **EPIC FINALE DROP SLAM (`17.200s`, `0.30s`)** with Crimson/Violet anamorphic flare -> **100% dead-still luxury glass plaque (`17.50–19.00s`)** as 7K brand wordmark splits left, crimson divider draws, feathered 3D mascot bounces right, and specular glass sheen + ambient orbs drift smoothly to fade-out (zero `frozen_runs`).

## 4. 48 kHz Drift Phonk Sound-Design Engine (`scripts/build_optimum_phonk_glass_audio.py`)

- **Tempo & Key**: `126.32 BPM` (`40 beats / 19.000s`), dark F# Phrygian/Minor Memphis Drift Phonk.
- **Authentic Low-Mid Instrumentation**:
  - Octave-4 (`277–494 Hz`) 3-harmonic metallic TR-808 Memphis cowbell motifs (never shrill chiptune Octave-5) routed through stereo dark-hall convolution reverb (`wet=0.40`).
  - Clipped Memphis bounce kick + snappy snare + trap hi-hat 32nd-note stutter rolls + overdriven 808 sub-bass glides with tight kick sidechain ducking (`depth=0.78`).
  - **3 Real Turntable Vinyl Tape-Stop Brakes** (`apply_tape_stop` via dynamic phase-pitch slowdown right before major drops: `1.84s`, `8.26s`, `16.18s`).
  - **Frame-Synced Liquid-Glass & Impact SFX** (bypassing tape-stop): sub-booms, tactile crystal clicks, reverse suction sweeps, and 14-shard high-frequency crystalline glass shatters.
- **Broadcast-Safe Mastering**: Warm analog `tanh` bus saturation normalized to **`-1.50 dBFS` WAV ceiling** so post-FilmCraft AAC encoding stays loud and punchy (`-9.9 dB` mean) with **`<= -0.3 dB` max true-peak (`0%` clipping)**.

## 5. Adapting to Any New Brand / Project

To remake this showcase for a different project/brand, swap ONLY:
1. **Asset Paths (`WEB_AST`, `DARK_AST`)** inside `scripts/render_optimum_phonk_glass_1080p60.py`: provide a high-res transparent wordmark (`>= 2000px` wide) for emblem + lockup extraction, 2–3 crisp charts/diagrams (`>= 1200px`), portrait/partner logos, and optional 3D mascot bust.
2. **Copy & Live Telemetry**: Update the 7-letter kinetic wordmark (`draw_phonk_wordmark_layer`), Shot #4 radial wheel stack labels (`nodes`), Shot #5 benchmark ladder (`items`), Shot #6 prism slab metrics (`plates`), Shot #7 telemetry card stats (`_render_dock_4k_layer`), Shot #8 cursive Catmull-Rom strokes (`_build_cursive_optimum_strokes`) + tagline, Shot #9 CTA URL, and Shot #10 footer links.
3. **Optional Palette Swap**: Adjust `COL_CRIMSON`, `COL_VIOLET`, and `COL_CYAN_ICE` while keeping the dark-void vs smoked-frost dual-polarity contrast and optical glass luminance ratios intact.

## 6. Bundled Production Pipeline (100% CPU-Safe Headless on Windows)

1. **Optional Rollback Snapshot**: Before iterating on an existing approved master, copy the previous `.mp4`, `.fcproj`, scripts, and WAV into a timestamped `ROLLBACK_*` folder with SHA-256 manifest + restore `.ps1`.
2. **Synthesize 48 kHz Drift Phonk Audio**:
   `python scripts/build_optimum_phonk_glass_audio.py`
   Verify duration (`19.0000s`) and peak (`-1.50 dBFS`), and audition directly via `read_file`.
3. **Checkpoint 2 Visual Preview (12 Full-Res PNGs + Contact Sheet)**:
   `python scripts/render_optimum_phonk_glass_1080p60.py --preview-only`
   Inspect `CHECKPOINT2_PHONK_GLASS_12PREVIEWS.jpg` + individual PNGs for rim spacing, pastel light-mode bokeh, 1:1 avatar framing, 4K macro icon sharpness, and glass slab density.
4. **Full 1,140-Frame CPU-Safe Render (`CRF 14`, `--workers 4`)**:
   `python scripts/render_optimum_phonk_glass_1080p60.py --workers 4`
5. **FilmCraft Headless Assembly & CPU-Safe Export**:
   - `filmcraft-cli.exe --save-as Master_PhonkGlass.fcproj run scripts/assemble_optimum_phonk_glass.jsonl`
   - `filmcraft-cli.exe --project Master_PhonkGlass.fcproj export MASTER_PhonkGlass.mp4 --format h264 --quality 96 --gpu-rendering off`

## Bundled Files
- `scripts/render_optimum_phonk_glass_1080p60.py` — full 10-shot renderer (approved beat-calibrated version).
- `scripts/build_optimum_phonk_glass_audio.py` — 48 kHz Drift Phonk + SFX synth.
- `scripts/assemble_optimum_phonk_glass.jsonl` — FilmCraft headless assembly (update absolute paths per project).
- `scripts/qc_frame_crosscheck.py` — `--video <mp4> --out <dir> --interval 0.25`.
- `references/beat_impact_choreography.md` — frame-exact impact vs calm matrix.
- `references/olafmotion_*.md` — original `rea-video` breakdown of the source choreography.
- `references/examples/` — Checkpoint 2 preview sheet + 5 approved-master QC contact sheets (visual target for future remakes).

## 7. Mandatory Pre-Completion Zero-Defect Cross-Check Gates

Never deliver before passing all gates:
- **`ffprobe`**: `1920x1080`, `H.264`, `60/1 fps`, `1140 frames`, `19.008s`, `AAC 48000 Hz stereo`.
- **`ffmpeg volumedetect` (`-threads 4`)**: `max_volume <= -0.1 dB` (`0%` clipping).
- **`qc_frame_crosscheck.py --interval 0.25`**: MUST return `black_frames: []` AND `frozen_runs: []`; visually inspect ALL 5 contact sheets (`qc_sheet_01..05.jpg`).
- **Dense Transition & Impact Strips (`rea-video tiles --every 0.06..0.08`)**: Inspect Shot #4 bloom (`3.30–4.00s`), Shot #7 click slam -> calm recovery (`11.15–11.65s`), Shot #7 -> #8 cursor/orb seam (`11.90–12.50s`), and Shot #10 finale slam -> steady hold (`17.15–17.65s`).
- **Direct Final `.mp4` Playback Review (`read_file`)**: Watch and listen to the final exported `.mp4` end-to-end before reporting completion.
