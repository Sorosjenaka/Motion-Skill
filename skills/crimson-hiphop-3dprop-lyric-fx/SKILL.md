---
name: crimson-hiphop-3dprop-lyric-fx
description: >-
  High-gloss 1:1 (1080x1080 @ 24fps, 18.00s, ~118 BPM Atlanta Trap) Signal-Crimson Hip-Hop Editorial Magazine, Rotoscoped Multi-Pose Cutout, Beveled Chrome/Gold Calligraphy, Xerographic Impact Flash & 3D Extruded Props (3D Metallic $, 3D Diamond Road Sign + iOS Camera Zoom, 3D Rotating iPhone) lyric edit reverse-engineered via rea-video from 17.mp4.
---

# Crimson Hip-Hop Editorial & 3D Prop Lyric Edit (`crimson-hiphop-3dprop-lyric-fx`)

Reverse-engineered via `rea-video` + direct multimodal inspection from `17.mp4` (`720×720` scaled to `1080×1080` 1:1, `24fps`, `18.00s`, `~118 BPM`).

## 1. Visual Palette & Typography
- **Signal Crimson**: `#CC0E14` / `#E01319` | **Pitch Black**: `#080808` | **Pure White**: `#FFFFFF` | **Chrome Silver**: `#D8DCE2` | **Acid Editorial Gold (Finale)**: `#F4C41A`
- **Typography**: Ultra-condensed heavy block sans (`Anton`/`Impact`) + **3D Beveled Metallic Chrome/Gold Swash Script** + 7pt editorial footnote paragraphs + MPAA/ESRB/Parental Advisory badges.

## 2. Exact 12-Beat Editorial & 3D Prop Structure
1. `0.00–0.40s`: Black void crimson `HOLD UP` slam.
2. `0.40–2.40s`: Whip-pan -> vertical crimson `BUSTDOWN` + magazine cover cutout sandwich + floating CRT TV + ESRB `E`.
3. `2.40–3.20s`: Crimson light-streak whip -> red studio viewfinder card (`R RESTRICTED`, `1080P/24FPS`, vinyl peeking left, beveled chrome script).
4. `3.20–4.30s`: Yellow-green rim-lit cutout over crimson card + soft-to-sharp rack focus.
5. `4.30–6.10s`: Bokeh macro -> white Polaroid pull-out -> crimson barcode cover -> **2-frame B&W Xerographic High-Contrast Impact Flash (`6.00s`)**.
6. `6.10–8.50s`: Motion-blurred crimson bridge -> **Diagonal Split-Screen Pan** (`I HATE BEIN'` / `IN MY FEELS`) with beveled metallic script.
7. `8.50–9.90s`: Diagonal split + **True 3D Extruded Glossy Metallic Red/Chrome `$`** scaling/rotating in Z-space + flying bill.
8. `9.90–11.30s`: Stretched crimson `BILLS` -> bright red 3D perspective grid stage with concert-mic cutout.
9. `11.30–13.80s`: **True 3D Swinging Red Diamond Road Sign on Steel Pole** + **iOS Camera HUD DoF rack-focus push**.
10. `13.80–14.90s`: **Acid-Gold (`#F4C41A`) Rounded Outer Frame** over graffiti stage.
11. `14.90–16.40s`: Yellow frame over crimson + **True 3D Rotating Glossy Dark-Red iPhone** + **Embossed 3D Metallic Gold Calligraphy `Never`** -> hard cut black (`16.40s`, audio tails to `18.00s`).

## 3. AE Limitations & Local Engineering Solutions
- **Element 3D Props (`$`, Road Sign, iPhone)**: Solved via analytical 3D raycast/projected shaded meshes (or Three.js renders) with specular environment reflection.
- **Beveled Chrome/Gold Calligraphy**: Solved via `cv2.distanceTransform` + `Sobel` Blinn-Phong metallic heightfield shader from `ae_shader_engine.py`.
- **Live-Action Variety**: Solved via 4–6 brand-new luxury-streetwear editorial poses with 2.5D breathing, lighting color-grades, and subtle parallax motion.
