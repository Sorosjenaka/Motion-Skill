# Motion, Lighting, Tilt-Shift & Storytold Craft Recipes

## 1. Camera Rig & Seamless Pan Mechanics (`30fps` CFR)
- **Effective View Angle**: Virtual camera pitched downward **`30°–35°`** toward the horizontal `XZ` tabletop plane.
- **Horizontal Glide Spacing**: Each biome occupies roughly `1.45×` viewport width along `worldX`. Rather than linear constant sliding, use **exponential-out whip-pans**:
  - Duration: `18–22 frames` (`0.60–0.73s` @ `30fps`)
  - Easing: `cubic-bezier(0.22, 1.0, 0.36, 1.0)` or symmetric `easeInOutQuint` so torn-paper borders zip cleanly across screen without motion sickness, followed by a subtle ambient micro-drift (`~0.8–1.5 px/frame` or `±0.4%` gentle push-in) during holds to pass `frozen_runs: []`.

## 2. 90° Pop-Up Cardboard Hinge Formula
For every cardboard headline, wooden-peg board, badge pill, or central logo easel:
```ts
// Remotion / CSS 3D plane anchored strictly at bottom edge:
// transformOrigin: '50% 100%' (bottom hinge where pegs meet terrain!)
// At rest flat on paper: rotateX(-88deg), upright: rotateX(0deg)
const popSpring = spring({
  frame: localFrame,
  fps: 30,
  config: { damping: 11, stiffness: 190, mass: 0.75 },
});
// Maps 0 -> 1 with gentle physical cardboard bounce overshoot:
const rotXDeg = -88 * (1 - popSpring);
// Dynamic shadow grows & softens as card stands upright:
const shadowScaleY = Math.max(0.15, Math.sin((90 + rotXDeg) * Math.PI / 180));
```

## 3. Dual-Cadence Stepped Standee Wobble
Keep camera movement smooth (`30fps`) while quantizing character standee clock `steppedFrame = Math.floor(frame / 3) * 3` (`10fps` stop-motion feel):
```ts
const stepT = Math.floor(frame / 3) / 10; // updates every 3 frames @ 30fps
const tiltDeg = Math.sin(stepT * 2 * Math.PI * 1.25 + seed) * 6.5; // +/- 6.5 deg rock
const hopPx = Math.max(0, Math.sin(stepT * 2 * Math.PI * 1.25 + seed)) * 8;
```

## 4. Tilt-Shift Depth of Field + Torn-Paper Seam Mask (Remotion / Python / EffectCraft)
- **Optical Tilt-Shift**: Composite a vertically graded blur pass (`top 0..24%` and `bottom 76..100%` smoothly ramping `sigma = 0 -> 6.5px`), leaving the center band (`30..70%`) 100% tack-sharp.
- **Torn-Paper Biome Seam (`VectorCraft` / Python SVG polygon)**: Generate random fractal walk deckle edge (`step = 6px`, perpendicular jitter `±10px`) stroked with a ragged `3px` torn fiber rim (`#F6EFE0`) plus a soft dark drop shadow (`offsetX: +4px, blur: 6px, alpha: 0.22`) cast onto the adjacent paper sheet.

## 5. Multi-Craft CLI Asset Pipeline (CPU-Safe Windows)
1. **Textures (`texturecraft-cli.exe`)**:
   - Build seamless tileable craft maps (`1024×1024`): ruled notebook paper, grid paper, warm kraft grain, grassy pond bank, water ripple paper, wood peg grain (`texturecraft-cli.exe run ...` / `batch`).
2. **Die-Cut Plaques & Vectors (`vectorcraft-cli.exe`)**:
   - Export crisp transparent PNG/SVG layers for wooden-peg boards, scorecards, equipment cards, cast markers, and post-edit titles so generated illustrations stay `0%` garbled text.
3. **Audio & Foley (`soundcraft-cli.exe` + `ffmpeg -threads 4`)**:
   - Upbeat acoustic/perkusi bed (`48 kHz Stereo`) normalized to **`-14 LUFS`, `True Peak <= -1.5 dBTP`**, synced with wooden hinge *pop-clack* SFX whose amplitude peak lands directly on `popSpring` apex (`t + ~0.18s`).
4. **Export (`filmcraft-cli.exe` / Remotion)**:
   - Remotion `Config.setConcurrency(2)` (`30fps` CFR, `libx264`, `crf 16`, `yuv420p`, `+faststart`) or FilmCraft `--gpu-rendering off`.
