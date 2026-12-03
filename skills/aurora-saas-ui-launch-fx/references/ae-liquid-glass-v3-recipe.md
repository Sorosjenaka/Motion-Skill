# After-Effects 60fps Liquid-Glass V3 Recipe (`OptimumAuroraSaas4Squad16x9`)

Verified production parameters (`1920×1080 @ 60fps`, `1,290 frames`, `21.500s`, `SHA256: 1B51D07CF9256847B50668B2E2F89CF6A3E9A0E41E43D11D5BA096B4A2AD46E3`, `frozen_runs: []`):

1. **5-Layer `LiquidGlassPanel`**:
   - Real `backdropFilter: blur(34–38px) saturate(210–215%) brightness(1.06–1.12)`
   - Top optical convex dome gloss (`height: 46%`, vertical translucent white gradient)
   - Dual prismatic Fresnel border (`maskComposite: exclude`, `#66ECFF → #FFFFFF → #FF4D8D → #8E6CFF`)
   - Animated diagonal specular light sweep (`skewX(-22deg)` ribbon translating smoothly per frame)
   - Colored caustic under-glow + crisp `inset` bevel shadows
2. **Act 2 Hero Logo Reveal (No Square Box)**:
   - Raw floating 3D brand emblem over volumetric top/bottom aurora curtains + horizontal anamorphic cyan-white-coral flare beam + RGB chromatic motion ghost during left glide.
   - 3-stage per-letter wordmark: (a) hollow glowing glass-chrome outline (`rotateY(48deg -> 0)`, `blur(14px -> 0)`), (b) continuous word-spanning gradient (`backgroundSize: '740px 100'`, `backgroundPosition: -idx * 102`, `lineHeight: 1.22` to preserve descenders like `p`), (c) true AE `CC Light Sweep` clipped strictly inside glyphs via `WebkitBackgroundClip: text`.
3. **Locked-Space Camera & Click Rig**:
   - Wrap every act in `useIosCamera` (`easeInOutQuint` / `easeOutExpo` / `easeOutBack`, 3D `rx/ry/rz` banking, continuous gimbal float).
   - Mount `AuroraCursor` and expanding prismatic `ClickShockwave` rings INSIDE the camera-transformed container so clicks land 100% dead-center at any zoom/tilt.
