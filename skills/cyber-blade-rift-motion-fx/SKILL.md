---
name: cyber-blade-rift-motion-fx
description: High-impact 16:9 6-Act Sword-Unsheathe, Dimensional Rift Eye & Halftone-Wipe Motion-Graphics Editing System reverse-engineered via rea-video from a 14.60s 129 BPM anime/code-rendered weapon showcase (Scarlet Sheath / Ember Rift). Use this skill whenever the user wants to turn any 3D chibi/anime character wielding a custom redesigned weapon (such as a futuristic cyber-plasma blade) and brand logo into a sleek paper-vs-void action showcase featuring polarity flips, swirling plasma vortices, diagonal hard-light unsheathe slashes, almond-shaped dimensional rifts with a branded cyber eye & spinning turbine vortex, manga halftone dot wipes, physically coaxial mid-air blade-to-sheath click-locks, macro sheath pans, and a final logo seal stamp.
---

# Cyber Blade Rift Motion FX — 6-Act 16:9 Weapon & Character Showcase System

> **Reverse-Engineered & Forensically Audited via `rea-video` (`14.60s @ 60fps / 30fps, 129.2 BPM, 6 Narrative Acts`)**
> Designed for **100% CPU-Safe Headless Rendering** (Python/PIL/OpenCV/FFmpeg `-threads 4` + FilmCraft `--gpu-rendering off`) with full theme-color swapping and custom weapon/character replacement.

---

## 1. Visual Identity & Theme-Swap Architecture
The signature tension of this system comes from **extreme Light-to-Dark Polarity Flips**:
- **Minimalist Bright Matte Paper Studio (Acts 1, 5, 6)**: Textured light paper with subtle micro-grain vignette, crisp editorial top-left header lockup, architectural corner hairlines, and grounded studio contact shadows.
- **Deep Obsidian Energy Void (Acts 2, 3, 4)**: Pure dark void lit exclusively by **true additive/screen (`ImageChops.screen`) multi-layer Gaussian blooms** — never flat vector opacity circles!

### Proven Theme Swap Preset (`Optimum Aether Rift` — replaces Crimson/Fire/Beige)
| Layer Role | Reference Default | Optimum Aether Rift Theme |
|---|---|---|
| Light Paper Studio | Warm Beige `#ECE7DD` | Cool Platinum-Ice Paper `#EAF0F7` |
| Dark Void Backdrop | Warm Ink Black `#0A0808` | Deep Cyber Obsidian `#070A12` |
| Primary Energy Glow | Molten Fire Orange | Electric Plasma Cyan `#38F2FF` |
| Secondary Accent / Sparks | Crimson Red `#D91E2A` | Neon Cyber Lime `#8AFF3D` |
| Tertiary Rim / Aura | Dark Maroon | Cyber Lavender `#B388FF` |
| Specular Core | Warm Yellow-White | Liquid Chrome White `#F4FAFF` |
| Signature Weapon | Traditional Katana | Futuristic Brushed-Titanium Cyber Plasma Blade (`∞` crossguard + circuit sheath + holographic ribbons) |
| Final Stamp | Red Kanji Hanko Seal | Chamfered Obsidian/Neon-Lime Cyber Seal framing 3D Metallic Brand Logo |

---

## 2. Exact 6-Act Blueprint (`14.633s @ 30fps = 439 frames`)

| Act | Timecode | Visual Choreography | Motion & FX Signature |
|---|---|---|---|
| **Act 1 — Paper Intro & Eclipse** | `0.00–1.12s` | Bright paper studio, top-left editorial logo/title lockup, character in composed stance + upright grounded sheathed blade. At `0.34s` swirling ink/neon wind arcs build; at `0.44s` character snaps into quick-draw stance as a glowing concentric eclipse ring swallows the canvas into dark void. | `ease_out_back` pose snap, swirling concentric wind arcs, soft additive hilt charge bloom, dark eclipse takeover. |
| **Act 2 — Plasma Vortex & Unsheathe Slash** | `1.12–3.23s` | Pitch-black void + giant pulsing concentric neon ring. `1.12–2.78s`: 3D character crouched in quick-draw with soft screen-blended plasma bloom + tapered anamorphic lens flare right on the sword collar + 36 swirling back/front vortex comet arcs. `2.78–3.23s`: Explosive leaping diagonal slash with trailing cyan ghosts and full-screen hard-light plasma slash beam! | True `ImageChops.screen` additive bloom, RGB split strictly on bg/beam (keeping 3D character razor-crisp!), damped camera shake. |
| **Act 3 — Negative Space Hairline** | `3.23–3.85s` | Sudden dramatic minimalism: empty cyber sheath drifting bottom-left while a single curved glowing diagonal slash hairline cuts cleanly across pitch-black space. | Expanding glow thickness via `ease_in_cubic` leading directly into the rift tear. |
| **Act 4 — Dimensional Rift Eye -> Vortex -> Cleave** | `3.85–9.95s` | Diagonal hairline tears open into a tilted (`-16.5°`) almond-shaped dimensional rift rimmed with blazing multi-layer neon fire & 28 crackling lightning tendrils. `4.47–7.80s`: Lush radial cosmic sclera + 48-fiber glowing iris + blinking cyber eyelids + 3D metallic Brand Logo gleaming inside the pupil! `7.80–9.18s`: Morphs into fast-spinning 24-blade plasma turbine vortex. `9.18–9.95s`: Second diagonal slash cleaves the rift with shattering rays, RGB split, and crisp leaping character! | Clipped polygon rift mask, slow `1.0 -> 1.16` camera push-in, cosine eye blink (`3.30–3.54s` local), additive turbine vortex, crisp foreground hero pass. |
| **Act 5 — Manga Halftone Wipe -> Coaxial Blade Sheathing -> Macro Pan** | `9.95–12.75s` | `9.95–10.67s`: Diagonal manga halftone dot sweep clears the dark void back to bright paper with twin slash tracks & cyber ink splatters. `9.95–10.97s`: Unsheathed blade spins mid-air down onto exact `+17.5°` diagonal axis. `10.97–11.80s`: Blade slides **blade-tip-first** strictly coaxial behind the open sheath mouth until crossguard locks flush (`CLICK!` shockwave ping + metallic glint star at `11.58s`!). `11.80–12.75s`: Zero-jump macro zoom pan rotating the sheathed blade smoothly upright (`+17.5° -> +105.5°`). | Halftone distance-field dot wipe, exact physical collinear axis math (`CYBER_SWORD_FLIP` & `CYBER_SHEATH_FLIP`), sword-behind-sheath layering. |
| **Act 6 — Hero Swagger Pose & Brand Seal Stamp** | `12.75–14.63s` | Clean bright paper studio with corner grid hairlines. Left: 3D character resting glowing blade coolly over shoulder with subtle breathing motion. Center: grounded upright sheathed blade settling continuously from Act 5. Right (`13.45s`): Iconic chamfered 3D Brand Seal slams down with `ease_out_back` overshoot, radiating neon splatter dots, and impact camera shake! | Continuous blade orientation match, non-overlapping splatter orbit, micro-breathing idle loop. |

---

## 3. Mandatory Asset Cutout & Physical Alignment Safeguards
1. **Gradient-Barrier Cutout + Glow Halo Decontamination**:
   - When cutting out 3D characters holding glowing neon weapons rendered on dark charcoal studio backgrounds (`#3C3C3E`), naive color thresholding either leaves a muddy olive-grey halo on bright paper OR bites into dark charcoal clothing.
   - **Solution**: Use tight flat-background flood-fill (`dist_bg < 10.5` OR `dist_bg < 15 & Sobel_grad < 10`) combined with **olive/teal glow-fog detection ONLY** (`max_c < 155 & g - r >= 10 & grad < 32`), solid exterior contour fill (`cv2.RETR_EXTERNAL`) for characters so zero interior holes appear in dark goggles/jackets, and strictly lower-ribbon-zone thresholding (`y >= collar_bottom & max_c < 145`) for hollow holographic scabbard ribbons.
   - **ALWAYS proof every PNG cutout on BOTH `#FF00FF` magenta AND bright `#EAF0F7` platinum paper** AND pass `qc_frame_crosscheck.py --cutouts-dir` with `{"cutout_issues": []}`.
2. **Coaxial Blade-Tip-First Sheathing Geometry**:
   - Always verify sprite orientation visually before animating Act 5: if sheath lies on the left pointing up-right (`+17.5°`), its **closed cap must be bottom-left** and **open mouth top-right** (`FLIP_LEFT_RIGHT` if source mouth is on left), and the entering sword must have **blade tip bottom-left, hilt top-right**, scaled so `blade_length <= 0.94 * sheath_length` (guaranteeing zero blade poke-through at the closed cap!).
3. **Zero Trailing Black Frames**:
   - Always measure exact WAV audio duration via `ffprobe` (`e.g. 14.6347s`) and set `TOTAL_FRAMES = ceil(audio_dur * FPS)` (`439 frames @ 30fps`) so FilmCraft never appends silent/black frames at the tail.
4. **CPU-Safe Export & Mandatory Hard-Gate QC**:
   - Render frames via FFmpeg `-threads 4`, assemble & export in FilmCraft with `--gpu-rendering off`.
   - Before delivering, extract full `0.25s` contact sheets + `0.10s` transition tiles (`rea-video tiles`) AND directly watch the final `.mp4` via `read_file` to guarantee **0% defects**.
