---
name: ae-effect-stacks-hud-vfx
description: >-
  After Effects "My Effect Stacks" (5 Signature Visual Compositing Stacks + 3D Glossy Inflated Balloon Wave Intro Typography + Rotating Crosshair Reticles + Staggered Color-Coded White Editorial HUD) reverse-engineered via rea-video from 17.mp4 (768x576 @ 30fps, 23.93s, 18 shots, 103.4 BPM C major, 42.6 cuts/min, by yuhhta) and battle-tested through full 1920x1080 @ 60fps 4-Squad Optimum production (9.0–9.5/10 visual QC verified). USE WHENEVER creating multi-layer tech/protocol architecture breakdowns, VFX shader showcases, or anime/3D-character hype reels that transform each character/scene through 5 distinct AE looks: Stack 01 Fiery Datamosh + Color Emboss, Stack 02 Stepped 10fps Posterize + Omino Squares Halftone Matrix, Stack 03 Cool Blue-Moonlight BCC Day-for-Night + Shallow DoF + Deep Glow 2, Stack 04 Smooth Satin Chrome + Floating 3D Glossy CC Mr. Mercury Droplets + Chromatic Split, and Stack 05 Golden HydroChrome + Tapered Branching Plasma Lightning Climax. DO NOT use for pure black-void lyric typography without character/footage plates (use ae-volumetric-3d-kinetic-text-fx).
---

# AE Effect Stacks & 3D Balloon Editorial HUD (`ae-effect-stacks-hud-vfx`)

Production-verified After Effects compositing showcase & editorial UI system reverse-engineered from `17.mp4` (`23.93s`, `18` shots, `103.4 BPM` C major, `42.6 cuts/min`, by `yuhhta`) and built in **60fps Full HD `1920×1080` Remotion + SVG shaders** (`AeEffectStacksModules.tsx`).

## 1. When to Use This Skill (Decision Matrix)

| Scenario | Use `ae-effect-stacks-hud-vfx`? | Why / Better Alternative |
|---|---|---|
| **5-Layer Product / Protocol / Tech Architecture Showcase over Characters** | **YES — Primary Choice** | Each `LAYER N°01..05` pairs 3–5 concise color-coded white HUD pills with a completely different dramatic visual shader look over your heroes. |
| **Playful-Meets-Hardcore Anime / Chibi Squad Power-Up Edit** | **YES — Primary Choice** | Starts friendly with 3D Glossy Inflated Pastel-Neon Balloon letters & crisp editorial card, then drops hard into 5 punchy trap/phonk shader cuts. |
| **VFX Breakdown / "How This Look Is Built" Reel** | **YES — Primary Choice** | Authentic `yuhhta` editorial stack inspector HUD (`+ LAYER N°01` + color-coded left-accent white bars sliding in staggered spring). |
| **Pure Black-Void Brand/Lyric Kinetic Text Only** | **NO** | Use `ae-volumetric-3d-kinetic-text-fx` (or combine both in a 20s hybrid showcase!). |
| **Continuous Paper Collage / Zine Hip-Hop Edit** | **NO** | Use `amber-punk-scrapbook-hiphop-fx` or `crimson-gothic-zine-lyric-fx`. |

## 2. Intro Typography & Open-Sky Layout Grammar (`Balloon3dIntroStage`)

- **3D Glossy Inflated Jelly/Balloon Wave Letters**: SVG per-character radial gradient (`#FFFFFF` specular → pastel top → rich mid → deep extruded dark stroke underside `strokeWidth: 16` + upper-left glossy specular highlight ellipse + plump rounded 3D pill hyphen), bouncing in staggered spring + sinusoidal wave (`Math.sin(f * 0.14 - idx * 0.65) * 16`).
- **Zero-Occlusion Open-Sky Framing (HARD RULE)**: Place left hero at `left: 16.5%` and right hero at `left: 83.5%`, center the floating square badge (`Opt` / `Ae`) + crisp white editorial info card (`borderLeft: 10px solid #F43F5E`) cleanly in the **open middle sky (`left: 50%, top: 162`)**, and place all 4 spinning colored `+` crosshair reticle icons strictly in open sky corners (`0%` overlap with any hero face or balloon letter!).

## 3. The 5 Signature After Effects Visual Stacks (`AeEffectStackShowcase`)

Every stack pairs a top-left **rotating colored `+` crosshair + `LAYER N°01..05` + staggered color-coded white pills** (cleanly inside left 34% safe zone) with a distinct visual shader over the hero(es) framed cleanly on the right 60% (`bottom: 42–84`, zero cut-off boots!):

| Stack | Original `17.mp4` AE Plugins | Real-Time 60fps Code / Shader Recipe | Best Visual Role |
|---|---|---|---|
| **Stack N°01** | `Motion Mosh`, `Levels`, `Blur`, `Glitchify`, `Color Emboss` | Directional horizontal `scaleX(1.45–1.72)` fiery datamosh streak echoes + SVG `feConvolveMatrix` Color Emboss (`-3 -2 0 / -2 2.2 2 / 0 2 3`) | High-energy fiery opener / Core engine layer |
| **Stack N°02** | `Posterize Time`, `Exposure`, `Omino Diffusion`, `Omino Squares`, `Omino Test` | True stepped **10fps** cadence (`Math.floor(f/6)*6`) + lifted-gamma B&W posterize + crisp `12×12` SVG square dot-matrix halftone overlay + diagonal black glitch slice wipe (MUST use full-body cutout, zero flat thigh crops!) | Graphic manga / Speed & precision layer |
| **Stack N°03** | `Tao`, `BCC Depth Map ML`, `BCC Day for Night`, `BCC Depth of Field`, `Deep Glow 2` | Cool nocturnal blue-moonlight LUT applied **directly onto the hero** (`sepia(48%) hue-rotate(176deg) saturate(2.15) brightness(0.86)`) + blurred rear DoF silhouette + additive `screen` Deep Glow bloom + falling bokeh | Moody prestige / Trust & TVB milestone layer |
| **Stack N°04** | `Pixel Galactic`, `S_DistortChroma`, `BCC Linear Luma Key`, `CC Mr. Mercury` | Smooth satin metallic silver-chrome shading (NEVER harsh 1-bit threshold!) + subtle cyan chromatic rim split + **3D glossy radial-gradient floating liquid-mercury droplets** safely outside body silhouette | Futuristic mesh / Routing / Liquid-metal layer |
| **Stack N°05** | `Levels`, `Deep Glow 2`, `HydroChrome` | Non-overlapping 4-Squad lineup (`left: 38/54/70/87%`, `height: 500–540`, `bottom: 84`) with golden-warm HydroChrome specular rim bloom + **tapered variable-width branching plasma lightning bolts** (`#FACC15` outer glow + `4.2px → 1.8px` white-hot forks) + golden sparks | Climax finale / Full-squad power-up |

## 4. Character & Zero-Defect Quality Rules

- **Ideal Cast**: **4–5 Characters** (1 distinct hero soloing each of Stacks 01–04, then uniting all 4 in Stack 05 Climax; 2 heroes flanking the Balloon Intro).
- **Zero-Defect Checks**: Verify `0%` HUD overlap over hero faces, `0%` clipped boots at `y=1080`, `0%` floating mid-thigh crops in Stack 02, `0%` harsh 1-bit crushed heads in Stack 04, and `0%` meta/production text (use real brand/protocol stack labels unless making an explicit VFX tutorial!).
- Full reference implementation & timings live in [stacks-bible.md](references/stacks-bible.md).
