# V2 Style & Motion Primitives (`cinematic-ui-journal-amv-fx`)

Battle-tested React / Remotion / CSS 3D / SVG recipes from `OptimumCinematicUIJournal4Squad16x9` V2 (`1920x1080`, `30fps`, `876 frames`, `--concurrency=2` CPU-safe headless rendering on Windows).

---

## 1. Global SVG Filter Defs (`DirectionalBlurSvgDefs`)

Mount **once** at the root of the composition with globally unique `id`s so parallel/layered renders never conflict:

```tsx
<svg width="0" height="0" style={{ position: 'absolute', width: 0, height: 0, pointerEvents: 'none' }} aria-hidden="true">
  <defs>
    <filter id="cin-blur-x-heavy" x="-25%" y="-10%" width="150%" height="120%"><feGaussianBlur stdDeviation="32 0.5" /></filter>
    <filter id="cin-blur-x-med"   x="-20%" y="-10%" width="140%" height="120%"><feGaussianBlur stdDeviation="15 0.5" /></filter>
    <filter id="cin-blur-y-heavy" x="-10%" y="-25%" width="120%" height="150%"><feGaussianBlur stdDeviation="0.5 22" /></filter>
    <filter id="cin-red-electric" x="-30%" y="-30%" width="160%" height="160%">
      <feGaussianBlur in="SourceGraphic" stdDeviation="6.5" result="bloom" />
      <feGaussianBlur in="SourceGraphic" stdDeviation="2.0" result="tight" />
      <feMerge><feMergeNode in="bloom" /><feMergeNode in="tight" /><feMergeNode in="SourceGraphic" /></feMerge>
    </filter>
    <filter id="cin-neon-cyan" x="-35%" y="-35%" width="170%" height="170%">
      <feGaussianBlur in="SourceGraphic" stdDeviation="7" result="outer" />
      <feGaussianBlur in="SourceGraphic" stdDeviation="2.5" result="mid" />
      <feMerge><feMergeNode in="outer" /><feMergeNode in="mid" /><feMergeNode in="SourceGraphic" /></feMerge>
    </filter>
    <filter id="cin-spray-grunge" x="-15%" y="-15%" width="130%" height="130%">
      <feTurbulence type="fractalNoise" baseFrequency="0.065" numOctaves="3" seed="17" result="noise" />
      <feDisplacementMap in="SourceGraphic" in2="noise" scale="9" xChannelSelector="R" yChannelSelector="G" />
    </filter>
    <filter id="cin-film-grain">
      <feTurbulence type="fractalNoise" baseFrequency="0.72" numOctaves="2" stitchTiles="stitch" />
      <feColorMatrix type="saturate" values="0" />
    </filter>
  </defs>
</svg>
```

---

## 2. Genuine Brand Loop, Parametric Laser Comet & Spray Stencil

- **Never substitute a crossed infinity symbol (`∞`)** for a brand with an open pinched loop (like Optimum).
- Use **8 C1-continuous cubic Bezier segments** forming a pinched peanut closed loop (`viewBox="0 0 220 120"`), build an arc-length LUT (`20` samples per segment) at module load, and evaluate `(x, y, angleDeg)` directly at `progress`:
  - **`variant="neon"` (`Act 1`)**: Render outer `#38BDF8` bloom stroke (`strokeWidth + 6`), inner `#F0F9FF` core (`strokeWidth`), and place a multi-halo cyan-white spark + motion-aligned ellipse tail at the exact moving stroke tip while `progress < 0.995`. Burst 26 micro sparks outward once completed (`f32..62`).
  - **`variant="spray"` (`Acts 2 & 8`)**: Wrap in `filter="url(#cin-spray-grunge)"` with overspray halo (`opacity: 0.22`), dense stencil (`opacity: 0.9`), and 5 staggered vertical drips (`mixBlendMode: 'multiply'`).

---

## 3. Act 2 Seamless Corridor Spotlight, Whip-Pan Pillar & Pullback

1. **Zero Rectangular Box Seams**: Always stretch the corridor ceiling spotlight across `inset: 0`:
   ```tsx
   background: 'radial-gradient(ellipse 36% 74% at 68% 12%, rgba(224,242,254,0.36) 0%, rgba(186,230,253,0.12) 48%, transparent 82%)'
   ```
   Never give a radial gradient cone a narrow `width: 660` container on dark walls or its horizontal boundary clips visibly.
2. **Physical Whip-Pan Pillar (`f54..73`)**: Slide the Corridor (`0 -> -1920`) and Sunlit Studio (`+1920 -> 0`) inside a wrapper that activates `url(#cin-blur-x-heavy)` when `Math.sin(whipP * Math.PI) > 0.45`, while a `310px` dark vertical doorway pillar (`boxShadow: '±35px 0 65px rgba(0,0,0,0.95)'`) sweeps right to left across the seam.
3. **Sunlit Window God-Rays & Act 2->3 Pullback**: Layer 4 wide blurred amber beam divs rotated `-36deg` + `FloatingDustParticles`, then scale the entire guitar viewport down (`1.0 -> 0.44`) with `borderRadius: 0 -> 26px` during `f120..137` so it lands inside Act 3's center floating frame seamlessly!

---

## 4. Act 3 Anti-Freeze Gallery & Electric White-Core Strings

- Keep `rotY` (`-5.2deg -> +4.2deg`), sinusoidal camera pan (`Math.sin(f * 0.045) * 18`), card vertical bobbing, and a live bottom horizontal progress bar animating continuously from `f0..128` (`frozen_runs` threshold guard), followed by a `blur(0 -> 14px)` zoom push at `f122..141`.
- For **crackling red strings**, stack TWO identical curved quadratic `<path>` traces per string:
  - Bottom bloom stroke: `stroke="#EF4444" strokeWidth="4.2" filter="url(#cin-red-electric)"`
  - Inner electric core: `stroke="#FEE2E2" strokeWidth="1.4"`
- Add a **4th bottom-left depth-blurred metric card** (`filter: blur(1.4px)`, `opacity: 0.78`) showcasing real ecosystem traction without recycling any character asset.

---

## 5. Act 5 — 3D Metallic-Chassis Holographic OLED Glass Tablet & CRT Spikes

Upgrade flat profile UI cards into a tactile 3D flagship hardware render:

1. **Hardware Chassis & Lighting**:
   - Outer bevel (`padding: 15`, `borderRadius: 46`): `background: linear-gradient(135deg, #475569 0%, #0F172A 38%, #1E293B 68%, #64748B 100%)`, outer ambient cyan glow + inner metallic rim (`inset 0 0 0 2px rgba(255,255,255,0.24)`), plus two anodized side volume buttons (`right: -6`) and a top-center camera sensor dot.
   - Rotating `24deg` diagonal white specular reflection sweep sliding across the top glass layer (`glarePos: -420 -> 1250`).
2. **Fluid 3D Orbit + True Rack Focus**:
   - Interpolate `rackBlur` `[0, 14, 38, 46] -> [11, 0, 0, 12]` alongside continuous `rotateX (28 -> 12 -> 5deg)`, `rotateY (-24 -> -6 -> +14deg)`, and `rotateZ (-10 -> -2 -> +3deg)` over out-of-focus `BokehOrbsField`.
3. **Illuminated 3×3 OLED Grid + Glowing SVG Pill Dock**:
   - Mix 4 **unique** character tiles with an animated SVG latency curve, a glowing cobalt brand wordmark + verified first-seen tile, a warm burnt-amber Founders & Accolades card, and latency/MEV tiles.
   - Bottom dock: frosted white pill (`borderRadius: 999`) containing crisp inline SVG icons + centered glowing `OptimumTrueMark` active pill.
4. **CRT Fire-Smoke + 8 Crimson Radial Energy Spikes (`f39..60`)**:
   - Around monochrome Hero C (`soros_cool_lean`), emit 8 rotated gradient beams (`angles = [-145, -115, -72, -32, 22, 58, 118, 152]`) radiating outward over dual amber/orange radial smoke plumes + yellow tilted target square with orange corner node + 3D CRT monitor (`OptimumTrueMark` + CSS `repeating-linear-gradient` scanlines).

---

## 6. Act 6, 7 & 8 Collision-Free Placement & Climax Transitions

- **Act 6 Sketchbook Safety Zones**: Keep left-sheet handwritten notes strictly above `top < 420` (clear of Hero A's head) OR beside the mid-torso (`left >= 500, top ~ 370..480`); NEVER place text at `bottom: 24, left: 40` where left Hero's sneakers stand, and verify moth SVG wings sit vertically stacked with antennae so silhouettes never look like horizontal figure-8 loops.
- **Act 7 3D Glass iMessage & Climax Keyboard (`f0..126`)**:
  - Fade `07:21` lock-screen clock completely out by `f28`; dock `10` glossy app icons bottom-left; orbit translucent iMessage window (`rotateY: +14deg -> -9deg -> 0`, flanked by slightly blurred telemetry cards).
  - Highlight middle row target phrase (`F A C E  I T  A L L`) left-to-right in burnt amber (`#EA580C -> #9A3412`), then launch the entire container upward (`translateY(0 -> -560)`) under `url(#cin-blur-y-heavy)` vertical motion blur while corner keycaps carry into Act 8!
- **Act 8 Concrete Shadows & Collision-Free Finale (`f0..194`)**:
  - Animate dark tree-trunk/branch shadows (`Math.sin(f * 0.05) * 16`, `blur(9-11px)`) sweeping continuously across BOTH `Together` (`f0..46`) AND the giant distressed dripping spray logo (`f46..77`, `mixBlendMode: 'multiply'`).
  - **Zero-Overlap Dip Rule**: Complete `wallFadeOut` down to `0` by `f77`, and ONLY start `outroEnter` (closing duet characters + `thank you :)`) at `f78+` so concrete typography never overlaps closing portraits during the fade!
