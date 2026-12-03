---
name: ui-kinetic-collage-zresin-fx
description: >-
  Production-proven UI-Kinetic Collage motion-graphics system (16:9 1920x1080 or 9:16 1080x1920 @ 30fps,
  22s / 12-beat grammar) reverse-engineered via rea-video from ZRESIN and hardened through full V2 production.
  Use whenever creating high-velocity brand/crypto/SaaS/music kinetic showcases featuring TextureCraft CLI PBR
  paper/cobalt/worn-metal/obsidian surfaces, spotless halftone/duotone/sticker cutouts, SoundCraft CLI
  beat-locked full-song audio with subtle accent SFX, Cobalt (#0044E5) / Paper (#F3F4F6) / Burnt Orange
  (#E07A18) / Crimson (#C81E1E) polarities, Dynamic Island banners, anchor-drag bounding boxes, live SVG curve
  traces, clipped 45-degree 3D page peels, caution-triangle slams, and alpha-masked metallic logo finales.
---

# UI-Kinetic Collage (`ui-kinetic-collage-zresin-fx`) — V2 Production Standard

Reverse-engineered via **`rea-video`** (`confidence: 0.921`, `code / template render 100%`) and battle-tested in full `1920x1080 @ 30fps` (`660 frames`, `22.00s`) production with **TextureCraft CLI**, **SoundCraft CLI**, **Remotion 4.0.290**, and **FFmpeg**.

---

## 1. End-to-End 5-Stage Pipeline

Execute every ZRESIN-style project in this exact order:

1. **Stage 1 — Spotless Cutout & Chart Prep (`scripts/prep_zresin_cutouts.py`)**
   - Audit every source PNG visually *before* batching (reject any silhouette with detached hair/scalp crescents or halo edges).
   - Run `python scripts/prep_zresin_cutouts.py --input <hero.png> --out-dir public/assets/cutouts --mode all --tint "#0044E5"` to apply `1px` ellipse alpha erosion, `24px` transparent padding, largest-component island filtering, 45° halftone stippling, duotone mapping, and crisp white die-cut sticker outlines.
2. **Stage 2 — Headless PBR Textures (`scripts/bake_texturecraft_pbr.ps1`)**
   - Bake `1024x1024` physical maps (`tex_paper`, `tex_cobalt`, `tex_sign_worn`, `tex_obsidian`) via **`texturecraft-cli.exe`** in CPU-safe headless mode.
   - **Color-Shift Guard**: Use `tex_sign_worn_roughness.png` (greyscale) with `overlay`/`soft-light` over cobalt/orange fills — never `tex_sign_worn_albedo.png` (which shifts blue/amber toward rusty red).
3. **Stage 3 — Full-Song Beat-Locked Audio (`scripts/build_song_beatlocked_audio.py`)**
   - When the user provides a reference video or song, **preserve the FULL original song (`vocals + beat`)**, never stripping vocals into bare instrumentals or replacing the track with repetitive SFX loops.
   - Run `python scripts/build_song_beatlocked_audio.py --src <original.wav> --out public/assets/audio/master_22s.mp3 --duration 22.0` to resample at `48 kHz` (`--bit-depth 16` intermediate read), splice seamlessly inside dead-silent vocal pockets aligned to bar length so the song's natural outro drop hits Beat 12 (`~19.8s`), tuck only **4 subtle context-exact accent SFX** beneath the groove, normalize via `soundcraft-cli.exe --normalize`, and master to **`-14 LUFS` (`max_volume <= -1.0 dB`)**.
4. **Stage 4 — V2 12-Beat Remotion Composition (`references/shot-map.md` & `references/vfx-components-v2.md`)**
   - Composite `Beat01`–`Beat12` (`660 frames @ 30fps`) with `TactileSurfaceOverlay` (12fps stepped PBR grain), `ImpactRgbFlash`, live telemetry curve trace, live cursor anchor-drag + dimension pill, `LiveWaveformBars`, clipped 45° diagonal 3D corner peel, vertical clearance around the `RLNC SPEED` caution slam + 2-frame strobe, `AnamorphicFlareSweep`, and alpha-masked metallic logo sheen.
5. **Stage 5 — Lossless Remux & Zero-Defect Gate (`references/qa-checklist.md`)**
   - If only iterating on audio, remux lossless video with `ffmpeg -threads 4 -i raw.mp4 -i audio.mp3 -map 0:v:0 -map 1:a:0 -c:v copy -af "alimiter=limit=0.84:level=disabled:attack=2:release=40" -c:a aac -b:a 192k -ar 48000 -shortest -movflags +faststart master.mp4`.
   - Pass all checkpoints before claiming completion (`tsc --noEmit`, all-beat stills, `volumedetect`, `qc_frame_crosscheck.py --interval 0.25`, `rea-video tiles --every 0.1`, and direct `read_file` playback of the final `.mp3` + `.mp4`).

---

## 2. Color Tokens, Typography & Canvas Rules

| Role | HEX | Usage |
| :--- | :--- | :--- |
| **Electric Cobalt** | `#0044E5` | Opener field, right 50/50 split, action pills, vector bounding box, iMessage/call banners, Beat 11 giant words |
| **Paper Off-White** | `#F3F4F6` | Tactile editorial backdrop contrasting Cobalt (`Beats 02–04, 05-L, 07–08, 10–11`) |
| **Burnt Orange** | `#E07A18` | Selection handle lollipops, center triptych, telemetry badge, Camera chart card, Caution Triangle |
| **Editorial Crimson** | `#C81E1E` | Left triptych duotone, decline call button, urgent accents |
| **Void Obsidian** | `#05070E` | Camera viewfinder HUD, whip-wipes, Beat 12 logo lockup void |

- **Typography Stack (Windows Offline-Deterministic)**:
  1. `Impact` / `Haettenschweiler` / `Franklin Gothic Demi Cond` — towering uppercase (`line-height: 0.85`, `letter-spacing: -0.03em`)
  2. `Georgia` italic — editorial connectors (`meet`)
  3. `Segoe UI Variable` / `Segoe UI` — Apple-style OS cards, popovers, speech bubbles
  4. `Consolas` — timestamps (`9:41`), dimensions (`1168 x 248 px`), metrics (`p95: 377ms -> 178ms`), handle URLs
- **Canvas Framing**:
  - `16:9` (`1920x1080 @ 30fps`): keep key UI/type inside 5% broadcast safe margin (`X: 96..1824`, `Y: 54..1026`).
  - `9:16` (`1080x1920 @ 30fps`): keep key UI/type inside `X: 72..912`, `Y: 240..1450`.
  - **Zero Frozen Frames**: keep subtle continuous camera drift, glow breathing, or stepped PBR texture motion active across every single beat (including the Beat 12 hold).

---

## 3. Bundled Scripts & Detailed References

- **Scripts (`./scripts/`)**:
  - `scripts/prep_zresin_cutouts.py` — Spotless `1px` halo-trimmed halftone, duotone, and die-cut sticker baker
  - `scripts/bake_texturecraft_pbr.ps1` — Headless `1024px` `texturecraft-cli.exe` PBR material exporter (`paper`, `cobalt`, `steel_painted_worn`, `marble_black`)
  - `scripts/build_song_beatlocked_audio.py` — `soundcraft-cli.exe` + `ffmpeg` beat-locked full-song arranger (`vocals + beat` + 4 subtle SFX, `-14 LUFS`, peak `<= -1.5 dBTP`)
- **References (`./references/`)**:
  - [shot-map.md](./references/shot-map.md) — 12-beat `22.00s` (`660f`) timeline & visual choreography
  - [style-dna.md](./references/style-dna.md) — Polarity contrast, palette, and font hierarchy
  - [effects-and-motion-recipes.md](./references/effects-and-motion-recipes.md) — Easing curves, VFX layers, corner-peel & alpha-mask geometry
  - [vfx-components-v2.md](./references/vfx-components-v2.md) — Proven TSX drop-in implementations for V2 effects & bugfixes
  - [audio-voice-map.md](./references/audio-voice-map.md) — Full-song beat-locking, silent vocal pocket splicing & headless mastering
  - [tool-decisions.md](./references/tool-decisions.md) — CPU-safe Windows toolchain settings & CLI gotchas
  - [qa-checklist.md](./references/qa-checklist.md) — Hard-gate visual & audio defect checklist
