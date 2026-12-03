# Shot-by-Shot & Procedural VFX Blueprint (`1920×1080` @ `60fps` | `14.60s`)

Distilled from `rea-video` breakdown (`VIDEO.md`, `timeline.md`, `rhythm.md`, `sound.md`, `packaging.md`, `review_answers.json`) and verified against `scripts/render_dimensional_blade.py`.

---

## 1. Exact 5-Act 60fps Frame-by-Frame Timing Table

Total duration: **`14.600s` (`876 frames`, `f000`–`f875`)** at `60.000fps`.

| Act / Shot | Time Span | Frame Span | Sub-Beat Keyframes (`time @frame` from `rhythm.md` & VFX choreography) | Motion, Camera & Layer Behavior |
| :--- | :--- | :--- | :--- | :--- |
| **Act 1** (`shot_001`) | `0.00s – 1.12s` | `f000 – f067` | • `0.000s @0`: Canvas init, HUD badge fade-in (`0.02–0.18s`)<br>• `0.017s @1` / `0.083s @5`: Hero intro (`pose_04`) enters left; standalone sheathed sword bobs center (`-70°`)<br>• `0.267s @16`: Sword begins tilt (`-70° → -34°`, `ease_in_cubic`)<br>• `0.34–0.52s`: `22` tapered calligraphic ink/neon wind arcs spiral inward (`r: 640px → 290px`)<br>• `0.44–0.68s`: Hero snaps into crouched quick-draw (`pose_01`) with `ease_out_back` + cyan echo<br>• `0.50–1.12s`: Radial halftone aura blooms behind hilt (`max_r: 180 → 560px`)<br>• `0.783s @47` / `0.84s`: Outer-in polarity flip begins (`paper_bg → void_bg`)<br>• `1.017s @61` / `1.100s @66`: Giant energy ring expands (`240 → 440px`), `58` spiral sparks ignite | Static studio camera (`subject moves`); crisp contact ground shadow (`opacity 0.20–0.24`) under character on light paper. |
| **Act 2** (`shot_002`) | `1.12s – 3.23s` | `f067 – f194` | • `1.117s @67`: Dark obsidian void locked; double-ring plasma halo + `16` dashed outer arcs + pulsing `3D` logo watermark<br>• `1.25–2.05s`: High-frequency charge tremble (`±4.5px X / ±3px Y`) + visor star glint<br>• `1.617s @97` / `2.117s @127`: Hero leaps into mid-air diagonal slash (`pose_02`, `2.06s+`) with `3`-layer afterimage trail (Lavender → Cyan → Lime)<br>• `2.617s @157` / `2.75s`: Hyperspeed diagonal dash + blazing 3-layer plasma blade beam (`44px / 22px / 10px`) cuts lower-left (`0, H*0.72`) → upper-right (`W, H*0.26`)<br>• `2.85–3.22s`: Kinetic impact camera shake (`shk → 11px`)<br>• `3.133s @188` / `3.217s @193`: HUD badge fades out (`3.05–3.20s`), wipe into Act 3 (`0.2s` transition) | Smooth camera move + high-energy beat surge (`2.50–3.15s` ring swells `+38px`). |
| **Act 3** (`shot_003`) | `3.23s – 3.83s` | `f194 – f230` | • `3.233s @194`: Minimalist pitch-black void (`BGR 10,5,3`) bisected by **1 arched razor slash curve** (`48`-segment polyline, `sin(s*π)*46px` arch)<br>• `3.23–3.68s`: Scabbard glides smoothly off lower-left edge (`ease_in_cubic`)<br>• `3.583s @215`: Racing star glint sweeps along slash line; tension shimmer `pulse` ramps `1.0 → 1.65`<br>• `3.817s @229`: Pre-tear peak right before `0.4s` flash/blur transition | `0.60s` dramatic breath hold (`code_render` precision); maximizes contrast before rift tear. |
| **Act 4** (`shot_004`) | `3.83s – 10.30s` | `f230 – f618` | • `3.833s @230`–`4.317s @259`: Razor slash tears open (`eye_half_w=880px`, `eye_half_h: 18 → 228px`, tilt `-15.5°`) with white-hot flash (`flash_fill`), `16px` tear shake, `36` flying crystal shards, and `18` lightning arcs stepped at `20fps` (`f // 3`)<br>• `4.42–5.08s` (`4.733s @284`, `5.050s @303`): Eyelid opens revealing detailed radial cyber iris + vertical slit pupil + glossy cornea highlights<br>• `6.117s @367`: Smooth push-in zoom (`0.95× → 1.24×` across `4.40–9.10s`)<br>• `7.167s @430`–`7.50s`: **Crisp Eye Blink** (`lid_open` dips `96%` shut at **`7.25s–7.29s`**, snaps back open; pupil contracts `15px → 10px`)<br>• `7.700s @462`–`8.183s @491` (**`8.0s` Vortex Morph**): Iris morphs (`7.88–8.35s`) into `12`-blade spinning vortex turbine + pulsing `3D` brand logo core<br>• `8.750s @525`–`9.183s @551` (**`9.25s` Cleave**): Blazing diagonal blade lance stabs top-right → bottom-left (`9.18–9.40s`) + `22px` impact shake; `16` spiderweb lightning bolts shatter outward (`9.38–9.88s`); flipped `pose_02` hero rockets across strike (`9.24–9.98s`)<br>• `9.683s @581`–`10.283s @617`: **Diagonal comic halftone wipe starts (`9.94s+`)** | Smooth push-in zoom (`0.95× → 1.24×`) + targeted shakes at `3.83–4.35s` and `9.20–9.85s`. |
| **Act 5** (`shot_005`) | `10.30s – 14.60s` | `f618 – f876` | • `10.300s @618`–`10.65s`: Comic halftone dot-matrix wipe completes transition back to light paper bisected by `-16.7°` speed-slash tracks<br>• `10.30–11.00s` (`10.800s @648`): Unsheathed blade executes `270°` tumbling flip onto `+16.5°` shared axis as scabbard enters from lower-left<br>• `11.00–11.75s` (`11.300s @678`): Blade glides collinearly (`ease_in_cubic`) straight into scabbard mouth via surgical half-plane clip<br>• **`11.75s @705`** (`11.800s @708`): **Precision Resheath Lock Shockwave** — expanding cyan/lime ring (`r: 24 → 240px`) + `12` radial click-lock energy needles; slash tracks fade (`11.80–12.18s`)<br>• `11.75–12.55s` (`12.300s @738`): Hero close-up push-in glide along sheathed sword (`scale 0.64 → 0.95`, `angle 16.5° → 19.0°`)<br>• `12.55–13.30s` (`12.800s @768`, `13.300s @798`): Whip rotation upright (`19° → 108°`, `scale 0.95 → 0.52`) to center; `pose_03` swagger hero enters left (`12.82s+`)<br>• **`13.483s @809`**: **Brand Seal Stamp Slam** — elastic `1.90× → 1.00×` slam (`ease_out_back s=1.35`) at `(W*0.75, H*0.55)`, `44` ink/neon splatter droplets, expanding `150 → 360px` ring, `11px` camera thud (`13.47–13.66s`)<br>• `13.48–14.583s @875`: Balanced 3-element hero settle (`Hero Left | Sword Center | Seal Right`) | Static studio camera with elastic whip/thud micro-motion. |

---

## 2. Exact Audio & Transient Sync Map (`sound.md` Forensics)

- **Loudness & Mix Profile**: Integrated loudness **`-18.2 dBFS`**, true peak **`-2.7 dBFS`**. Continuous music bed laid across cuts (`4.6 dB` delta at cuts vs `7.3 dB` within shots).
- **Music Bed**: **`129.2 BPM`** (half/double feel `64.6 / 258.4 BPM`), key **F major** (`0.831` confidence). Active energy body across **`3.0s – 9.5s`** (`44%` of total duration), with major structural section transitions at **`4.0s`** (Rift Eye ignition) and **`9.0s`** (Vortex peak into `9.25s` Cleave).
- **SFX Transient Table (Signal Candidates & Exact Visual Locks)**:

| Audio Timestamp | Frame (`@60fps`) | SFX Type | Visual Event Lock | Mixing / Placement Note |
| :--- | :--- | :--- | :--- | :--- |
| **`2.04s`** | `f122` | `pop` / surge | Mid-air slash leap (`pose_02` entrance @ `2.06s`) & Act 2 energy flare | Sharp transient punch; cut low-end mud below `80 Hz`. |
| **`2.82s`** | `f169` | `whoosh` | Blazing diagonal plasma blade beam streaks across vortex ring (`2.75–3.23s`) | Wide stereo sweep trailing into `3.23s` sudden beat-drop silence. |
| **`10.43s`** | `f626` | `whoosh` | Diagonal comic halftone dot-matrix wipe clears dark void back to light canvas | Crisp paper/air swipe layered over airborne sword spin. |
| **`11.48s`** | `f689` | `whoosh` / metallic slide | Blade glides collinearly into scabbard mouth (`11.00–11.75s`) leading to `11.75s` lock ring | Follow immediately with crisp metallic click-chime transient at `11.75s` (`f705`). |
| **`13.46s`** | `f808` | `whoosh` + heavy stamp slam | `390×390` Brand Seal Stamp slams onto right canvas (`13.48s` / `f809`) | Sub-bass thud (`50–90 Hz`) + crisp ink-splat transient peaking right on `f809`. |

> **Rule #16 Audio Purity**: Never include room-mic ambient noise or external speaker voice in the mix. Use clean music stems + dry library SFX placed strictly on the frame transients above.

---

## 3. Dual-Polarity Color Swap Guide

| Layer Role | Original Reference (*Scarlet / Ember Paper*) | Optimum Cyber-Aether Remake (*Cyan / Lime / Lavender / Platinum*) | OpenCV `BGR` Tuple (from `render_dimensional_blade.py`) |
| :--- | :--- | :--- | :--- |
| **Light Studio Canvas** | Warm Cream Textured Paper (`#F4EFE6`) | **Cool Platinum Studio Paper (`#EDF2F8`)** + `48px` blueprint micro-dots & `-4.5%` vignette | `(248, 242, 237)` (`PAPER_BGR`) |
| **Dark Energy Void** | Pitch Black / Deep Charcoal (`#060404`) | **Deep Obsidian Cyber Void (`#050812`)** + subtle radial indigo core glow | `(18, 8, 5)` (`VOID_BGR`) |
| **Primary Plasma / Glow** | Blazing Scarlet-Orange (`#FF4518`) | **Electric Hyper-Cyan (`#00F0FF`)** / Deep Cyan (`#00A5EB`) | `(255, 240, 0)` (`CYAN_BGR`) / `(235, 165, 0)` (`CYAN_DEEP_BGR`) |
| **Secondary Energy Accent** | Golden Amber Spark (`#FFB030`) | **Neon Acid-Lime (`#A8FF2E`)** | `(46, 255, 168)` (`LIME_BGR`) |
| **Tertiary Rim / Trail** | Crimson Ink / Rose (`#D62848`) | **Cyber Pastel-Lavender (`#B99BFF`)** / Violet (`#764EFF`) | `(255, 155, 185)` (`LAV_BGR`) / `(255, 78, 118)` (`VIOLET_BGR`) |
| **White-Hot Core** | Warm Ivory White (`#FFF8EE`) | **Ice White Core (`#F2FFFF`)** | `(255, 255, 242)` (`ICE_BGR`) |
| **Calligraphic Ink / Trim** | Sumi Black (`#141010`) | **Obsidian Ink (`#0E141E`)** | `(30, 20, 14)` (`INK_BGR`) |

---

## 4. Signature Procedural VFX Recipes

### A. Two-Scale Optical Bloom (`apply_optical_bloom`)
Accumulate all additive energy (rings, sparks, plasma beams, lightning, visor glints, afterimages) into a separate `float32` `glow` buffer, then composite over `canvas`:
1. **Tight Hot Core (`1/2` resolution)**: Downscale `glow` to `960×540` (`INTER_AREA`), apply `GaussianBlur(sigmaX=5.5, sigmaY=5.5)`, upscale to `1920×1080`.
2. **Wide Neon Scatter (`1/4` resolution)**: Downscale `1/2` grid to `480×270`, apply `GaussianBlur(sigmaX=10.5, sigmaY=10.5)`, upscale to `1920×1080`.
3. **White-Hot Plasma Roll-Off**:
   - `total_glow = glow * 0.85 + b1_up * tight_gain + b2_up * wide_gain` (`tight_gain=0.90–1.15`, `wide_gain=0.55–0.80`).
   - `out = canvas + total_glow`; compute `excess = max(out - 245.0, 0.0)` and bleed `excess.mean(axis=2, keepdims=True) * 0.55` back into all RGB channels so overlapping cyan/lime energy naturally clips to white-hot plasma instead of flat neon.

### B. Diagonal Comic Halftone Shatter Wipe (`make_halftone_field` + `apply_halftone_wipe_to_paper`)
Runs seamlessly across **`9.94s – 10.65s`** (`f596–f639`):
1. **32° Screen-Tone Grid**: Rotate `(x, y)` by `32°`, tile into `15px` cells, compute normalized radial dot distance `dot_r = sqrt(fx² + fy²) / 0.7071`.
2. **Organic Cluster Cloud**: Blend two cubic-upscaled smooth noise grids (`27×48` @ `0.65` + `54×96` @ `0.35`).
3. **Slash-Aligned Distance Field**: `cy_line = H*0.50 - 0.30*(x - W*0.50)`, `dist_line = |y - cy_line| / (H*0.62)`.
4. **Threshold &AA**: `front = wipe_p * 1.48 - dist_line + (cloud - 0.5) * 0.42`. Solid paper where `front > 0.42`, dark void where `front < 0.0`, halftone dots where `dot_r < (front / 0.42) * 1.05`, softened with `(3, 3)` `sigma=0.5` Gaussian AA, topped with `48` cyan/lime/ink splatter droplets along the expanding diagonal front.

### C. Surgical Half-Plane Resheath Clip (`clip_halfplane`)
To slide `blade_unsheathed.png` smoothly *inside* `scabbard_clean.png` (`11.00s–11.75s`) without any blade tip poking out the back:
- Align both along `axis_deg = 16.5°` with unit vector `(ux, uy) = (cos 16.5°, -sin 16.5°)`.
- Compute world scabbard mouth `(mx, my) = (sc_cx + ux * 385 * sc_scale, sc_cy + uy * 385 * sc_scale)`.
- Pass `clip_halfplane=(mx, my, -ux, -uy)` to `blit_rgba_transformed`: compute `signed = (x - mx)*(-ux) + (y - my)*(-uy)` and multiply sprite alpha by `clip((1.5 - signed) / 3.0, 0, 1)` for a clean 3px feathered seam right inside the scabbard locket, then draw the scabbard sprite on top.

---

## 5. CPU-Safe Windows Assembly & Zero-Defect 3-Checkpoint QC Gate

### A. CPU-Safe Render & FilmCraft CLI Assembly (Zero Laptop GPU Load)
1. **Procedural Video Pass (`scripts/render_dimensional_blade.py`)**:
   ```powershell
   # Fast Checkpoint 2 Preview (16 diagnostic keyframes)
   python scripts/render_dimensional_blade.py --preview

   # Full 876-frame 1080p60 render (4 CPU workers, libx264 CRF 16, zero GPU)
   python scripts/render_dimensional_blade.py --full
   ```
2. **FilmCraft Timeline Export (MANDATORY `--gpu-rendering off`)**:
   ```powershell
   # Lightweight 50% CPU preview
   filmcraft-cli --project dimensional_blade.fcproj export preview_cpu.mp4 --format h264 --gpu-rendering off --scale 0.5

   # Final CPU reference master
   filmcraft-cli --project dimensional_blade.fcproj export Dimensional_Blade_Final_1080p60.mp4 --format h264 --gpu-rendering off
   ```
3. **FFmpeg Audio-Video Mux Fallback (Throttled CPU)**:
   ```powershell
   ffmpeg -y -threads 4 -i VideoOnly.mp4 -i AudioMix.wav -c:v copy -c:a aac -b:a 192k -shortest Dimensional_Blade_Master.mp4
   ```

### B. Mandatory Zero-Defect 3-Checkpoint QC Gate
Never mark a render complete until all 3 checkpoints pass without a single visible/audible defect:
1. **Checkpoint 1 — Cutout & Alpha Matte Integrity**:
   - Run `qc_frame_crosscheck.py --cutouts-dir <assets_dir>` and visually inspect every character pose, blade, scabbard, and logo PNG for `0%` background leak, clipped limbs/caps, interior holes, or dark fringe halos.
2. **Checkpoint 2 — Per-Act / Transition Keyframe Verification**:
   - Run `--preview` (`16` key diagnostic frames: `f010, f035, f062, f096, f148, f186, f212, f248, f320, f437, f515, f558, f612, f675, f706, f822`). Verify light-to-dark flip (`0.84–1.16s`), `7.25s` blink, `8.0s` vortex logo, `9.25s` cleave, `10.3s` halftone wipe, `11.75s` resheath lock, and `13.48s` seal slam.
3. **Checkpoint 3 — Audio Sync & Pre-Completion Full Frame-by-Frame Review**:
   - Confirm SFX transients align to exact impact frames (`2.04s`, `2.82s`, `10.43s`, `11.48s`/`11.75s`, `13.46s`/`13.48s`) with no clipping (`peak <= -1.0 dBFS`) and zero external room audio.
   - Extract `0.25s` contact sheets (plus `0.10s` around `3.23s`, `3.83s`, `9.25s`, `10.30s`, `11.75s`, `13.48s`) via `rea-video tiles` or `qc_frame_crosscheck.py`, run `rea-video compare` if remaking a reference, **watch the final `.mp4` directly**, and loop fixes until `0%` defects remain.
