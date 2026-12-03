# Audio Mastering, Matte Repair & V2 Zero-Defect Hard Gate (`cinematic-ui-journal-amv-fx`)

## 1. Acoustic Map & Audio Selection (`5.mp4` Reference)

Measured from `5.mp4` (`147.7 BPM` / half-time `73.8 BPM` dramatic orchestral ballad in `C major`):
- **`0.00–11.20s` (Minimal Vocal + Bass Intro)**: Sparse intro & spoken quote pause (`11.20–12.40s`: *"I would do it all over again"*) bridging Acts 1–3.
- **`12.40–22.50s` (Orchestral Brass & Vocal Climax)**: Powerful chorus swells (`Let the sky fall... / face it all`) driving the diagonal portal split (Act 4), 3D Holographic Tablet (Act 5), Sketchbook/Amber Split (Act 6), and iMessage + `"FACE IT ALL"` keyboard climax (Act 7).
- **`22.50–29.20s` (Acoustic Resolution & Fade)**: Concrete `"Together"`, dripping spray seal, and warm duet fade (`Act 8`).

### Choosing Audio Mode Correctly
1. **Original Full Track Requested (*"lagu nya buat jadi seperti video original nya"*)**:
   - **NEVER use stem-stripped `music.wav`!** Users expect the full vocal chorus & signature orchestral/SFX punch from the source video.
   - Extract & normalize cleanly to `48000 Hz` stereo MP3/WAV with a gentle look-ahead peak limiter (`< -1.0 dB` ceiling) and subtle `0.18s` end fade via `scripts/prep_cinematic_v2.py master-audio`:
     ```bash
     python scripts/prep_cinematic_v2.py master-audio "<reference.mp4>" "<out_audio.mp3>" --duration 29.200 --limit 0.84
     ```
   - Verified output telemetry: `48000 Hz`, stereo, `29.20s`, `256 kbps`, `mean_volume: -14.6 dB`, `max_volume: -1.3 dB`.
2. **Custom Original / Composed Bed (`SoundCraft CLI`)**:
   - Keep `max_volume <= -1.0 dB` (`loudnorm=I=-14:TP=-1.5:LRA=11`), layer subtle metallic dings/clicks/whip whooshes at act transitions, and strictly maintain **Rule #16** (zero ambient microphone bleed).

---

## 2. Low-RAM Windows Matte Repair, Logo Cleanup & Wall Healing

Headless neural matting (`birefnet-general-lite`) can throw `bad allocation` under `< 1 GB` free physical RAM on Windows, and `u2net` occasionally eats bright cool-grey sleeves/hands on bright studio walls:

1. **`prep_cinematic_v2.py repair-matte`**: Uses pure-NumPy/Pillow border-connected flood-fill against each scanline's smooth grey studio background median + `MinFilter(3)` + sub-pixel alpha feathering (0 neural memory overhead, `100%` solid fingers/gloves/armor!).
2. **`prep_cinematic_v2.py clean-logo`**: Keeps only the largest connected alpha island in exported 3D logo PNGs (`optimum_logo_3d_clean.png`) and smooths outer alpha fringes by ~`0.75px` so logos glow cleanly against dark OLED bezels without edge sparkles.
3. **Textured Background Healing (Never Flat Oval Patches)**: When replacing old painted symbols on textured concrete walls (`env_corridor_vault_16x9.jpg`), clone a nearby clean concrete crop directly onto the target region with a `GaussianBlur(14)` alpha feather in Python rather than layering a flat dark CSS ellipse over grainy plaster!

---

## 3. Mandatory Pre-Render & Post-Render Hard Gate (V2)

Run EVERY check strictly on **Disk D** in CPU-safe mode:

1. **Code, Pose & Copy Audit (`--strict`)**:
   ```bash
   python "C:\Users\FATHUR\.gemini\config\skills\cinematic-ui-journal-amv-fx\scripts\audit_cinematic_v2.py" \
     --comp "src/compositions/<Comp>.tsx" \
     --modules "src/components/cinematic/CinematicModules.tsx" \
     --assets-dir "public/assets/<folder>" \
     --forbid-poses "<excluded_pose_names>" \
     --strict
   ```
   Confirms `18/18` unique character PNGs (`0` duplicates), `0` excluded poses, `0` leaked template strings (`thanks for 1k`, `1000`, `eg lords`, `rhdwerha`, `joel`), and `0` missing files.

2. **Type-Check & Bundle (`Windows`)**:
   ```powershell
   npx tsc --noEmit
   npx remotion bundle src/index.ts --out-dir out/qa/<bundle_v2>
   ```

3. **All-Act Checkpoint 2 Stills (`11` keyframes @ `--concurrency=2`)**:
   - Inspect Act 1 (`f024`), Act 2 Corridor (`f115`), Act 2 Guitar (`f185`), Act 3 Red Strings (`f285`), Act 4 Glass Portal (`f435`), Act 5 3D Tablet (`f478`), Act 5 CRT Spikes (`f512`), Act 6 Sketchbook (`f536`), Act 7 Bliss + Keyboard (`f655`), Act 8 Spray Stencil (`f742`), and Act 8 Closing Duet (`f810`) via `read_file` BEFORE rendering all `876` frames!

4. **CPU-Safe 876-Frame 1080p Render & Final Hard Gate**:
   ```powershell
   npx remotion render out/qa/<bundle_v2> <CompId> out/raw.mp4 --codec=h264 --crf=16 --pixel-format=yuv420p --concurrency=2 --overwrite
   ffmpeg -y -threads 4 -i out/raw.mp4 -i public/assets/audio/<master.mp3> -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -b:a 256k -ar 48000 -shortest -movflags +faststart out/MASTER.mp4
   ```
   Verify all four post-render gates:
   - `ffprobe -v error -count_frames ...` (`h264`, `1920x1080`, `30/1`, `nb_read_frames: 876`, `29.20s`, `aac 48000 Hz` stereo).
   - `certutil -hashfile ... SHA256` identical across workspace `out/` and final Disk D root copy.
   - `ffmpeg -af volumedetect` (`max_volume < 0.0 dB`, dynamic loudness verified).
   - `python ".../qc_frame_crosscheck.py" --video "...MASTER.mp4" --interval 0.5 --out out/qa/<qc_dir>` (`black_frames: []`, zero mid-video `frozen_runs`), PLUS inspect EVERY `qc_sheet_*.jpg` and watch the final `.mp4` with `read_file`!
