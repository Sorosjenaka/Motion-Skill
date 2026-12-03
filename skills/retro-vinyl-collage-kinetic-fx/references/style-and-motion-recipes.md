# Visual & Motion Recipes (`retro-vinyl-collage-kinetic-fx` V2)

Production-proven React / Remotion / SVG / CSS primitives reproducing all 7 visual modules of `3.mp4` plus Module 8 (`6-Hero Runway Outro`), hardened cleanly on Windows CPU-safe headless rendering with **zero occlusion or clipping defects**.

---

## 1. Module 1 — Kinetic Ochre Poster + 3D Uncurling Zine Cylinder

- **Canvas**: Warm ochre `#D2822D` with two crimson pill blobs (`borderRadius: 999`, `#A74C2F`, opacity `0.85`).
- **Slanted Tall Display Type (Left Column)**: Shift `left: 42, top: 150`, italic display sizes calibrated for clean right-edge margin (`line1: 140`, `line2: 162`, `line3: 122`), dark ink `#3B2E21` + cream `#E0DFE0` + stroked crimson accent line.
- **3D Uncurling Magazine / Zine Cover (Right Column)**:
  - Position container `right: 34, top: 175, width: 422, height: 690` inside `<AbsoluteFill perspective={1200}>`.
  - Animate unroll `rotateY(interpolate(f, [4, 18], [74, -4]))` + `translateX(interpolate(f, [4, 18], [340, 0]))`, sweeping specular sheen across the dark card.
  - Anchor hero cutout (`_editorial` pose) cleanly at `left: '50%', bottom: 62, height: 425` over a crimson/cream starburst SVG.
  - **V2 Footer Rule**: Render `zineBanner` as a crisp **horizontal dark-backed footer bar** (`bottom: 16, left: 24, right: 24, fontSize: 28, backgroundColor: 'rgba(26, 20, 16, 0.86)'`) — never a vertical spine strip crossing the character's arm.

---

## 2. Module 2 — Staggered 3-Column Magazine Collage + Non-Occluding Frames

- **Sub-phase A (Inset Card Zoom)**: Frame `insetHero` (`_portrait` or `_editorial`) inside a `660×520` `#2B2523` double-bordered frame (`height: 390, marginBottom: 46`). Place `insetTitle` inside a crisp bottom dark pill (`bottom: 18, fontSize: 48, backgroundColor: 'rgba(26, 20, 16, 0.86)', padding: '4px 18px'`) so it stays completely below the character's boots.
- **Sub-phase B (3-Column Staggered Print Collage)**: 3 vertical cards (`width: 310, height: 610`) angled (`-4deg`, `+2deg`, `-3deg`) with distinct character poses (`yOffset: -50 / +30 / +85`).
- **V2 Viewfinder Masks Rule**: Never drop opaque `#E0DFE0` boxes over characters' faces! Overlay:
  - Translucent cream viewfinder frame (`left: 330, top: 230, width: 390, height: 280`, `backgroundColor: 'rgba(224, 223, 224, 0.08)'`, `border: '4px solid #E0DFE0'`).
  - Animated white hairline wireframe (`border: '3px solid #FFFFFF'`, expanding width `180 -> 420`).
  - Crisp thin horizontal cream editorial ticker bar along the lower margin (`right: 54, bottom: 48, width: 340, height: 14, backgroundColor: '#E0DFE0'`).

---

## 3. Module 3 — Sliced Walk Silhouette Strips + Horizontal Piano-Key Wipe

- **Silhouette Strips**: Render `6` vertical rounded cream cards (`#E0DFE0`) separated by narrow gaps inside a row flex container (`flexDirection: 'row'`). Inside each strip place a distinct **`_walk_sil.png` / `_sil.png`** Xerox cutout stepping diagonally (`ri % 2 === 0 ? -45 : +45`) under tumbling giant ink/crimson stencil letters (`O` / `P` or `9` / `2`).
- **Piano-Key Vertical Slit Wipe (`0.43s`)**:
  - Wrap `<AbsoluteFill style={{ backgroundColor: VINYL_COLORS.ochreDeep, display: 'flex', flexDirection: 'row', alignItems: 'flex-end', padding: '0 22px', gap: 8 }}>` — **`flexDirection: 'row'` is mandatory** because Remotion `<AbsoluteFill>` defaults to `'column'`.
  - Animate `18` tall cream keys + alternating dark chestnut accent bars along a sine phase offset (`Math.sin(f * 0.45 + idx * 0.45)`).

---

## 4. Module 4 — Crisp 3×3 Hairline Grid + Spinning Vinyl LP Turntable

- **Sub-phase A (3×3 Hairline Grid Inset)**: Place warm sepia-graded `gridHero` (`_portrait` or `_action`) on the left third (`left: '35%', top: '52%', height: 720`) so `gridSideLabel` (`right: 36, top: '48%', fontSize: 94, maxWidth: 380, lineHeight: 0.92`) wraps cleanly on the right without touching shoulders or accessories. Overlay crisp fixed `3×3` `2px` gridlines (`rgba(224,223,224,0.88)`).
- **Sub-phase B (Turntable Canvas Morph)**:
  - Burnt Crimson S-ribbon SVG sweeping under a rotating black 12" vinyl LP (`rotate(${vf * 12}deg)`).
  - Center `centerDisc` (`_portrait_disc.png`, `345×345`) atop the LP hub and orbiting upper-right `orbitDisc` (`215×215`).
  - **V2 Transition Mask Rule**: Replace any solid square wipe with a **hollow circular iris ring** (`borderRadius: '50%', backgroundColor: 'transparent', border: '8px solid #E0DFE0'`) so faces inside the disc remain 100% unobstructed.
  - Pair with two tilted crimson tags (`-11deg` / `+8deg`) and bottom-left `HELLO my name is` creator plate.

---

## 5. Module 5 — Sawtooth `evenodd` Punch-In → 16-Spoke Radial Sunburst Wheel

- **Sub-phase A (Sawtooth Perimeter Frame)**:
  - Zoom `punchHero` (`_action` pose, `scale: 0.96 -> 1.24`) centered inside a dark charcoal backing.
  - **CRITICAL V2 SVG FIX**: The SVG `<polygon>` combining outer bounds (`0,0 1080,0 ...`) and inner jagged vertices MUST declare **`fillRule="evenodd"`** (`<polygon points="..." fill={VINYL_COLORS.ochre} fillRule="evenodd" />`), cutting out the center window cleanly instead of painting a solid ochre wall!
  - Anchor twin tilted mini magazine cards (`left: 28` & `right: 28`, `bottom: 36`) using secondary character poses.
- **Sub-phase B (16-Spoke Sunburst Circle + Whip Exit)**:
  - Render `16` alternating triangular wedges (`22.5°` each) in **Burnt Crimson `#AB4330`** & **Muted Slate-Teal `#727C7B`**, spinning (`wheelRot = sf * 4.2`).
  - Center `590×590` white-rimmed dark circular aperture (`border: '12px solid #E0DFE0'`) holding a dynamic **`_action`** cutout scaling subtly (`0.95 -> 1.07`) + tilted bottom-right crimson placard (`-7deg`), sliding `-180px` whip exit at tail frames.

---

## 6. Module 6 — Sepia Wireframe Finder + Background Cutout Depth Sandwich

- **Sub-phase A**: Horizontal pixel-stretch slit open (`scaleX: 2.1 -> 1.0`) reveals `finderHero` (`_portrait`) behind a `3px` white wireframe reticle box + amber script stamp lower-right.
- **Sub-phase B (Unobstructed Depth Sandwich)**:
  1. Warm sepia radial vignette backdrop.
  2. Giant slanted cream condensed headline (`bgWord1`, `bgWord2`, `fontSize: 196`, `left: 52, top: 96`, `rotate(-6deg)`) with **`badgeWord` stacked cleanly BELOW `bgWord2`** (`marginTop: 18, fontSize: 58`) so it never gets hidden behind hats or hair!
  3. Sharp foreground character cutout (`depthHero`, `left: '64%', height: 760, zIndex: 8`) overlapping the right side of the giant letters while leaving the left crimson badge 100% clear.

---

## 7. Module 7 — Vintage Cream Parchment + Crimson Masking-Tape Climax

- **Diagonal Razor Entry**: Reveal aged parchment gradient (`#DCDAD8 -> #B89462`) via `clipPath: polygon(${wipeX}% 0%, 100% 0%, 100% 100%, ${Math.max(0, wipeX - 18)}% 100%)` starting at `wipeX = interpolate(f, [0, 4], [72, 0])`.
- **Single-Line + Masking-Tape Typography**:
  - Upper line (`line1`): Set `whiteSpace: 'nowrap'`, `textAlign: 'center'`, and responsive `fontSize: line1.length >= 10 ? 154 : 185` so long phrases (`"USE OPTIMUM"`) never wrap awkwardly.
  - Central tilted crimson tape strip (`backgroundColor: '#AB4330'`, `padding: '10px 44px'`, `rotate(tapeTilt)`) holding bold Amber-Gold (`#DF8729`) text + crisp `bottomLine` below.
- **Clean Text Dissolve Exit**: In the final 4 frames, animate central block `opacity: interpolate(..., [1, 0])` + `scale: ... * interpolate(..., [1, 1.12])` down into pure warm parchment — **never** stamp a floating `900×760` box that leaves cropped letters sticking out along canvas margins!

---

## 8. Module 8 — 6-Hero Retro Squad Runway Outro (`f468–510`, `15.60–17.00s`)

- **Stage Layout**: Radial espresso vignette (`#3B2E21 -> #140F0C`) framed in `10px` ochre border.
  - Top bar: spinning miniature vinyl SVG + brand domain (`getoptimum.xyz`) + rounded crimson tech-pill.
  - Center headline: italicized amber display title (`fontSize: 108`) + white uppercase sub-metrics (`letterSpacing: '0.08em'`).
  - Bottom warm ochre stage floor strip (`left: 36, right: 36, bottom: 92, height: 18`) + roll-call names at `bottom: 34`.
- **Flush Ensemble Grounding Formula**:
  - Position hero wrapper divs along `bottom: 98` anchored horizontally with `translate(-50%, ...)`.
  - On every `<Img>`, set **`objectFit: 'contain'`** AND **`objectPosition: 'center bottom'`** paired with an explicit aspect-ratio-calibrated `maxWidth: hero.mw` (`205–276` depending on hat/coat width) so wide accessories scale harmoniously AND every character's boots rest 100% flush along `bottom: 98`.

---

## 9. Mandatory Multi-Pose Pack & Module Casting Matrix

Generate **2–4 varied poses** per main hero with `image-generator` before assembly:

| Module | Best Pose Variant | Example Prompt / Action Cue |
| :--- | :--- | :--- |
| **M1 Zine Cover** | `_editorial` | Confident cover pose, one hand adjusting jacket/goggles or pointing forward |
| **M2 Inset & Collage** | `_portrait` / `_editorial` | Calm smirk, crossed arms, or slight angled hip lean inside print panel |
| **M3 Walk Strips** | `_walk` (`_sil`) | 3/4 side walking stride / dynamic footwork silhouettes |
| **M4 Grid & Vinyl Hub** | `_portrait` (`_disc`) | Cheerful grin, wink, or two-finger salute framing face inside LP disc |
| **M5 Sawtooth & Sunburst** | `_action` | Energetic jump, cyber blade draw, hype punch, or dynamic 3/4 turn |
| **M6 Finder & Depth** | `_portrait` / `_action` | Focused stare for reticle finder; hero stance standing proud over giant copy |
| **M8 Squad Outro** | `_outro` / distinct base | Unified celebratory lineup stance with distinct gestures across the 6 heroes |

### `image-generator` Prompt Lock Pattern
```text
Generate a 3D stylized vinyl-toy chibi pose of <CHARACTER_NAME> keeping exact face, eyes, hairline,
outfit, hat/goggles, and signature color palette identical to <REF_IMAGE>. New pose: <SPECIFIC_POSE_AND_GESTURE>
(full body head-to-toe clearly visible, zero cropping). Place against a completely flat, solid, matte
high-contrast light-neutral grey background (#CFCFCF) with zero floor shadows, zero gradients, and zero text.
```
Run generated PNGs through `birefnet-general-lite` -> `scripts/prep_vinyl_assets.py` -> visually check on `#CD8334` ochre & `#CECBBF` parchment before animating.
