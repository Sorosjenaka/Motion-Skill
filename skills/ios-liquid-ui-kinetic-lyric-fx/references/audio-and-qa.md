# Audio Synchronization, Multi-Pose Integration & Windows Hard Gate (`ios-liquid-ui-kinetic-lyric-fx`)

## 1. Acoustic Profile & Sync Map (`6.mp4`)

Measured directly from separated `stems/original.wav`, `vocals.wav`, and `music.wav`:
- **Tempo & Key**: `126.0 BPM` (`A minor`, confidence `0.766`), `44.1 kHz`, stereo, `19.04s`.
- **Measured Stem Levels (`forensic_metrics.json`)**:
  - `original.wav`: RMS **`-13.39 dBFS`**, Peak **`-0.37 dBFS`**
  - `vocals.wav`: RMS **`-18.76 dBFS`**, Peak **`-1.92 dBFS`**
  - `music.wav`: RMS **`-15.06 dBFS`**, Peak **`0.00 dBFS`**
- **Vocal Phrase & Visual Morph Sync Grid**:
  - `0.00–2.45s`: Ethereal intro pad + monogram chromatic morph.
  - `2.50–3.87s`: Chorus hook *"Livin' lovely"* -> hollow + filled white title pop.
  - `3.87–6.70s`: Beat drop -> dark Spotify elastic capsule + horizontal album swipe.
  - `6.70–8.60s`: *"Just love me"* -> Control Center Focus pill hijack -> dive through circular Camera button.
  - `8.60–11.43s`: *"I wanna be with you"* -> tilted monochrome sunburst Camera HUD (`BE` in orange) -> `3×3` Gallery grid.
  - `11.43–12.43s`: Beat bridge whip across daytime mint-cobalt iOS Dock (`AirDrop -> AI Star`).
  - `12.43–16.27s`: *"I wanna be with you"* repeated cleanly inside AI dark composer bar + 2 sunburst attachment chips -> 3-dot collapse -> sent bubble!
  - `16.27–19.03s`: Final chorus turnaround (*"I wanna be with you / just love me"*) synced word-by-word across Light-Mode Safari Share Sheet buttons/rows -> clean `0.8s` black fade tail.

### Audio Mastering Rules (`48 kHz` Stereo, Zero Clipping)
- Always resample audio cleanly to **`48000 Hz`** stereo with non-clipping peak limiter (`max_volume < -1.0 dB`):
  ```bash
  ffmpeg -y -threads 4 -i "<source_audio_or_mp4>" -vn -af "aresample=48000,alimiter=limit=0.84:attack=3:release=40:level=disabled,afade=t=out:st=18.85:d=0.18" -t 19.033 -ar 48000 -ac 2 -b:a 256k "<out_master.mp3>"
  ```
- Strictly follow **Rule #16**: use 100% pure studio/digital stem audio without outside mic bleed or background noise.

---

## 2. Multi-Pose Hero Integration Checklist (`character-pose-variety.md`)

When building a custom squad or brand remix in this style:
1. Prepare **minimum 4–6 unique mascot cutouts** (`0%` pose reuse) via clean studio matting + RGB edge de-fringing so heroes pop cleanly against:
   - Pure Void `#000000`
   - Charcoal `#2A2A2A` Spotify / Control Center cards
   - Monochrome Radial Sunburst (`#18181B`)
   - Mint/Sapphire Dock waves (`#A1E0D9 / #3F6EC8`)
2. Never reuse one identical PNG across the Spotify Carousel AND the AI Composer Attachment AND the Safari Share Sheet!

---

## 3. CPU-Safe Windows Render & Mandatory Hard Gate

1. **Pre-Render Audit (`scripts/audit_ios_v2.py`)**:
   - Run `python scripts/audit_ios_v2.py` + `npx tsc --noEmit` to verify `100%` asset paths exist on Disk D, `0%` pose reuse (`1×` per pose across timeline/modules), and `0` placeholder/brand-forbidden tokens across source files & comments.
2. **Bundle & Sequential Still Check BEFORE Full Render (`12–14` Keyframes)**:
   - On low-RAM Windows laptops, render Checkpoint 2 stills sequentially in one `foreach` loop (`remotion still`) covering Chromatic Intro (`f024`), Typography Headline (`f092`), Spotify Pill (`f126`), Spotify Whip (`f186`), Control Center Entry (`f210`) & Focus Swoop (`f236`), Camera Sunburst HUD (`f280`, `f294`), `3×3` Gallery (`f332`), Liquid Dock (`f366`), AI Cursor Tracking (`f400`), `"i wanna"` Pill Morph (`f448`), and Light Safari Share Sheet (`f512`, `f534`).
   - Verify via `read_file` that inline lyric hijacks, motion blur, and macro zooms never crop text or faces!
3. **Full CPU-Safe Render & Exact Frame Audio Mux (NEVER Use `-shortest` on MP3!)**:
   - **Critical Mux Rule**: MP3 encoder priming adds `~23ms` offset (`start: 0.023021`), which causes ffmpeg `-shortest` to drop the last `4` video frames (`571 -> 567`)! Omit `-shortest` and pad/clamp audio cleanly with `-af "apad=whole_dur=19.034"`:
   ```powershell
   npx remotion render out/qa/<bundle> <CompId> out/raw.mp4 --codec=h264 --crf=16 --pixel-format=yuv420p --concurrency=2 --quiet
   # If low RAM triggers Chromium crash, retry with --concurrency=1
   ffmpeg -y -threads 4 -i out/raw.mp4 -i audio_48k.mp3 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -b:a 256k -ar 48000 -ac 2 -af "apad=whole_dur=19.034" -movflags +faststart out/MASTER.mp4
   ```
   Verify `ffprobe -count_frames` (`571` frames @ `30/1`, `19.033333s`, `48000 Hz` AAC stereo), matching `SHA256` on Disk D, `volumedetect` (`max_volume < 0 dB`), `qc_frame_crosscheck.py --interval 0.25` (`frozen_runs: []`, only intentional Beat 8 `#000000` hold `f547–570`), inspect EVERY `qc_sheet_*.jpg`, and watch the final `.mp4` directly via `read_file`.
