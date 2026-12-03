# UI Morph & Kinetic Lyric Recipes (`ios-liquid-ui-kinetic-lyric-fx`)

Production CSS / SVG / Remotion building blocks reconstructing every signature transition from `6.mp4` cleanly offline on Windows (`30fps`, zero GPU required).

---

## 1. Chromatic Aberration Monogram Flash + Ghost-Stroke Title (Beat 1)

- **RGB Chromatic Split Spark (`0.75s`)**: Render the same inline `<svg>` brand mark 3 times stacked (`position: absolute`):
  - Red channel offset: `translate(-deltaX, 0)`, fill `#EF4444`, `mixBlendMode: 'screen'`
  - Cyan channel offset: `translate(+deltaX, 0)`, fill `#38BDF8`, `mixBlendMode: 'screen'`
  - White core: fill `#FFFFFF`, `filter: drop-shadow(0 0 12px rgba(255,255,255,0.65))`
  - Decay `deltaX` sharply over `6` frames (`12px -> 0px`).
- **Hollow Outlined Backdrop + Crisp Fill Title (`2.5–3.87s`)**:
  - Background layer: `fontSize: 210`, `-webkit-text-stroke: 2px rgba(255,255,255,0.28)`, `color: transparent` (`LIVIN' / LOVELY`).
  - Foreground layer: `fontSize: 84`, `fontWeight: 800`, `color: '#FFFFFF'`, popping cleanly left-to-center using tight `spring({ damping: 14, stiffness: 220 })`.

---

## 2. Elastic Pill Morph & Directional Blur Carousel (Beat 2)

- **Elastic Capsule Reveal**: Animate container width (`140px -> 760px`) & border-radius (`999px`) simultaneously with subtle radial gradient shimmer border (`rgba(255,255,255,0.35)`).
- **Progress Arc**: SVG `<circle r={44} strokeDasharray={276} strokeDashoffset={276 * (1 - p)} />` hugging the circular thumbnail inside the pill.
- **Horizontal Album Whip (`6.0–6.7s`)**: Wrap the horizontal strip in SVG filter `<feGaussianBlur stdDeviation="24 0.5" />` toggled dynamically while carousel velocity peaks (`interpolate` steep S-curve).

---

## 3. Control Center Frosted Squircle & Circular Camera Portal (Beat 3)

- **Translucent iOS 18 Glass Mixin (CPU-Safe)**:
  - Avoid slow deep Chrome `backdrop-filter` stacking across 20 elements; simulate crisp iOS 18 glass using translucent gradient fills (`linear-gradient(155deg, rgba(82,88,96,0.62), rgba(44,48,54,0.72))`), `1.2px solid rgba(255,255,255,0.22)`, and inner top gleam (`inset 0 1px 0 rgba(255,255,255,0.28)`).
- **Camera Button Optical Dive (`8.07–8.60s`)**:
  - Pin transform origin directly at the circular Camera icon center (`transformOrigin: 'Xpx Ypx'`).
  - Scale `1.0 -> 9.5` while rotating `-18deg` over `14` frames; at scale `> 3.5`, crossfade an expanding circular `clipPath: circle(...)` containing Shot #8's tilted Camera viewfinder!

---

## 4. Monochrome Radial Sunburst + Inline Orange Lyric Stamp (Beat 4)

- **SVG Radial Sunburst Background**:
  - Generate `24` alternating dark charcoal wedges (`#18181B` and `#262629`) radiating from `(50%, 50%)` inside a rotated rounded viewfinder box (`transform: rotate(-11deg)`).
  - Overlay real translucent iOS Camera chrome around edges (`HEIC 24`, vertical zoom scale `0.5 1x 2 3`, circular white shutter button + `VIDEO PHOTO` mode selector).
- **Glowing Motif + Color-Pop Accent Word**:
  - Render central handwritten/stylized `?` (or brand mark) with `drop-shadow(0 0 18px rgba(255,255,255,0.85))`.
  - Render white uppercase sans words (`I WANNA`) stacked neatly above fiery Orange **`#EB6926`** hero word (`BE`), panning cleanly right onto `WITH YOU` before clamping via circular `clip-path: circle(88px at 50% 50%)`.

---

## 5. Bright Liquid Dock Whip -> AI 3-Dot Elastic Composer (Beats 6–7)

- **Daytime Liquid Wave Backdrop**: Soft oversized overlapping radial blobs in Mint `#A1E0D9` and Sapphire `#3F6EC8` drifting smoothly behind a crisp white frosted pill (`borderRadius: 42`, `boxShadow: 0 24px 60px rgba(0,0,0,0.2)`).
- **AI Input State Machine (`12.43–16.27s`)**:
  1. *Typing state*: Dark pill (`#232326`, border `1px solid rgba(255,255,255,0.18)`), `+` icon left, character-by-character revealed lyric slice (`text.slice(0, charCount)`), mic & oscillating equalizer icon right.
  2. *Attachment chips*: Rounded squares (`96×96`, `borderRadius: 18`) holding the sunburst `?` motif + top-right circular `(X)` close button snapping above the bar.
  3. *3-Dot Elastic Morph (`14.43–15.05s`)*: Compress capsule width rapidly (`560px -> 140px`), fade text to 3 vertically staggered bouncing grey circles (`y = Math.sin(f * 0.45 - idx * 1.1) * 7`), then spring width back open (`140px -> 420px`) displaying the sent rounded bubble above a large `240×240` rounded sunburst square!

---

## 6. Light-Mode Safari Share Sheet Inline Lyric Hijack (Beat 8)

- **Sharp Polarity Flip**: Instant `#000000 -> #EFEEF3` cut wakes up viewer eye attention at `16.27s`:
  - Modal sheet (`borderRadius: 34`, background `#F2F1F6`, subtle top grey grabber pill).
  - Horizontal icon shelf (`Copy`, `Add to Favorites`, `Eyeglasses` **caption swapped live**, `Add Bookmark`) inside `#DCDCE0` circles (`78×78`).
  - Vertical grouped list (`background: #FFFFFF`, hairline separators `#E5E5EA`, `padding: 18px 24px`): bind middle visible rows (`Book` row / `Compass` row) cleanly to kinetic lyric word swaps timed frame-for-frame to the closing vocal syllables (`Wit -> Be -> You`)!

---

## 7. V2 Production-Hardened Fixes & 3D Macro Camera Swoops (Verified on 1920×1080 571f Render)

These battle-tested guardrails eliminate every subtle visual artifact uncovered during V1 → V2 4-Squad production:

1. **Beat 1 Cyan Optical Flare (`0` Dark Centerline Artifact)**:
   - Render horizontal optical flares as pure inline SVG `<ellipse>` strokes (`url(#ios-flare-grad)` + `filter="url(#cin-neon-cyan)"`) rather than HTML/CSS gradient bars (which can exhibit a dark hairline in Chromium Headless).
   - Counter-sweep hollow ghost backdrop rows (`-85 -> +45px` vs `+85 -> -45px`) behind staggered `'flyUpElastic'` headlines so Phase B (`f68–115`) stays continuously alive (`0` frozen runs).
2. **Beat 2 Outer Liquid Membrane & Card Vertical Bound (`zoom <= 1.50`)**:
   - Build `LiquidMembraneBorder` with **`24` segments** strictly outside (`pad = 4px`, `topY = -4`, `botY = height + 4`) attenuated by `Math.sin(u * Math.PI)` so waves flow smoothly without cutting polygonal triangles inside the dark Spotify pill.
   - Cap Phase 2C whip camera zoom at **`<= 1.50×`** so `470×560` squad cards (`560 × 1.50 = 840px < 1080px`) never crop vertically on `16:9`.
3. **Beat 3→4 Portal Frame & Coordinate Lock**:
   - Render Beat 3 entry shatter with 6 lightweight angled translucent shard `<div>`s (`f < 13`, zero `backdrop-filter`).
   - Because `useIosCamera` translates `(960 - px, 540 - py)` to `(960, 540)` before scaling into the Camera icon (`x: -558, y: -172, zoom: 2.65 -> 11.5`), center `CameraRingFractureOverlay` at `(960, 540)` and expand `clipPath: circle(... at 50% 50%)`.
   - Always pass **`frameOverride={localFrame}`** inside `Beat4CameraViewfinderStage` (`localFrame={0}` when mounted inside Beat 3's portal) so Beat 4's camera starts cleanly at `-12deg` instead of reading Beat 3's `f46..56` keyframes, then sweeps diagonally onto **`+9.2deg`** Dutch-tilt (`zoom: 1.66`) on `WITH YOU`.
4. **Beat 5 Gallery `3×3` Unclipped CSS Grid**:
   - Set `gridTemplateColumns: 'repeat(3, minmax(0, 1fr))'`, `gridTemplateRows: 'repeat(3, minmax(0, 1fr))'`, `minHeight: 0`, `minWidth: 0`, and wrap each hero `<Img>` inside `position: 'absolute', inset: '8px 16px 38px'` (`maxHeight: '100%', objectFit: 'contain'`) so rows 2 & 3 never overflow or clip during `1 -> Cross -> 3×3` expansion (`1.90× -> 1.03×` pullback).
5. **Beat 6 Symmetric App Dock (`stripX = -456`)**:
   - Keep an odd `11`-item symmetric `dockItems` list around index `7` (`Optimum AI`) landing at `stripX = -456` with `easeOutExpo` + `#cin-blur-x-heavy` peak (`f3–14`), then plunge **`1.18× -> 2.95×` (`rz: 0.8 -> 14.5deg`)** while spinning the 4-point star `0 -> 165deg`.
6. **Beat 7 Crisp Cursor Tracking & 3-Dot → Preview Pill Morph**:
   - Disable `autoBlur` on Beat 7 so typed glyphs stay razor-sharp during the cursor pan (`x: 240 -> -90, zoom: 1.72 -> 1.88`) and elastic typing (`'typePopFlexible'`).
   - Include a brief intermediate `6`-frame preview pill (`73 <= f < 79`: `"i wanna"`) between the bouncing 3-dot collapse (`f60–72`) and final sent pill + `480×480` sunburst card (`f79–114`).
7. **Beat 8 Crisp Mosaic Wipe & Unclipped Safari Share Sheet (`1.66×` Cap)**:
   - Reveal Light Safari (`#EFEEF3`) via 6-frame `PixelMosaicWipeOverlay` (`f0–6`).
   - Keep `autoBlur: false` and horizontal `x: 0` with peak `zoom: 1.66` on a `1120px` Safari sheet (`1120 × 1.66 = 1859px < 1920px`) so `Copy`, `AirDrop`, `getoptimum.xyz`, and scrolled rows stay 100% legible and unclipped.
   - Add an `18px` `#F3F2F7 -> transparent` top fade strip at the top of the scroll container so upward-scrolling descenders fade smoothly beneath the Action Shelf. Hold clean `#000000` for the final `24` frames (`f547–570`, `0.80s`).
