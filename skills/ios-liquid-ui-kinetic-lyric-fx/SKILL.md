---
name: ios-liquid-ui-kinetic-lyric-fx
description: >-
  19.03s (571 frames @ 30fps, 18 kinetic shots, 53.6 cuts/min, 126.0 BPM / A minor) iOS 18 Liquid Glass
  UI Morph, Dark-to-Light Polarity Flip & Inline Lyric Hijack Motion-Graphics System V2 Production-Hardened,
  reverse-engineered via rea-video + 0.25s dense visual inspection from 6.mp4 and battle-tested through full
  1920x1080 16:9 571-frame 4-Squad production (15/15 unique poses, 0% reuse, 0 frozen runs). Features an
  After Effects-style 3D macro camera rig (useIosCamera with 1.0x-2.95x Swoops, Dutch-tilt banking, gimbal
  float, calibrated velocity blur), per-character elastic FlyingKineticText, undulating LiquidMembraneBorder,
  shatter shards, CameraRingFractureOverlay, PixelMosaicWipeOverlay, dark Spotify Recents, Control Center
  Focus->Camera portal dives, rotated sunburst viewfinders, 3x3 Gallery matrices, Mint-Cobalt App Dock
  whips, dark AI voice composer 3-dot morphs, and Light-Mode Safari Share Sheet inline lyric row hijacks.
---

# iOS 18 Liquid UI & Inline Lyric Hijack System V2 Production-Hardened (`ios-liquid-ui-kinetic-lyric-fx`)

Forensically reverse-engineered via **`rea-video`** (`18` shots, `100% code / template render`, `Confidence: 0.898` after 18/18 multimodal visual review) + `0.25s` dense tile inspection + stem forensics (`forensic_metrics.json`) from **`6.mp4`**, and **battle-tested through full `1920×1080` `16:9` `30fps` `571`-frame 4-Squad production** (`0` frozen runs, `0` unintended black frames, exact `-af "apad=whole_dur=19.034"` audio mux).

---

## 0. V2 After Effects-Style 3D Macro Camera & Kinetic Rig (`scripts/IosCameraAndKineticRig.tsx`)

To avoid static medium-shot cards, **all 8 beats MUST wrap their UI stage inside `useIosCamera`** and animate inline copy with **`FlyingKineticText`** (reusable TSX rig bundled in `scripts/IosCameraAndKineticRig.tsx`):

- **`useIosCamera(keyframes, { breathAmp, autoBlur, rotBreathAmp, frameOverride })`**:
  - Evaluates eased keyframes (`easeOutExpo`, `easeInExpo`, `easeInOutQuint`, `easeInOutQuart`, `easeOutBack`, `easeSmooth`) + multi-frequency continuous gimbal float (`0` static holds).
  - Applies CSS right-to-left transform ordering (`perspective(1600px) scale(...) rotateZ(...) rotateX(...) rotateY(...) translate3d(x, y, 0)` with `transformOrigin: '50% 50%'`), so setting `x = 960 - px, y = 540 - py` on a `1920×1080` canvas centers and zooms dead-on target `(px, py)` before rotation!
  - Pass **`frameOverride={localFrame}`** inside reusable portal stages (such as Beat 3's portal preview rendering `Beat4CameraViewfinderStage` at `localFrame={0}`) so camera & flying text stay locked to the preview frame rather than reading Beat 3's sequence frame.
  - Directional SVG blur only fires on high-velocity whip transitions (`|vx| > 95`, `|vx| > 60`, `|vy| > 85`); keep `autoBlur: false` during readable typing/scrolling beats (Beats 1, 2, 6, 7, 8).
- **`FlyingKineticText`** (`4` modes + optional `frameOverride`):
  - `'flyUpElastic'`: 3D per-character staggered waterfall (`rotateX`, `skewY`, rubber squash/stretch, organic float).
  - `'typePopFlexible'`: character-by-character bouncy elastic typing pop (`scale 0.32 -> 1.16 -> 1.0`).
  - `'slamStretch'`: explosive horizontal squash-and-stretch stamp (`I WANNA`, `SCALE`).
  - `'wordWave'`: per-word staggered pop with organic wave.
- **Signature Transition & Rim Primitives**:
  - `LiquidMembraneBorder`: 24-segment smooth sine-attenuated SVG outer aura hugging strictly outside (`pad = 4`) Beat 2's dark Spotify capsule.
  - `CameraRingFractureOverlay`: concentric dashed glass fracture rings centered at `cx = 960, cy = 540` during Beat 3→4's `11.5×` spiral Camera dive.
  - `PixelMosaicWipeOverlay`: crisp 6-frame geometric block shatter reveal entering Beat 8 Light Safari (`f0–6`).

---

## 1. Signature Concept: "OS UI As Narrative Canvas + Inline Lyric Hijack"

Instead of slapping static karaoke captions on top of background footage, every sung phrase **lives inside native iOS 18 / Spotify / AI / Safari controls** while the virtual 2D/2.5D camera glides continuously (`95%` smooth move/zoom/whip, `1.06s` avg shot) through optical portals:

1. **Beat 1 — Chromatic Void Monogram & Hollow/Fill Kinetic Headline (`0.00–3.87s`, Shot #1)**:
   - `#000000` pure black void -> red/cyan RGB chromatic split flash (`0.75s`) reveals glowing morphing vector emblem (diamond -> sharp monogram `P`) before fading into oversized hollow outlined serif/sans background text (`LIVIN' / LOVELY`) anchored by solid white bold foreground copy (`Livin' Lovely`).
2. **Beat 2 — Dark Spotify Elastic Pill & Horizontal Album Whip (`3.87–6.70s`, Shots #2–#4)**:
   - Dark charcoal (`#2A2A2A / #3A3A3A`) Spotify `Recents / Music` screen with an **elastic stretched-capsule now-playing bar** (circular album thumbnail + animated white ring + Play/Next) and bottom navigation icons -> zooms into centered `Spotify` wordmark + frosted filter pill row (`For You / Library / Explore / Plans / Music`) -> **horizontal whip-blurred album card carousel** sliding real square artwork cards (`DAMN.`, vivid cobalt `#2563EB` card, `2 On`) past the frame.
3. **Beat 3 — iOS 18 Control Center Frosted Squircle & Camera Icon Portal (`6.70–8.60s`, Shots #5–#7)**:
   - Shatter/morph transition lands on dark translucent **iOS 18 Control Center (`#393C3E / #D7D7E1`)**: Wi-Fi/Cellular/BT cluster, Now Playing square, Brightness slider, Red-bell Mute circle, and **Focus crescent pill whose secondary label types the lyric live (`"Just / Love me"`)** before the virtual camera spins/zooms straight INTO the circular white **Camera button** as an optical portal.
4. **Beat 4 — Rotated Camera Viewfinder, Sunburst `?` Motif & Orange Lyric Punch (`8.60–10.53s`, Shot #8)**:
   - Viewfinder HUD (`HEIC24`, `0.5 / 1x / 2 / 3` dial, white shutter button, `VIDEO / PHOTO`) rotates dynamically over `#000000` void around a **monochrome radial comic sunburst** glowing with a handwritten white **`?`**. Lyrics stamp bottom-left (`I WANNA` white + **`BE`** highlighted vivid Orange **`#EB6926`**) -> camera pans up-right onto **`WITH / YOU`** (`9.75s`) -> closes into a circular **`1x` camera badge (`10.25s`)**.
5. **Beat 5 — 3×3 `Photos Gallery` Modal Multiplication (`10.53–11.43s`, Shots #9–#10)**:
   - `1x` circle blooms into a dark iOS `Gallery` sheet (`Photos / Album` segmented toggle, `X` close, `#3F6EC8` upload `↑` pill), then subdivides from 1 sunburst square into a **3×3 repeating grid**.
6. **Beat 6 — Bright Mint-Cobalt iOS Dock Whip Swipe (`11.43–12.43s`, Shot #11)**:
   - Sudden daytime polarity burst onto pastel liquid waves (`#A1E0D9` Mint + `#3F6EC8` Cobalt) as a frosted white horizontal dock capsule whips swiftly across glossy app icons (**FindMy/AirDrop, Orange Books, Calculator, Calendar `Tue 1`, Clock, Contacts, Camera, and glowing AI 4-point Sparkle Star**).
7. **Beat 7 — Pure-Black AI Composer Pill -> Sunburst Chips -> 3-Dot Morph (`12.43–16.27s`, Shots #12–#14)**:
   - Dark AI prompt bar (`+` | live typing `"i -> i wanna -> i wanna be with you"` | mic + waveform icon) attaches 1 -> 2 square **`?` sunburst media chips with `(X)` remove badges** above the input (`13.40–14.43s`), collapses elastically into an **animated 3-dot bouncing indicator (`14.50–14.75s`)**, and pops into the sent message pill `"i wanna be with you"` anchored above the rounded `?` sunburst card!
8. **Beat 8 — Light-Mode iOS Safari Share Sheet Inline Lyric Hijack (`16.27–19.03s`, Shots #15–#18)**:
   - High-contrast **Light Mode (`#EFEEF3 / #FDFDFE`) polarity snap**: Safari Share Sheet circular action row (`Copy`, `Add to Favorites`, Eyeglasses icon hijacked live as **`I W -> I Wanna B`**, `Add Bookmark`) glides horizontally, then scrolls vertically through grouped action rows (`Add to Reading List` -> Book row hijacked live as **`Wit / W / Be`** -> `Add to Favorites` -> `Add to Home Screen` -> Compass row **`Y / You`** -> `Print` -> `Edit Actions`), fading cleanly to `#000000` over the last `0.8s` audio decay.

---

## 2. Measured K-Means Color Palette & Typography (`forensic_metrics.json`)

| Surface Regime | Measured HEX Values | Role & Contrast Shift |
| :--- | :--- | :--- |
| **Obsidian Void (`#000000`)** | `#000000` / `#010101` / `#131313` | Beats 1, 4 outer void, 7 AI bar (`89.5%–100%`), Beat 8 outro hold |
| **Dark Spotify / Control Center** | `#2A2A2A` / `#3A3A3A` / `#393C3E` / `#5B595E` | Matte charcoal surfaces + frosted glass modules (`#D7D7E1` icon white) |
| **Signature Kinetic Accent** | **`#EB6926`** (Orange) / **`#A82020`** (Crimson) / **`#2563EB`** (Cobalt) | Vocal word highlight (`BE`), Spotify `DAMN.` red, LANY blue card & Gallery upload pill |
| **Daytime Liquid Dock Waves** | `#A1E0D9` (`42.2%`), `#EEF0E8` (`26.4%`), `#3F6EC8` (`24.2%`), `#EB6926` (`7.2%`) | Saturated mint-teal & sapphire dock burst (`11.43–12.43s`) |
| **Light Safari Share Sheet** | `#EFEEF3` (`69.6%`), `#FDFDFE` (`21.6%`), `#BFBEC3` (`3.9%`) | Crisp daytime white-grey UI finale (`16.27–18.23s`) |

- **Typography Stack (Offline Safe)**:
  1. **SF Pro / Inter Bold & Regular (`Segoe UI`, `Inter`, `Arial`)**: Crisp OS UI chrome, album titles, pill filters, Share Sheet list rows, and inline hijacked lyric words.
  2. **Heavy Outlined Ghost Sans (`Arial Black` / `Inter 900`)**: Hollow `2px` white/grey background letters (`LIVIN' LOVELY`) contrasted behind bold filled foreground titles.
  3. **Custom Glow SVG Vector Monogram & `?` Brush Mark**: Chromatic RGB split + `drop-shadow(0 0 12px #FFFFFF)`.

---

## 3. Adapting to Multi-Pose Mascots, Protocols & 16:9 / 9:16 Canvases

When remaking this blueprint for a **4-Squad / Brand Showcase** (e.g., Optimum + Sunday + Soros + Flash, `15/15` unique poses):
- **Never duplicate poses (`character-pose-variety.md`)**: Map distinct character PNGs directly into the OS slots:
  - **Beat 1 Monogram**: Authentic brand vector loop (`OptimumTrueMark`) replacing the diamond `S/P` monogram.
  - **Beat 2 Spotify Carousel (`×4` unique poses)**: 4 distinct mascot "Single / Epoch Cover" cards sliding horizontally alongside live protocol metrics (`2.3–3.5× FASTER`, `1.4M+ ETH`, `$3.4B+ TVB`, `16 OPS`).
  - **Beat 3–4 Camera & Sunburst Hero (`×1–2` unique poses)**: Replace or alternate the monochrome radial sunburst `?` card with a monochrome sunburst action hero cutout inside the viewfinder and 3×3 Gallery grid (`4–6` distinct hero thumbnails/icons!).
  - **Beat 6–7 Dock & AI Attachment**: Swap generic stock apps for custom brand/team feature icons & real mascot portrait attachment chips `(X)` sent into the AI chat bubble!
  - **Beat 8 Safari Share Sheet**: Keep crisp **iOS Light Mode** polarity flip so viewer retention spikes at the closing hook!
- **Aspect Ratio Rules**:
  - **`4:3` (`1440×1080`) / `1:1` (`1080×1080`)**: Native centered single-device framing matching `6.mp4`.
  - **`16:9` (`1920×1080`)**: Expand horizontal Spotify carousels, dock capsules, and panoramic Control Center wings edge-to-edge (no pillarbox black bars!), or float a tilted 3D glass iPhone/tablet bezel over deep ambient gradients/bokeh!
  - **`9:16` (`1080×1920`)**: Lock directly to native full-screen vertical phone geometry!

---

## 4. Audio Profile & Windows CPU-Safe Production

- **Original Track Metrics (`forensic_metrics.json`)**: `Kendrick Lamar - LOVE.` remix style (`126.0 BPM`, `A minor`), `original.wav`: RMS **`-13.39 dBFS`**, Peak **`-0.37 dBFS`**, `19.04s` stereo (`44.1 kHz`). Voice stem sits crisply upfront at key lyric cues (`0.4–1.6s`, `3.8–11.4s`, `12.5–18.2s`).
- **Windows Render & Hard Gate**:
  - Bundle via `npx remotion bundle`, render CPU-safe (`--concurrency=2 --codec=h264 --crf=16 --pixel-format=yuv420p`), mux `48 kHz` audio via `ffmpeg -threads 4`.
  - Pass mandatory `qc_frame_crosscheck.py --interval 0.25`, `ffprobe -count_frames`, identical `SHA256`, `volumedetect` (`max_volume < 0 dB`), contact sheet visual audit, and direct `.mp4` playback review!

---

## 5. Reference Files & Production Scripts

- [references/shot-map.md](./references/shot-map.md) — Exact 18-shot breakdown (`0.00–19.03s`), match-cuts, and aspect-ratio scaling rules.
- [references/ui-motion-recipes.md](./references/ui-motion-recipes.md) — V2 production CSS/SVG/Remotion recipes for 3D macro swoops, pure SVG cyan flare streaks, 24-segment `LiquidMembraneBorder`, Control Center Focus->Camera dive, `+9.2deg` Dutch-tilt sunburst viewfinder, `minmax(0,1fr)` Gallery matrix, symmetric App Dock whip, AI 3-dot composer morph, and unclipped Light Safari Share Sheet.
- [references/audio-and-qa.md](./references/audio-and-qa.md) — Stem loudness metrics, beat/vocal sync points, exact `-af "apad=whole_dur=19.034"` (no `-shortest`) audio mux, pre-render audit gate, and Windows Zero-Defect Hard Gate.
- [scripts/IosCameraAndKineticRig.tsx](./scripts/IosCameraAndKineticRig.tsx) — Reusable Remotion/React 3D macro camera hook (`useIosCamera`), 4-mode elastic typography (`FlyingKineticText`), 24-segment `LiquidMembraneBorder`, `CameraRingFractureOverlay`, and `PixelMosaicWipeOverlay`.
- [scripts/audit_ios_v2.py](./scripts/audit_ios_v2.py) — Pre-render QA checker verifying 100% Disk D asset existence, exact `1×` per-pose usage (`0%` reuse), and `0` forbidden strings/tokens across all source files.
