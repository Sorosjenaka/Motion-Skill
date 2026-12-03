# Forensic & Production Reference — `ae-effect-stacks-hud-vfx` (`17.mp4`)

- **Forensic Source (`rea-video` merged)**: `17.mp4` (`768×576`, `4:3`, `30.0 fps`, `23.93s`, `18 shots`, `103.4 BPM` C major, `42.6 cuts/min`, `Verdict: 55% code/AE render + 45% anime footage`, `Confidence: 0.58`).
- **Forensic Report**: `D:\Video Experiment\rea_video_17_mp4\report.html` & `VIDEO.md`
- **Production Reference Code (60fps HD)**:
  - `D:\Video Experiment\shortform-9x16-studio\src\components\ae_text\AeEffectStacksModules.tsx`
  - `D:\Video Experiment\shortform-9x16-studio\src\compositions\OptimumKineticTextMastery16x9.tsx`

## 1. Original `17.mp4` 5-Stack Timing & Plugin Inventory (`yuhhta`)
- **Intro (`0.00–3.00s`)**: `my effect stacks / 5 stacks • 23 effects / 01—05 / yuhhta` + 3D glossy balloon `effect-stacks` + `Ae` badge + rotating `+` icons.
- **Stack N°01 (`3.00–7.50s`)**: `Motion Mosh`, `Levels`, `Blur`, `Glitchify`, `Color Emboss`.
- **Stack N°02 (`7.50–12.40s`)**: `Posterize Time`, `Exposure`, `Omino Diffusion`, `Omino Squares`, `Omino Test`.
- **Stack N°03 (`12.40–17.07s`)**: `Tao`, `BCC Depth Map ML`, `BCC Day for Night`, `BCC Depth of Field`, `Deep Glow 2`.
- **Stack N°04 (`17.07–19.27s`)**: `Pixel Galactic`, `S_DistortChroma`, `BCC Linear Luma Key`, `CC Mr. Mercury`, `BCC Linear Luma Key 2`.
- **Stack N°05 (`19.27–21.47s`)**: `Levels`, `Deep Glow 2`, `HydroChrome`.
- **Outro (`21.47–23.93s`)**: Clean black audio decay fade.

## 2. Production Anti-Defect Fixes Baked into `AeEffectStacksModules.tsx`
1. **Intro Open-Sky Card Placement**: Never place the white editorial card at `left: 1055` when a right-side character stands at `74%` (it covers their face!). Place left hero at `16.5%`, right hero at `83.5%`, and center the `Opt/Ae + Card` cluster at `left: 50%, top: 162`.
2. **Stack 02 Full-Body Cutout Requirement**: Never use a waist/thigh-cropped portrait in Stack 02 (`Omino Squares`) — use a full-body silhouette (`flashSprint`) with lifted brightness (`brightness(1.34) contrast(2.05)`) so hood folds remain crisp under the halftone grid.
3. **Stack 03 True Subject Grading**: Always apply the cool blue-moonlight `sepia(48%) hue-rotate(176deg) saturate(2.15) brightness(0.86)` filter directly onto the character cutout (not just the background!) + `bottom: 72, height: 810` so boots never clip `y=1080`.
4. **Stack 04 Smooth Chrome + Safe-Zone Mercury Drops**: Preserve head/coat curvature with smooth metallic grayscale (`contrast(1.28) brightness(1.08)`), avoid heavy magenta shift on black boots, and position all 3D glossy liquid-mercury droplets cleanly outside the hero silhouette (`cx: 790..830` left and `1470..1560` right).
5. **Stack 05 Unobstructed 4-Squad & Tapered Plasma Lightning**: Space all 4 heroes cleanly (`38%, 54%, 70%, 87%`, `height: 500–540`, `bottom: 84`) and render multi-layered SVG lightning (`strokeWidth: 12` golden glow + `4.2px` white core + `2.2px` fine forked branches under `<feGaussianBlur>`).
