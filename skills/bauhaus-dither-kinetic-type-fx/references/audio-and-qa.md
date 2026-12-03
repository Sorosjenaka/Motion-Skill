# Audio Sync, Pose Audit & Windows CPU-Safe QA (`bauhaus-dither-kinetic-type-fx`)

## 1. Forensics From Reference Audio (`4.mp4`)

Measured directly from `stems/original.wav`, `music.wav`, and `vocals.wav` (`forensic_metrics.json`):
- **Reference Tempo & Key**: `134.2 BPM` (`F major`), median measured inter-onset interval **`0.46s`** (`130.43 BPM` vocal/percussion onset clock).
- **Stem Measurements**:
  - `original.wav`: `44100 Hz`, **`9.706s`**, RMS `-11.14 dBFS`, Peak `0.00 dBFS`
  - `music.wav`: `44100 Hz`, `9.706s`, RMS `-11.91 dBFS`, Peak `0.00 dBFS`
  - `vocals.wav`: `44100 Hz`, `9.706s`, RMS `-19.83 dBFS`, Peak `-2.99 dBFS`
- **Strong Measured Onset Peaks (seconds)**:
  `[0.12, 0.56, 1.02, 1.78, 2.22, 2.52, 2.96, 3.42, 4.32, 4.62, 4.92, 5.36, 5.82, 6.72, 7.32, 7.76, 8.22, 8.82]`
- **CRITICAL REMAKE AUDIO RULE**: Because `4.mp4`'s audio cut ends early at `9.71s` (`ends_early`), never ship an edit with 9+ seconds of accidental dead silence! Either:
  1. Fit your entire 5-act cut tightly inside **`10.0–12.0s`** aligned to your track phrase, OR
  2. Master a **continuous unlooped `16–19s` `48 kHz` audio track** carrying music/reverb tail all the way through Act 5's eye shrink outro.

---

## 2. Beat-Locked Audio Mastering (`soundcraft-cli.exe`)

1. Resample chosen stem/song via `soundcraft-cli.exe convert src.wav song_48k.wav --rate 48000 --bit-depth 16`.
2. Optional ultra-clean digital click / sub-bass thump / glitch blip SFX on polarity switches (Act 1 -> 2, Act 2 -> 3, Act 3 -> 4), mixed subtly (`-14 dB` below music RMS).
3. Normalize & limit:
   ```bash
   soundcraft-cli.exe convert pre.wav norm.wav --rate 48000 --bit-depth 24 --normalize
   ffmpeg -y -threads 4 -i norm.wav -af "loudnorm=I=-14:TP=-1.5:LRA=11,alimiter=limit=0.84:level=disabled:attack=2:release=40" -c:a libmp3lame -b:a 192k -ar 48000 master.mp3
   ```

---

## 3. Pre-Render Multi-Pose Diversity Gate & Windows Monorepo Hygiene

1. Per global rule `character-pose-variety.md`, run:
   ```bash
   python "<skill>/scripts/audit_pose_variety.py" --file src/compositions/<Comp>.tsx --strict
   ```
   Confirm `"passed": true`, `"warnings": []` (e.g., `14/14` unique poses across 4 heroes — zero static pose reuse or adjacent duplicates).
2. **Remotion `pnpm` Drive-Move Hygiene (Windows)**: If workspace was relocated across drives (e.g. C: -> D:) and `npx remotion bundle` throws `Cannot find module`, run `pnpm install` inside `shortform-9x16-studio` to repair Windows NTFS `.pnpm` junctions.
3. **Remotion Pre-Render Checkpoint Stills (Mandatory Before Full 300f Render)**: Render key mid-motion & peak-surge edge frames across all 5 acts (`f025`, `f074`, `f140`, `f192`, `f252`, `f262`, `f270`, `f292`) and inspect them with `read_file` to catch any text-character collisions, wide hat/limb touches, or stage-bar overhang BEFORE spending time on full render.

---

## 4. CPU-Safe Windows Render & Zero-Defect Hard Gate

- **Mandatory CPU-Safe CLI Flags**:
  - Bundle: `npx remotion bundle src/index.ts --out-dir out/qa/<bundle_dir>`
  - Render: `npx remotion render out/qa/<bundle_dir> <CompId> out/raw.mp4 --codec=h264 --crf=16 --pixel-format=yuv420p --concurrency=2 --overwrite`
  - Mux: `ffmpeg -y -threads 4 -i out/raw.mp4 -i audio.mp3 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -b:a 192k -ar 48000 -shortest -movflags +faststart out/MASTER.mp4`
- **Hard Gate Checklist Before Completion**:
  1. **Cutout Audit**: Check character PNGs with `prep_bauhaus_assets.py --audit-out` on `#000000`, `#E00042`, `#F6C60F` + `qc_frame_crosscheck.py --cutouts-dir` (`"cutout_issues": []`) + visual check (zero enclosed-pocket fills under headbands/straw hats/arms!).
  2. **Post-Render Checks**:
     - `ffprobe -count_frames` verifies exact resolution (`1080×1080`), `30/1` fps, `300` frames (`10.000000s`), and `aac` `48000 Hz` stereo audio.
     - `certutil -hashfile ... SHA256` identical across workspace `out/` and destination copy.
     - `ffmpeg -af volumedetect` shows `max_volume < 0.0 dB` (observed `-4.3 dB` / mean `-15.6 dB`, zero clipping).
     - `qc_frame_crosscheck.py --interval 0.25` reports `frozen_runs: []` and no dead-black drops (`frame 0` >= `2.5` lum with visible center pop-in).
  3. **Final Visual & Video Review**: Inspect EVERY `qc_sheet_*.jpg` (checking `00.00s` intro, Act 3 pan end, Drop 3 surge peak, and `09.00s` outro emergence) AND play the final `.mp4` directly with `read_file` before reporting completion.
