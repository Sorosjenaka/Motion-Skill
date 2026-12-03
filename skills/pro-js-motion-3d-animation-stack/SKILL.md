---
name: pro-js-motion-3d-animation-stack
description: Unified local Windows production stack & skill router for GSAP 3.15, Theatre.js 0.7, Anime.js 4.5, Three.js 0.187, React Three Fiber 9.8 + Drei 10.7, HyperFrames 0.9 CLI, Motion Canvas 3.17, and FFmpeg 9.0.1 — paired with directing-stickman-videos (B6 Meme Story Animation). Use whenever building deterministic frame-accurate 2D/3D web animations, motion graphics, kinetic typography, camera-choreographed 3D scenes, or programmatic video renders on Windows without GPU overload.
---

# Pro JS Motion, 3D & Video Animation Stack (Windows CPU-Safe)

Installed and verified local toolchain at **`D:\Video Experiment\studio-motion-3d-stack\`** + global **`hyperframes`** CLI + system **`ffmpeg` 9.0.1** + **`directing-stickman-videos` (B6 Meme Story Animation)**.

## 1. Verified Local Versions & Paths
| Tool / Repo | Package / Binary | Verified Version | Primary Strength |
|---|---|---|---|
| `greensock/GSAP` | `gsap` | `3.15.1` | Deterministic scrubbed `gsap.timeline({ paused: true })` (`tl.time(frame / fps)`) for ultra-smooth kinetic typography, elastic/back overshoot, SVG & UI motion |
| `theatre-js/theatre` | `@theatre/core`, `@theatre/studio`, `@theatre/r3f` | `0.7.2` | Keyframed Bezier curves, cinematic 3D camera choreography, state JSON timelines (`sheet.sequence.position = t`) |
| `juliangarnier/anime` | `animejs` | `4.5.0` | Lightweight timeline (`createTimeline`), SVG path drawing/morphing, stagger grids, spring physics (`engine.useDefaultMainLoop = false` + `.seek(ms)`) |
| `mrdoob/three.js` | `three` | `0.187.0` | Custom GLSL shaders, cel-shading, PBR/toon lighting, watertight smooth-normal outlines, 3D dioramas & WebGL2 rendering |
| `pmndrs/react-three-fiber` | `@react-three/fiber`, `@react-three/drei` | `9.8.2` / `10.7.9` | Declarative React 3D scenes, `Environment`, `ContactShadows`, `RoundedBox`, `Text3D`, `CameraControls`, Theatre.js R3F integration |
| `heygen-com/hyperframes` | `hyperframes` (local + global CLI) | `0.9.104` | HTML/CSS/GSAP/SVG/Canvas compositions rendered deterministically to MP4 via `hyperframes render` (also synced official `hyperframes` & `hyperframes-cli` skills) |
| `motion-canvas/motion-canvas` | `@motion-canvas/core`, `@motion-canvas/2d`, `@motion-canvas/vite-plugin` | `3.17.2` | Procedural generator-based (`yield* all(...)`) vector explainers, code/diagram animations, clean 2D node graphs |
| `FFmpeg/FFmpeg` | `ffmpeg`, `ffprobe` | `9.0.1` | Lossless/high-quality H.264 (`crf 17`, `yuv420p`, `-threads 4`), AAC 48 kHz mastering, ASS subtitle burning, `blackdetect`/`freezedetect`/`volumedetect` QA |
| `kaomei/stickman-video-director` | `directing-stickman-videos` (**Style B6**) | Installed (`10/10 doctor PASS`) | Hand-painted watercolor/gouache Meme Story Animation (`eiffel-portrait-v44.mp4` primary standard, `b6_puppet.py`, `ArchivoBlack.ttf`, 9:16 portrait) |

## 2. Engine Selection Matrix (Pick the Best Tool First!)
1. **Hand-Painted 2D Meme / Stickman Story Shorts (Eiffel V44 Look)** -> Use **`directing-stickman-videos` Style B6** (`$env:B6_PYTHON = (Get-Command python).Source`, `node scripts/autopilot.mjs init <dir> --style B6 --ratio 9:16`). Never force raw Three.js pill-capsules when the user wants hand-painted B6 meme character art!
2. **HTML/SVG/CSS/Canvas Motion Graphics & Promo Reels** -> Use **`hyperframes` CLI** (`hyperframes render`) driven by **`gsap`** (`3.15.1`) or **`animejs`** (`4.5.0`) scrubbed deterministically to `t`.
3. **Procedural Explainers, Diagrams, Math/Tech/Code Animations** -> Use **`@motion-canvas/core` + `@motion-canvas/2d`**.
4. **3D Worlds, Dioramas, Product Showcases & Cinematic Camera** -> Use **`three`** or **`@react-three/fiber` + `@react-three/drei`** choreographed with **`@theatre/core` + `@theatre/r3f`** (`sheet.sequence.position = t`) or **`gsap`**.
5. **Final Mastering, Audio Mixing & Zero-Defect QA** -> Always finish with **`ffmpeg -threads 4`** (`-c:v libx264 -crf 17 -pix_fmt yuv420p -c:a aac -ar 48000 -b:a 192k`) + `blackdetect=0` + `freezedetect=0` + direct visual contact-sheet & MP4 review.

## 3. Deterministic Headless Frame-Capture Pattern (Zero Drift, Zero GPU Load)
When rendering GSAP, Anime.js, Theatre.js, or Three.js/R3F headlessly on Windows:
- **GSAP**: `const tl = gsap.timeline({ paused: true });` -> on each frame `f`, call `tl.time(f / fps, false)`.
- **Anime.js v4**: Disable wall-clock auto-loop and scrub `tl.seek((f / fps) * 1000)`.
- **Theatre.js**: `const proj = getProject('Film', { state }); const sheet = proj.sheet('Main');` -> on each frame `f`, set `sheet.sequence.position = f / fps`.
- **Three.js / R3F**: Render via `frameloop="demand"` (R3F) or explicit `renderer.render(scene, camera)` after updating timeline state at `t = f / fps`.
- **Windows CPU-Safe Rules**: Always run headless Chromium with `--use-angle=swiftshader --enable-unsafe-swiftshader` (or `hyperframes render` CPU-safe flags), `ffmpeg -threads 4`, and `CREATE_NO_WINDOW` in Python subprocesses.

## 4. Quick Reuse in New Projects
Either point Vite/Node resolution to `D:\Video Experiment\studio-motion-3d-stack\node_modules` or scaffold a fresh folder copying only the needed deps from `D:\Video Experiment\studio-motion-3d-stack\package.json`. For B6 Stickman projects, always set `$env:B6_PYTHON = (Get-Command python).Source` before calling `node scripts/autopilot.mjs ...` inside `C:\Users\FATHUR\.gemini\config\skills\directing-stickman-videos`.
