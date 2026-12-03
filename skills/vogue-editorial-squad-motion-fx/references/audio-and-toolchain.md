# Audio Mastering (`soundcraft-cli.exe`) & Windows CPU-Safe Toolchain

## 1. Reference Forensics (`rea-video`)

- Analyzed reference (`media_1795540058895_14b938ae.mp4`): `768x576 @ 20fps`, `11.75s`, `4:3`, `code / template render 100%` (`confidence: 0.877`), detected tempo `~110.0 BPM` (`C major`).
- **Rule of Thumb**: When the user asks to keep the original track, preserve the FULL mix (`vocals + beat`, never stem-isolated karaoke) and extend cleanly to `22.00s` on exact bar/kick boundaries.

---

## 2. Kick-Locked 22.00s Full-Song Arrangement (`./scripts/build_vogue_audio.py`)

1. Convert reference audio (`original.wav`) to `48 kHz` 16-bit PCM using `soundcraft-cli.exe`:
   `soundcraft-cli.exe convert src.wav out_48k.wav --rate 48000 --bit-depth 16`
2. Low-pass mono below `150 Hz` (`butter(4, 150.0)`) and run dot-product kick peak matching (`match_kick_peak`) anchored on Bar 5 kick (`9.1815s` -> Bar 1 `0.3995s`, Bar 4 `6.9571s`) stepping back `-0.228s` so loop splices stay locked within `<1ms` at `109.31 BPM`.
3. Stitch using `12ms` (`0.012s`) equal-power `sin/cos` crossfades, fade the final `0.30s` with a smooth cosine curve, and layer only **4 subtle Beat-hit SFX accents** (`gain 0.16–0.19`):
   - `f172`: camera shutter click (`Beat06CameraBodyLCD`)
   - `f212`: magazine page flip (`Beat07OpenMagazineSpread`)
   - `f296`: editorial sub snap (`Beat08GigaChadCoverDuo`)
   - `f564`: prism whoosh (`Beat12` flash cut)
4. Normalize via `soundcraft-cli.exe --rate 48000 --bit-depth 24 --normalize`, then master via FFmpeg `-threads 4` with `loudnorm=I=-14:TP=-1.5:LRA=11,alimiter=limit=0.84:level=disabled:attack=2:release=40` (`192 kbps MP3`). Observed final muxed output: `mean_volume: -14.2 dB`, `max_volume: -4.0 dB`.

---

## 3. Windows CPU-Safe Commands & Critical Gotchas

- **Remotion Bundle Out-Dir**: Always pass `--out-dir out/qa/vogue22_bundle` (positional arg 2 is ignored and defaults to `build/`).
- **CPU-Safe Remotion Render**: Pass `--concurrency=2` to prevent spawning excessive Chromium processes on ~8 GB RAM Windows machines:
  ```powershell
  npx remotion render out/qa/vogue22_bundle OptimumVogue16x9 out/Optimum_Vogue_Squad_16x9_22s_30fps_raw.mp4 --codec=h264 --crf=16 --pixel-format=yuv420p --concurrency=2
  ```
- **CPU-Safe FFmpeg Lossless Video + AAC Audio Mux**:
  ```powershell
  ffmpeg -y -threads 4 -i out/raw.mp4 -i public/assets/audio/optimum_vogue_22s_master.mp3 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -b:a 192k -ar 48000 -shortest -movflags +faststart out/MASTER.mp4
  ```
- **PowerShell Syntax**:
  - Invoke quoted `.exe` binaries using `& "C:\path\to\python.exe" ...`.
  - Use `Copy-Item -Force` instead of `copy /Y`.
  - Pass `--out <dir>` (not `--out-dir`) to `qc_frame_crosscheck.py`.
