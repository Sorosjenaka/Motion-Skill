# Dual-Forensics Ledger (`27.mp4` — `rea-video` + `moodreel`)

- **Source File:** `27.mp4` (`576×768` `3:4`, `30.00 fps`, `41.433s`, `1,243` frames, `1.33 Mbps` H.264 + `44.1 kHz` AAC)
- **`rea-video` Artifacts:** `D:\Video Experiment\rea_video_27_mp4\` (`37/37` shots visually reviewed & merged via `apply-review --by Antigravity`)
- **`moodreel` Artifacts:** `D:\Video Experiment\moodreel_27_mp4\` (`origin.json/ORIGIN.md`, `sync.json`, `camera.json`, `camera-data.js`, `dossier/DOSSIER.md`)

## 1. Cross-Engine Convergence
- `rea-video` (post-review): `3D render 65%`, `live action 19%`, `code / template render 16%`
- `moodreel origin` (algorithmic): `render_3d 66% (three+assets)`, `footage 18%`, `graphics 16% (canvas)`

## 2. Exact Beat-Sync Parameters (`moodreel sync`)
- **Detected BPM:** `99.991 BPM` (`114` micro-cuts/events at `30 fps`)
- **Kick Impulse (`26` events):**
  - Exposure flash: `+6.2741` levels, peak offset `+0 ms` (`0 frames`), half-life `0.067 s` (`z = 7.6`)
  - Camera shake: `+7.5168 px`, peak offset `+0 ms` (`0 frames`), half-life `0.033 s` (`z = 5.1`)
  - Surges on kick: `32%` within 1 frame (chance `5%`), median offset `+11 ms`
- **Hi-Hat Impulse (`41` events):**
  - Camera shake: `+8.296 px`, peak offset `+33 ms` (`1 frame`), half-life `0.033 s` (`z = 10.7`)
  - Exposure flash: `+5.641` levels, peak offset `+33 ms` (`1 frame`), half-life `0.067 s` (`z = 8.1`)
  - Flashes on hat: `34%` within 1 frame (chance `9%`), median offset `+22 ms`
- **Direct `kit/music.js` Config:** `shake_px: 7.5`, `shake_half_life: 0.033`

## 3. Measured Camera & Finish Highlights (`moodreel camera` + `dossier`)
| Window | Time (s) | Travel (x, y px) | Push % | Easing Shape | Glow / Luma | Visual Action |
|---|---|---|---|---|---|---|
| `0.0` | `0.00–3.00` | `+42, +211` | `+403.1%` | `one pace` | `0.66 / 67.5` | 3D brick room dolly-in to corkboard |
| `5.4` | `5.43–6.63` | `-648, -227` | `-0.1%` | `speeds up` | `0.54 / 123.2` | Burj Khalifa red `X` -> diagonal string whip-pan |
| `7.8` | `7.83–9.03` | `+812, -28` | `+2.9%` | `one pace` | `0.71 / 148.0` | Petronas red `X` -> horizontal whip-pan (`roll +1.7°`) |
| `9.0` | `9.03–10.23` | `+945, +20` | `-0.5%` | `slows down` | `0.65 / 147.4` | Settle onto Costanera Center (`perspective 27%`) |
| `10.2–12.6` | `10.23–12.63` | `-250, +684` | `-1.5%` | `one pace -> slows down` | `0.60–0.67 / 143` | Costanera `X` -> upward pan to Empire State (`perspective 48%`) |
| `12.6` | `12.63–13.67` | `+184, -439` | `-65.2%` | `speeds up` | `0.73 / 146.4` | Pull-out revealing all crossed-out cards (`tilt -14.8°`) |
| `13.7` | `13.67–16.00` | `-89, -356` | `-14.8%` | `slows down` | `0.57 / 32.3` | 3D plunge to dark wood desk PS5 DualSense + RGB glitch |
| `16.0` | `16.00–17.17` | `-45, -145` | `-74.0%` | `slows down` | `0.65 / 166.9` | Sepia tilt-shift aerial campus zoom-out (`grain 6.69`) |
| `24.1–34.8` | `24.10–34.80` | `±129..288` | `-34%..+27%` | surge-settle | `0.72–0.89` | 100 BPM velocity-ramp montage, 3-panel splits & mosaic wipe |
| `34.8` | `34.80–41.43` | `-14, -4` | `+142.2%` | `slows down` | neon on `#000` | Glowing Vice City `VI` emblem + wordmark outro |
