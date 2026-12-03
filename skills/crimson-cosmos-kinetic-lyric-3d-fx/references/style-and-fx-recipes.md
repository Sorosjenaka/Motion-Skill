# Style & FX Recipes (OpenDesign + TextureCraft + Three.js / HyperFrames)

## 1. TextureCraft PBR Crimson Paper & Obsidian Grain
Never use flat `#5B1722` fills. Layer TextureCraft CLI baked maps (`1024×1024`) in CSS/Canvas/Shader:
- **Crimson Paper Layer**: Base `#5B1722` radial gradient (`#6A232F` center -> `#46121A` vignette) + `tex_paper_roughness.png` (`mix-blend-mode: soft-light`, `opacity: 0.28`) + `tex_sign_worn_roughness.png` (`mix-blend-mode: overlay`, `opacity: 0.14`) stepped on 12fps tactile micro-shift.
- **Charcoal Editorial Blocks**: `#1B191A` rectangles (`box-shadow: 0 18px 42px rgba(0,0,0,0.48)`) with `1px solid rgba(217,179,124,0.12)` bevels and subtle paper-grain overlay.

## 2. Diagonal Jagged Nebula Tear Shader (`Shot #02`, `1.125–2.000s`)
- Compute rotated coordinate `d = (uv.x + uv.y) * 0.707 - tearProgress` perturbed by multi-octave FBM (`fbm(uv * 14.0) * 0.085`).
- Mask `paperAlpha = smoothstep(0.0, 0.025, abs(d) - gapWidth)`:
  - Inside gap: composite 3D Earth + Moon + starfield.
  - Along torn border (`abs(d) - gapWidth < 0.035`): render glowing charcoal/cyan ink edge (`#0A1118` + subtle `#38BDF8` atmospheric bleed).

## 3. 3D Earth, Cratered Moon & Expanding Solar Eclipse (`Three.js` / `html-in-canvas`)
- **Earth (`Shot #02, #05, #12`)**: `THREE.SphereGeometry(1, 64, 64)` with equirectangular Earth + cloud layer + custom Fresnel atmospheric rim (`pow(1.0 - dot(N, V), 3.2)` tinted `#68B5FF`).
- **Moon (`Shot #02, #03, #05`)**: High-bump normal-mapped cratered sphere (`roughness: 0.92`) with animated depth-of-field pull (`blur(12px -> 0px)` over `0.35s`).
- **Solar Eclipse Climax (`Shot #12`, `14.38–16.33s`)**: Radial volumetric flare positioned at upper-right limb (`~35°`), expanding `flareRadius` via `easeInCubic` with linear-space `#DCE3BE -> #FACC15 -> #FF8A1E` additive bloom until engulfing the sunlit hemisphere right before hard cut at `16.375s`.

## 4. OpenDesign HyperFrames + GSAP Kinetic Typography Rig
- Mount every scene inside a 3D perspective stage (`perspective: 1400px; transform-style: preserve-3d`) driven deterministically by `window.__timelines["main"] = gsap.timeline({ paused: true })`.
- Pair primary kinetic display words (`gsap.from(...)` with velocity-synced CSS `filter` / directional blur) with low-opacity background poetry/protocol manifesto columns (`opacity: 0.28–0.45`, `#D9B37C`) and coral `#C84245` postage-stamp emblem badges (`border: 2px solid #D9B37C`, corner 4-point sparkles).
- When mixing character poses across scenes, vary **both pose PNG and shader/stylistic treatment** per shot (2D flat stamp silhouette -> cosmic rim-lit 3D -> monochrome editorial card -> coral halftone sticker -> eclipse silhouette) with `0%` consecutive pose reuse.
