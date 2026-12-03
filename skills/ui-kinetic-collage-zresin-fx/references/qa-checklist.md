# Zero-Defect Hard-Gate QC Checklist

Never mark a render complete until EVERY checkpoint below passes with zero defects:

## Checkpoint 1 — Cutouts, Alpha Mattes & Textures
- Run `python qc_frame_crosscheck.py --cutouts-dir public/assets/cutouts` -> **`cutout_issues: []` (`0` detached islands or clipped borders)**.
- Visually inspect every baked halftone, sticker, duotone, and TextureCraft PNG via `read_file`:
  - Confirm **0% dark scalp crescents** or background halo artifacts on character heads/limbs.
  - Confirm worn-metal texture overlays on blue/orange layers use greyscale `*_roughness.png` (`overlay`/`soft-light`), not rusty red `*_albedo.png`.

## Checkpoint 2 — All-Beat Stills (`14+ frames`)
- Bundle once (`npx remotion bundle ...`) and render stills across every beat before full render (e.g., `58, 92, 136, 180, 228, 285, 345, 412, 445, 472, 492, 535, 574, 625`).
- Visually inspect EVERY still via `read_file` checking specifically for:
  - **Diagonal 3D Page Peel (`Beat 09`)**: crisp folded triangle + dark void (`0` faint square linear-gradient shadow rectangle).
  - **Caution Slam (`Beat 11`)**: both stacked headline lines (`ZERO MISSED` top, `SLOTS` bottom) clearly legible around the warning triangle (`height: 830`, `fontSize: 205`).
  - **Metallic Logo Sheen (`Beat 12`)**: sheen sweep masked strictly inside the transparent PNG wordmark strokes (`WebkitMaskImage`), with zero rectangular box edges outside the letters.

## Checkpoint 3 — Full Song Audio & Loudness
- Inspect generated `.mp3` directly via `read_file` (listen end-to-end):
  - Verify the **full original song (`vocals + beat`)** is present and bright (`00:00 -> 22:00`), splice transitions have no clipped syllables or clicks, only subtle accent SFX sit cleanly beneath, and tail fades smoothly.
- Run `ffprobe` (`48000 Hz`, `stereo`, `aac`/`mp3`, exact frame/duration match) and `ffmpeg -threads 4 -i ... -af volumedetect -f null NUL` -> **`max_volume <= -1.0 dB`**.

## Checkpoint 4 — Final Render Audit & Direct Video Playback
- Run `qc_frame_crosscheck.py --interval 0.25` -> **`black_frames: []`** and **`frozen_runs: []`**.
- Note: `qc_frame_crosscheck.py` packs 4 tiles horizontally with **`0px` gutter padding** — if a zoomed sweeping pill (`Beat 08`) touches the frame border, inspect adjacent frames or the video directly rather than misreading across column borders.
- Run `rea-video tiles --every 0.1` across rapid transitions (`14.0–18.7s` and `18.0–20.5s`) and inspect EVERY contact sheet via `read_file`.
- Play/watch and listen to the final `.mp4` end-to-end via `read_file` after the final remux.
