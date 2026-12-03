# Audio Telemetry & Zero-Defect QC Checklist (`crimson-cosmos-kinetic-lyric-3d-fx`)

## 1. Acoustic Stem & Beat Sync Measurements (`1.mp4`)
- **Source Stems (`44.1 kHz` -> resample to `48 kHz Stereo` for mastering)**:
  - `original.wav`: `18.62s`, RMS `-13.28 dBFS`, Peak `0.00 dBFS`
  - `vocals.wav`: Active lead vocal (`Die With A Smile`), RMS `-16.87 dBFS`, Peak `-2.87 dBFS`
  - `music.wav`: Instrumental bed, RMS `-16.31 dBFS`, Peak `-0.25 dBFS`
- **Tempo & Rhythm (`moodreel music` / `moodreel sync`)**:
  - **BPM**: `105.323 BPM` (`8` bars, `33` beats, `12` kicks, `12` snares, `27` hats)
  - **Sync Fingerprint**: Downbeat shake `+4.88px` (`half-life 42ms`); `33%` of punches land within 1 frame of the beat (`median offset +12ms`).
- **Mastering Rule**:
  - Normalize final `48 kHz` stereo mix via `soundcraft-cli.exe` + FFmpeg `alimiter` to **`-14.0` dBFS mean / `<= -1.0 dB` peak** (`0%` clipping).
  - Never use room-mic audio (Rule #16); keep vocal phrasing tightly locked to kinetic word entrances (`"If the world was ending..."` in Act I, `"I'd wanna be next to you"` in Acts II–III, `"If the party was over and our time on Earth was through"` in Acts IV–V).

## 2. Mandatory Zero-Defect Cross-Check Gate
1. **Checkpoint 1 — Multi-Pose Cutouts & Textures**:
   - Inspect every character pose PNG & TextureCraft PBR surface against BOTH `#5B1722` Wine Crimson and `#050709` Obsidian Void (`0%` halo, `0%` jagged edges, `0%` consecutive pose reuse).
2. **Checkpoint 2 — OpenDesign / HyperFrames Pre-Render Audit**:
   - Run `od` / `hyperframes lint`, `validate` (WCAG contrast on champagne gold `#D9B37C` vs `#5B1722` & `#1B191A`), `inspect`, and `animation-map.mjs` (`0` collisions, `0` offscreen text clips).
3. **Checkpoint 3 — Post-Render Master Hard Gate**:
   - Run `ffprobe -count_frames`, `ffmpeg -threads 4 -af volumedetect` (`max_volume <= -1.0 dB`), `qc_frame_crosscheck.py --interval 0.25` (no unintended black drops or frozen frames outside intentional editorial beats), `rea-video tiles --every 0.10` across the diagonal tear (`1.0–2.0s`) and solar eclipse (`14.4–16.4s`), and watch the final `.mp4` directly via `read_file` before saving to `D:\Video Experiment\VIDEO MOTIONS\`.
