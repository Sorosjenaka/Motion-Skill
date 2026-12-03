---
name: chibi-cyber-pixel-gaming-motion-fx
description: >-
  Vertical 9:16 2D/3D Chibi Cyber-Pixel Gaming Motion-Graphics Editing System reverse-engineered
  via rea-video from a 23.6s 136 BPM Silver Wolf x Razer showcase reel. Use this skill whenever
  the user wants to turn 3-4 static or rigged chibi character illustrations/3D cutouts (such as
  Soros or Cyber Goggles Boy) into an explosive anime-cyber gaming edit featuring die-cut white
  sticker outlines, floating OS browser UI parallax, vertical pixel-waterfall glitch transitions,
  8-bit halftone cross iris wipes, neon flame visor power-ups, Ctrl/Alt pixel-cursor keycap slams,
  3D synthwave perspective grid floors, pixel equalizer skylines, and 2.5D multi-angle hero camera tours.
---

# Chibi Cyber-Pixel Gaming Motion FX System (`9:16` | `30fps` | `136 BPM`)

Distilled via **`rea-video`** + manual frame-by-frame visual review from `VID_20261119_060054.mp4` (`480×848`, `30.000fps`, `708 frames`, `23.60s`, `136.0 BPM A-minor`).

> **Why this style is a superpower for 2D/3D Chibi Assets**: Instead of needing frame-by-frame anime animation, **90% of the kinetic energy** comes from **3–4 crisp chibi poses with white die-cut sticker outlines**, energized by **floating UI parallax, pixel-block transitions, neon flame/glow overlays, rhythmic keycap slams, and choreographed 2.5D camera tours** (`full rig -> boots zoom -> face/headset flash -> monitor WIN reveal`)!

---

## 1. Visual Color System & Typography DNA

| Role | HEX Token | Usage |
| :--- | :--- | :--- |
| **Deep Cyber Indigo Void** | `#141046` → `#241D7A` | Primary vertical gradient backdrop, arcade shadow depth |
| **Electric Hologram Cyan** | `#38F2FF` | 3D perspective floor grid, holographic monitor wireframe, flame visor core, lens flare beams |
| **Synthwave Violet-Blue** | `#5E4BFF` | Floating frosted OS browser windows, pixel waterfall blocks, ambient radial bloom |
| **Cyber Neon Magenta** | `#E84DFF` | Right flame-visor flare, `WIN` neon glow stroke, chroma-split accent |
| **Die-Cut Sticker White** | `#F8FBFF` | Crisp `4–6px` uniform sticker contour around every chibi silhouette + white flash hits |
| **Arcade Gold / Amber** | `#FFB830` | `SSS` rank badge, silhouette impact flash tint (`08.00s`) |

- **Typography**: Crisp 8-bit/pixel geometric display font (*Press Start 2P* / *Silkscreen* / *VT323* / bold condensed cyber sans with horizontal scanline slice & cyan/magenta RGB shadow) for `YOU LOSE`, `This is a cakewalk!`, `Gear up with my full Razer set`, `SSS`, and `WIN <EXIT>`.

---

## 2. Five-Act Structural Blueprint (`23.60s` @ `30fps` | `136 BPM`)

| Act | Time Window | Core Visual Mechanics & Transitions | Beat / Audio Sync |
| :--- | :--- | :--- | :--- |
| **Act 1: Cyber Browser UI Wall** | `00.00s – 02.45s` | White circular iris opens (`0.00–0.43s`) → Deadpan Chibi holding controller bobbing gently (`sin(t)` + blink) framed by **3 depth planes of floating frosted-glass OS browser windows** (`search bars`, `info`, `hearts`) drifting in opposite parallax → **Vertical Pixel-Block Waterfall Glitch Wipe (`02.45–02.75s`)** | Snappy electronic riser + UI pop ticks |
| **Act 2: Retro `YOU LOSE` Rage Beat** | `02.75s – 04.45s` | Deep indigo pixel-dot arcade arena → Glitched cyan holographic plaque slams **`YOU LOSE`** (`03.00–03.40s`) → Chibi pops into bottom-right in comedic rage shake (`±6px` high-freq jitter) with cyan motion lines + floating `!` bubble → **8-Bit Halftone Diamond/Cross Pixel Iris Wipe (`04.45–04.70s`)** | Comic glitch impact + bass punch + vocal sting |
| **Act 3: Power-Up Visor & `Ctrl`/`Alt` Keycap Build-Up** | `04.70s – 07.77s` | Radial 3D perspective cyan synthwave tunnel (`zoom-in speed lines`) → Chibi centers with **animated dual-tone Neon Flame Visor (Cyan left / Magenta starburst right)** → Glitch-pixel top captions (`This is a cakewalk!` → `Gear up with my full Razer set`) → **Oversized 8-Bit Pixel Hand Cursor slams `Ctrl` (`05.40s`) and `Alt` (`06.50s`) mechanical keycaps** with downward squash & screen bounce! | 136 BPM snare/kick build-up roll synced to each keycap smash |
| **Act 4: Hero Rig Reveal & 2.5D Multi-Angle Camera Tour** | `07.77s – 17.20s` | **Cyan/Yellow 1-bit Silhouette Flash Impact (`07.80–08.15s`)** → Reveals Full Chibi Hero seated on cyber gaming rig (`die-cut white outline`, `SSS` badge, holographic monitor + RGB keyboard/mouse) floating over **perspective cyan grid floor + audio-reactive pixel equalizer skyline**! Choreographed 2.5D camera moves:<br>• `08.40–09.90s`: Hero full-frame hover + skyline pulse<br>• `10.00–11.20s`: Fast eased whip-zoom onto lower rig/boots/chair branding<br>• `11.30–13.30s`: Smooth upward pan to face + **white flash highlight on headset (`12.00s`)** + **cute eye wink (`13.00s`)**<br>• `13.40–17.20s`: Pull back to full hero hover riding the EDM drop | Massive EDM bass drop @ `08.00s`, camera ease peaks locked to 4-bar downbeats |
| **Act 5: Holographic Monitor `WIN` Climax** | `17.20s – 23.60s` | Camera glides smoothly right to macro-frame the **holographic RGB keyboard & mouse (`17.50–19.20s`)** → RGB horizontal glitch bursts gigantic neon **`WIN <EXIT>`** onto the floating holographic monitor (`19.50–20.30s`) → Pulls back to triumphant full-hero hover (`20.80–23.60s`) punctuated by a diagonal cyan lens-flare beam sweep (`22.00s`) | Final drop climax + neon synth sparkle + victorious loopable outro |

---

## 3. Core Signature VFX Recipes (Remotion / EffectCraft / Python-OpenCV)

1. **Uniform Die-Cut White Sticker Outline (`#F8FBFF`)**: Dilate character alpha matte by `6px` (`cv2.MORPH_ELLIPSE`), fill pure white, add subtle `#38F2FF` outer neon bloom (`blur 10px, opacity 55%`), composite original crisp 2D/3D chibi on top.
2. **8-Bit Halftone Diamond/Cross Iris Transition**: Divide frame into `24×24 px` macro-grid cells; animate a stepped Manhattan-distance threshold `|x - cx| + |y - cy| < r(t)` filled with cyan-to-violet gradient + halftone dot border fringe over `6–8 frames`.
3. **Audio-Reactive Pixel Equalizer Skyline**: Render `18–24` vertical columns of stacked glowing square pixels (`#5E4BFF` bottom → `#38F2FF` tips) whose heights modulate cleanly with bass/mid FFT energy behind the hero rig.
4. **2.5D Virtual Camera Tour Rig**: Composite the hero character + chair + holographic monitor onto a high-resolution `2.5×` master canvas (`2700×4800` for `1080×1920` output), then animate smooth cubic-bezier virtual camera `(cx, cy, zoom, subtle roll ±2.5°)` so macro close-ups stay 100% razor-sharp without pixelation!

---

## 4. Mandatory Zero-Defect Cross-Check Gate
Before delivering any edit created with this skill:
1. Verify all chibi cutouts on a high-contrast magenta checkerboard (`0%` stray edges or holes) before generating white die-cut sticker contours.
2. Run `qc_frame_crosscheck.py` (`0.25s` sheets) + `rea-video tiles` on fast transitions (`2.50s`, `4.50s`, `8.00s`, `19.50s`) and inspect every contact sheet + watch the `.mp4` directly to verify zero clipping, zero flicker errors, and tight 136 BPM beat alignment.
