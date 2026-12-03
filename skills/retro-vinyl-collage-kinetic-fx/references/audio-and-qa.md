# Audio Analysis, Sync, Pose Gate & Windows CPU-Safe QA (`retro-vinyl-collage-kinetic-fx` V2)

## 1. Forensics From Reference Audio (`3.mp4`)

Measured directly from separated stems (`forensic_metrics.json`) using `rea-video` + RMS onset envelope:
- **Cadence & Tempo**: Upbeat rock-pop drive; onset peaks arrive every **`~0.42s`** median inter-onset interval (`~142.86 BPM` IOI median / `157.89 BPM` harmonic autocorrelation).
- **Strong Onset Grid (seconds)**:
  - **Cycle 1 downbeats**: `[0.06, 0.51, 0.95, 1.35, 1.70, 2.16, 2.46, 2.78, 3.20, 3.59, 3.90, 4.33, 4.75, 5.00, 5.44, 5.85, 6.20, 6.75, 7.00, 7.42, 7.86, 8.22]`
  - **Cycle 2 downbeats**: `[8.49, 9.07, 9.50, 10.02, 10.31, 10.58, 11.09, 11.39, 11.70, 12.13, 12.45, 12.80, 13.20, 13.48, 13.73, 14.00, 14.34, 14.59]`
  - **Sync Rule**: Align key module cuts directly onto strong onset transients (`0.97s` framed inset, `2.17s` piano wipe, `2.60s` grid clip, `4.00s` sunburst punch, `6.27s` parchment wipe, `8.20s` Cycle 2 reset, `15.60s` outro lineup).

---

## 2. Continuous Unlooped 48 kHz Audio Mastering (`scripts/build_vinyl_audio.py`)

- **Never Awkwardly Loop a Short Vocal Hook**: Match visual cycles strictly to a continuous `17.00s` (or natural phrase) unlooped track so phrasing builds organically through the outro instead of jarring repeats.
- **Bundled CLI Pipeline**:
  ```bash
  python scripts/build_vinyl_audio.py --input <source.wav> --output public/assets/audio/master_17s.mp3 --duration 17.00 --fade-out 0.18
  ```
  Internally invokes `soundcraft-cli.exe` (`48000 Hz`, 24-bit normalize) + FFmpeg (`-threads 4`, `loudnorm=I=-14:TP=-1.5:LRA=11,alimiter=limit=0.84:level=disabled:attack=2:release=40`, `192k`, `48000 Hz`).

---

## 3. Pre-Render Pose Diversity Audit Gate (`scripts/audit_pose_variety.py`)

Before bundling or rendering the final composition, verify every repeated character uses distinct poses across Cycle 1, Cycle 2, and Outro:
```bash
python scripts/audit_pose_variety.py --file src/compositions/<Comp>.tsx --strict
```
- Groups `<pose>.png` / prop references (`zineHero`, `insetHero`, `hero`, `gridHero`, `punchHero`, `sunburstHero`, `finderHero`, `depthHero`, `centerDisc`, `orbitDisc`, `roster`) by base character stem.
- Fails (`exit 1` under `--strict`) if any character appearing `>= 2` times uses the exact same pose asset in `> 50%` of shots or repeats an identical pose in adjacent modules.

---

## 4. CPU-Safe Windows Render & Zero-Defect Pre-Completion Hard Gate

- **Mandatory CPU-Safe CLI Flags**:
  - Typecheck & Bundle:
    ```bash
    npx tsc --noEmit
    npx remotion bundle src/index.ts --out-dir out/qa/<bundle_dir>
    ```
  - Stills Spot-Check (Render Modules 1–8 key frames into `out/qa/<stills>/` & visually inspect every PNG BEFORE full render).
  - Full Render & Mux:
    ```bash
    npx remotion render out/qa/<bundle_dir> <CompId> out/<name>_raw.mp4 --codec=h264 --crf=16 --pixel-format=yuv420p --concurrency=2 --overwrite
    ffmpeg -y -threads 4 -i out/<name>_raw.mp4 -i public/assets/audio/master_17s.mp3 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -b:a 192k -ar 48000 -shortest -movflags +faststart out/<name>_MASTER.mp4
    ```
- **Hard Gate Checklist Before Declaring Done**:
  1. **Cutout Audit (`0%` bleed/halo)**: Inspect every `<pose>.png`, `_sil.png`, and `_disc.png` on `#CD8334` amber & `#CECBBF` parchment via `prep_vinyl_assets.py` audit sheet AND `qc_frame_crosscheck.py --cutouts-dir` (`"cutout_issues": []`).
  2. **Pose Variety Audit**: Confirm `audit_pose_variety.py --strict` passes (`0` recycled static poses on recurring heroes).
  3. **Post-Render Telemetry**:
     - `ffprobe -v error -count_frames -show_entries stream=codec_type,codec_name,width,height,r_frame_rate,nb_read_frames,sample_rate,channels,duration -of json <MASTER.mp4>` (`510` frames, `17.000000s`, `48000 Hz stereo`).
     - `certutil -hashfile` SHA256 matches identically between `out/` and final destination copy.
     - `ffmpeg ... -af volumedetect` shows `max_volume < 0.0 dB` (no clipping).
     - `python qc_frame_crosscheck.py --video <MASTER.mp4> --interval 0.25 --out out/qa/<qc_dir>` confirms `"black_frames": []` and `"frozen_runs": []`.
  4. **Visual & Audio Confirmation**: Visually inspect EVERY generated `qc_sheet_*.jpg` AND play the final `.mp4` directly via `read_file`. Fix any occlusion, clipping, halo, or floating-foot defect immediately and re-verify before reporting completion.
