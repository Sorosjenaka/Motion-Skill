---
name: dark-manga-3dcrt-deepglow-amv-fx
description: >-
  Prestige 16:9 (1920x1080 @ 30fps, 17.80s, Indie Synth-Pop -> Explosive Brass-Stab Drop + 4 Telemetry Beeps) Dark-Cinematic 2.5D/3D Painted Manga Horror/Action AMV reverse-engineered via rea-video from 20.mp4. Features multi-plane Z-parallax bound hero inside a giant glowing ringed eye with camcorder HUD, seamless render-to-texture zoom-out into a curved 7-monitor toxic-green CRT surveillance room with backlit silhouette & threshold glitch, VHS tracking static + Turbulent Displace ember title + 4-beep tension countdown, brass-stab 3D debris/neon-rune montage with inverse-square HDR Deep Glow & halo-wings deity reveal, and framing foreground hands closing into a tight letterbox eye pinpoint.
---

# Dark-Cinematic 2.5D/3D Manga & CRT Deep-Glow AMV (`dark-manga-3dcrt-deepglow-amv-fx`)

Reverse-engineered via `rea-video` + direct multimodal inspection from `20.mp4` (`1024×576` scaled to `1920×1080` 16:9, `30fps`, `17.80s`).

## 1. Emotional Color-Grade Arc
- **Act 1 (`0.0–2.0s`)**: Obsidian `#090605` + Sepia `#5A3425` + Luminous Amber-Gold `#F2D28B`
- **Act 2 (`2.0–4.25s`)**: Pitch Void `#050C05` + Toxic Phosphor Green `#4DFF3B` + Blown-Out Lime-White `#C8FFC0`
- **Act 3 (`4.25–8.25s`)**: Pure Black `#050505` + VHS Static Grey `#555555` + Ember Coral `#E87A5D`
- **Act 4–5 (`8.25–14.20s`)**: Pitch Black `#040303` + Crimson `#7A1515`/`#C92020` + White-Gold HDR Core `#FFF8E8` + Warm Amber Halo `#FF8C3A` -> Cold Desaturated Shadow.

## 2. Exact 6-Act Prestige AMV Structure
1. **`0.00–2.00s` Bound Hero Inside Giant Ringed Eye**: Gold-black ink silhouette flash -> 4-plane Z-parallax pullback (giant glowing ringed iris -> wide-tracked serif `M O N I T O R I N G / Y O U` -> bound hero + focus reticle `[ + ]` -> blurred foreground 3D ropes + camcorder HUD `00:00:01:29 | 86%`).
2. **`2.00–4.25s` Seamless Pullback Out of 7-Monitor Green CRT Room**: Color grades into toxic phosphor green with radial zoom blur, pulling seamlessly *out of the central CRT screen* to reveal a backlit dark silhouette facing a curved bank of 7 glowing surveillance monitors -> `3.90s` harsh green threshold silhouette glitch.
3. **`4.25–8.25s` VHS Tracking Static + `YOU STILL GOT IT` + 4 Beeps**: Animated horizontal VHS noise bands + `Turbulent Displace` glowing ember-orange serif title -> 4 crisp telemetry beeps (`7.00–8.25s`) pulsing scanlines.
4. **`8.25–12.15s` Brass-Stab 3D Montage**: Drop impact (`8.25s`) sweeping past raised hand + **3D tumbling shaded rock debris** + glowing neon rune triangles -> intense blown-out painted face push (`8.90s`) -> 0.4s black beat cut (`9.90s`) -> high-velocity fire-bokeh & debris fly-through (`10.30s`) -> **Crimson Halo + 8 Luminous Floating Energy Wings/Hands Deity Reveal (`10.85s`)** -> ghostly hand & blinding white-gold flash (`11.90s`).
5. **`12.15–14.20s` Framing Hands -> Letterbox Eye Lock-On**: Two giant painted foreground hands form a director's square around extreme glowing ringed-eye close-up -> black letterbox slit closes tightly while grading warm->cold -> faint lingering white iris pinpoint.
6. **`14.20–17.80s` Minimalist Outro**: Pure black with small centered light serif mark fading cleanly.

## 3. AE Limitations & Local Engineering Solutions
- **Inverse-Square `Deep Glow` (NOT muddy CSS blur)**: Solved via **True Linear-Space 5-Octave Exponential HDR Bloom** (`ae_shader_engine.py` float32 pipeline with ACES highlight compression).
- **Seamless Zoom-Out into Curved 7-CRT Room (Act 1 -> Act 2)**: Solved via live render-to-texture compositing mapping Act 1's actual frame directly onto the curved center CRT monitor with phosphor scanlines & spherical barrel distortion!
- **Bespoke Chiaroscuro Painted Art**: Solved via freshly generated high-craft chiaroscuro painted plates separated into multi-depth parallax planes (foreground hands, hair, eyes, body, ropes, debris).
