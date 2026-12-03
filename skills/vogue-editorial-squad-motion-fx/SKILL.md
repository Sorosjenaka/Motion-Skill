---
name: vogue-editorial-squad-motion-fx
description: >-
  Full HD 16:9 (1920x1080 @ 30fps, 22.00s / 660 frames / 13 beats @ 109.31 BPM) multi-character Vogue
  Editorial Squad showcase motion-graphics system reverse-engineered via rea-video (`code / template
  render 100%`) and production-hardened on Windows with Remotion, SoundCraft CLI, FFmpeg, and CPU-safe
  `birefnet-general-lite` neural matting. Use whenever turning 4–6 3D chibi/mascot heroes and real
  product/protocol metrics into a high-fashion editorial showcase featuring Crimson (`#B91C1C`) / Swiss
  Paper (`#F4F4F5`) / Obsidian (`#06070A`) polarities, non-fading selective crimson color locks in
  silver-gelatin B&W, torn-paper splits, spinning vinyl turntable, camera LCD viewfinder, 3D open
  magazine spread, studio Polaroid contact sheet, 6-hero runway lineup, and kick-locked full-song audio.
---

# Vogue Editorial Squad Motion-FX (`vogue-editorial-squad-motion-fx`)

Reverse-engineered via **`rea-video`** from reference video (`768x576 @ 20fps`, `11.75s`, `110 BPM` / `109.31 BPM` downbeat-locked, `code_render: 1.0`, `confidence: 0.877`), expanded cleanly to a **`22.00s` (`660 frames @ 30fps`) 13-beat 1920x1080** multi-character Vogue Editorial showcase with **CPU-safe `birefnet-general-lite` neural matting**, **SoundCraft CLI** kick-locked full-song arrangement, and a strict **Zero-Defect Pre-Completion Hard Gate**.

---

## 1. End-to-End 5-Stage Production Pipeline

1. **Stage 1 — Casting, Chibi Proportions & Pose Prep**
   - Supports **4 to 6 unique 3D chibi characters** across beats (optimal: 6 heroes — two duos, two spotlight/split features, one 3+3 double-spread magazine, one 6-hero runway).
   - **Proportion Guard**: Keep compact/round mascot heroes truly **chibi-proportioned** (~1:1 head-to-body ratio) even when dressing them in luxury editorial outfits (overcoats, suits, scarves). Keep forehead-mounted goggles **high above the brows** so eyes/expressions stay 100% unobstructed, and enforce clean smooth rounded chibi fingers (**zero finger webbing or fish-fin spikes**).
   - Never leave internal project codewords or stale character names (`Frosty`, badges like `6 HEROES · 1 LAYER`) inside HUD telemetry labels — match exact hero names (`SUNDAY`, `SOROS`, `BASTER`, `DIKZY`, `JULTOSHI/PHANTOM`, `OPTIMUM`).

2. **Stage 2 — CPU-Safe Neural Matting & 4× Zoom Audit (`./scripts/prep_vogue_neural_cutouts.py`)**
   - Use `rembg` **`birefnet-general-lite`** (`224 MB`) on **`CPUExecutionProvider`** with `onnxruntime.SessionOptions()` (`enable_cpu_mem_arena=False`, `enable_mem_pattern=False`, `intra_op_num_threads=4`) — never use classical OpenCV GrabCut geometric rectangles (which leak grey shoulder/boot blocks on dark suits and `#2E2E2E` crust on white paper) and avoid the 973 MB full `birefnet-general` model on 8 GB RAM Windows systems (`BFCArena` 822 MB OOM risk).
   - Always run `decontaminate_edges_rgba(solid_thresh=232)`, `polish_smooth_texture_rgba(target_h=1350)` (smoothing BEFORE/WITH edge polish so textures are never grainy/blurry), multi-pose sheet pre-masking, and selective color locking (`detect_dikzy_crimson_hair_mask`) for B&W variants.
   - Audit every cutout at **4× zoom** against dark purple `(56,12,56)`, crimson `(28,28,185)`, and pure white `(245,244,244)` paper (`qc_frame_crosscheck.py --cutouts-dir` -> `"cutout_issues": []`) before bundling.

3. **Stage 3 — Kick-Locked Full-Song Audio (`./scripts/build_vogue_audio.py`)**
   - Preserve the full original song (`vocals + beat`) cleanly without vocal-stripping wash.
   - Resample via **`soundcraft-cli.exe`** (`48 kHz`), align bar loops strictly on low-passed kick peaks (`match_kick_peak`, `109.31 BPM`, `lead_s=0.228s`, `0.012s` equal-power `sin/cos` crossfades), layer only **4 subtle editorial accents** (`f172` shutter click, `f212` page flip, `f296` sub snap, `f564` prism whoosh), normalize to `-14.2 dB` mean / `-4.0 dB` max peak (`<= -1.0 dBTP` limiter).

4. **Stage 4 — 13-Beat / 22.00s Remotion Composition (`./references/shot-map.md`)**
   - Render `OptimumVogue16x9` (`1920x1080`, `30fps`, `660f`) using `--out-dir` on `remotion bundle`, verify 6 key beat stills pixel-by-pixel (`Checkpoint 2`), then render `--codec=h264 --crf=16 --pixel-format=yuv420p --concurrency=2` and mux `-c:v copy -c:a aac -b:a 192k -ar 48000` with `ffmpeg -threads 4`.

5. **Stage 5 — Zero-Defect Pre-Completion Hard Gate**
   - Run `ffprobe -count_frames` (`nb_read_frames=660`, `22.00s`), `SHA256` copy verification, `volumedetect`, and `qc_frame_crosscheck.py --interval 0.25` (`black_frames: []`, `frozen_runs: []`), then visually inspect **all** `qc_sheet_*.jpg` sheets AND play the final `.mp4` directly via `read_file`.

---

## 2. Visual System Tokens & Framing Rules

| Role | HEX | Editorial Function |
| :--- | :--- | :--- |
| **Editorial Crimson** | `#B91C1C` | Magazine mastheads, Beat 01 bezel, left triptych pills, Beat 08 cover backdrop |
| **Deep Crimson / Blood** | `#7F1D1D` / `#DC2626` | Radial volumetric glows, highlighter accents, active telemetry borders |
| **Swiss Paper / Warm** | `#F4F4F5` / `#ECECEE` | Clean archival paper grids (`Beats 02, 07-L, 09-R, Polaroid frame`) |
| **Void Obsidian / Ink** | `#06070A` / `#090A0E` | High-contrast stage floors, B&W portrait cards, Beat 11 runway, Beat 13 finale |
| **Archival Silver / Muted** | `#E5E7EB` / `#9CA3AF` | Hairlines, editorial borders, secondary caption metadata |

- **Deterministic Offline Windows Fonts**:
  1. `Impact` / `Haettenschweiler` / `'Franklin Gothic Demi Cond'` — condensed punchy headlines (`MUMP2P`, `OPTIMUM`, `RONIN`)
  2. `Georgia` / `'Times New Roman'` — Vogue editorial masthead serif (`VOGUE`, `OPTIMUM` cover)
  3. `'Segoe UI Variable'` / `'Segoe UI'` — crisp UI cards and body sublabels
  4. `'Consolas'` / `'Cascadia Mono'` — HUD telemetry, slot counts, latency callouts (`p95 178ms`)
- **Zero-Defect Framing**: Keep Beat 11 6-hero lineup `dollyScale` gentle (`[1.0, 1.035]`, heights `445–555px`) so tall/wide hats or helmets never touch the top `OPTIMUM` masthead or overlap neighboring shoulders. Keep continuous micro-motion in every beat so `frozen_runs` is empty.

---

## 3. Bundled Scripts & Detailed References

- **Scripts (`./scripts/`)**:
  - [prep_vogue_neural_cutouts.py](./scripts/prep_vogue_neural_cutouts.py) — CPU-safe `birefnet-general-lite` neural matte extractor, Soros hair-gap cleaner, non-fading RGB-ratio selective crimson B&W baker, and 4× zoom QA generator.
  - [build_vogue_audio.py](./scripts/build_vogue_audio.py) — `soundcraft-cli.exe` kick-locked `109.31 BPM` full-song 22.00s splicer + 4 subtle editorial SFX + `-14 LUFS` master.
- **References (`./references/`)**:
  - [shot-map.md](./references/shot-map.md) — Exact 13-beat / 660f (`22.00s`) timeline, multi-character slot matrix, and Beat 11 layout constants.
  - [neural-matting-and-qa.md](./references/neural-matting-and-qa.md) — BiRefNet Lite memory-safe setup, Soros hair pocket cleanup, Dikzy crimson lock, and Hard Gate checklists.
  - [audio-and-toolchain.md](./references/audio-and-toolchain.md) — `rea-video` reference telemetry, SoundCraft/Remotion/FFmpeg CPU-safe flags, and Windows CLI gotchas.
