# Audio Analysis, Sync & Windows CPU-Safe QA (`kinetic-vector-pop-typography-fx`)

## 1. Forensics From Reference Audio (`2.mp4`)

Measured directly from separated `stems/original.wav` (`44.1 kHz`) via RMS onset flux & `rea-video`:
- **Tempo**: **`153.85 BPM`** double-time clock (`0.390s` exact inter-beat spacing) / **`77.1 BPM`** half-time reported by `rea-video`.
- **Key & Structure**: `C major`, crisp rhythmic spoken/sung vocal phrases (`"5, 6, 7, 8 — I'm ready to elevate — 1, 2, 3, 4 — if you want I'll give you more — 5, 6, 7, 8"`).
- **Exact Measured Onset Grid (seconds)**:
  - Count 1: `[0.50, 0.91, 1.28, (1.67)]`
  - Statement Bar: `[2.06, 2.45, 2.84, 3.23]`
  - Count 2: `[3.62, 4.01, 4.40, 4.79]`
  - Drop Bar: `[5.18, 5.56, 6.15, 6.44]`
  - Count 3: `[6.74, 7.13, 7.52, 7.91]`
  - Outro tail: `8.40–9.80s` (ambient chime/chord decay).

---

## 2. Audio Mastering Rules (`soundcraft-cli.exe`)

- **Preserve Original Full Song**: When reusing/adapting a user-supplied track (`vocals + beat`), keep full stems intact — never replace vocals with repetitive clicks.
- **If Extending Duration (e.g. `9.80s -> 15–20s`)**:
  - Resample source track to `48 kHz` (`16-bit`) using `soundcraft-cli.exe convert src.wav out_48k.wav --rate 48000 --bit-depth 16`.
  - Detect exact kick peaks with low-pass `< 150 Hz` correlation (`0.390s` bar intervals) and stitch with `12ms` equal-power `sin/cos` crossfade (`concat_equal_power`) cleanly on downbeats so there is zero stumble.
- **Minimal Tactile Pop Accents (Optional <= 3–4 Subtle Hits)**:
  - Subtle sub-pop / paper-snap accents only on major transitions (`Shot #5` liquid burst @ `5.18s`, `Shot #6a` 3×3 grid lock @ `5.76s`), kept `-12 dB` below main track so groove stays clean.
- **Headless Normalization**:
  - `soundcraft-cli.exe convert pre.wav norm.wav --rate 48000 --bit-depth 24 --normalize`
  - FFmpeg master: `-af "loudnorm=I=-14:TP=-1.5:LRA=11,alimiter=limit=0.84:level=disabled:attack=2:release=40"` -> verify **`max_volume <= -1.0 dB`**.

---

## 3. Windows CPU-Safe Toolchain & Pre-Completion Hard Gate

- **Always use CPU-safe flags**:
  - Remotion Bundle: `npx remotion bundle src/index.ts --out-dir out/qa/pop_bundle` (`--out-dir` flag mandatory!)
  - Remotion Render: `npx remotion render out/qa/pop_bundle CompId out/raw.mp4 --codec=h264 --crf=16 --pixel-format=yuv420p --concurrency=2`
  - FFmpeg Audio Mux: `ffmpeg -y -threads 4 -i out/raw.mp4 -i audio_48k.mp3 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -b:a 192k -ar 48000 -shortest -movflags +faststart out/MASTER.mp4`
- **Hard Gate Verification Before Reporting Completion**:
  1. If cutouts exist: `qc_frame_crosscheck.py --cutouts-dir ... --out ...` (`"cutout_issues": []`) + 4× zoom inspect on both `#FC3755` coral and `#FFFFFF` white!
  2. Stills check across every key beat (`Shot 1, 2, 3, 5, 6a, 6b/7, 9`) ensuring zero clipped extrusion strokes or misaligned grid tiles.
  3. Final video check: `ffprobe -count_frames` + `SHA256` + `volumedetect` (`max_volume <= -1.0 dB`) + `qc_frame_crosscheck.py --interval 0.20 --out ...` (`"black_frames": []`, `"frozen_runs": []`), plus visual review of all contact sheets AND direct `.mp4` playback via `read_file`.
