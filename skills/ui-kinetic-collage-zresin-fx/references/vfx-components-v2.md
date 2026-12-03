# Proven V2 Remotion TSX Drop-In Recipes

## 1. `TactileSurfaceOverlay` (TextureCraft 12fps Stepped PBR Relief)
```tsx
export const TactileSurfaceOverlay: React.FC<{
  theme: 'paper' | 'cobalt' | 'obsidian';
  frame: number;
  strength?: number;
}> = ({ theme, frame, strength = 0.24 }) => {
  const step = Math.floor(frame / 2.5);
  const ox = ((step * 37) % 140) - 70;
  const oy = ((step * 53) % 100) - 50;

  if (theme === 'paper') {
    return (
      <AbsoluteFill style={{ pointerEvents: 'none', overflow: 'hidden' }}>
        <Img
          src={staticFile('assets/textures/tex_paper_albedo.png')}
          style={{
            width: '118%', height: '118%', objectFit: 'cover',
            opacity: strength * 1.45, mixBlendMode: 'multiply',
            transform: `translate(${(ox * 0.2).toFixed(1)}px, ${(oy * 0.2).toFixed(1)}px)`,
          }}
        />
        <Img
          src={staticFile('assets/textures/tex_sign_worn_roughness.png')}
          style={{ position: 'absolute', inset: 0, width: '100%', height: '100%', objectFit: 'cover', opacity: strength * 0.35, mixBlendMode: 'soft-light' }}
        />
      </AbsoluteFill>
    );
  }
  if (theme === 'cobalt') {
    return (
      <AbsoluteFill style={{ pointerEvents: 'none', overflow: 'hidden' }}>
        <Img
          src={staticFile('assets/textures/tex_cobalt_roughness.png')}
          style={{
            width: '118%', height: '118%', objectFit: 'cover',
            opacity: strength * 1.15, mixBlendMode: 'soft-light',
            transform: `translate(${(ox * 0.22).toFixed(1)}px, ${(oy * 0.22).toFixed(1)}px)`,
          }}
        />
        <Img
          src={staticFile('assets/textures/tex_sign_worn_roughness.png')}
          style={{ position: 'absolute', inset: 0, width: '100%', height: '100%', objectFit: 'cover', opacity: strength * 0.42, mixBlendMode: 'overlay' }}
        />
      </AbsoluteFill>
    );
  }
  return (
    <AbsoluteFill style={{ pointerEvents: 'none', overflow: 'hidden' }}>
      <Img
        src={staticFile('assets/textures/tex_obsidian_albedo.png')}
        style={{
          width: '114%', height: '114%', objectFit: 'cover',
          opacity: strength * 0.9, mixBlendMode: 'screen',
          transform: `translate(${(ox * 0.14).toFixed(1)}px, ${(oy * 0.14).toFixed(1)}px)`,
        }}
      />
      <Img
        src={staticFile('assets/textures/tex_obsidian_roughness.png')}
        style={{ position: 'absolute', inset: 0, width: '100%', height: '100%', objectFit: 'cover', opacity: strength * 0.45, mixBlendMode: 'soft-light' }}
      />
    </AbsoluteFill>
  );
};
```

## 2. Clipped 45° Diagonal 3D Corner Page-Peel (Zero Square Shadow Box)
```tsx
{peelCurl > 0.02 ? (
  <div style={{ position: 'absolute', right: 0, top: 0, width: Math.round(270 * peelCurl), height: Math.round(270 * peelCurl), pointerEvents: 'none' }}>
    <div style={{ position: 'absolute', inset: 0, backgroundColor: '#05070E', clipPath: 'polygon(0 0, 100% 0, 100% 100%)' }} />
    <div style={{ position: 'absolute', inset: 0, filter: 'drop-shadow(-12px 14px 16px rgba(0,0,0,0.48))' }}>
      <div
        style={{
          width: '100%', height: '100%',
          background: 'linear-gradient(225deg, #FFFFFF 0%, #E2E8F0 46%, #94A3B8 100%)',
          clipPath: 'polygon(0 0, 100% 100%, 0 100%)',
          borderBottomLeftRadius: 10,
        }}
      />
    </div>
  </div>
) : null}
```

## 3. Beat 11 Caution Slam Typography Bracket Clearance
```tsx
<div
  style={{
    display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'space-between',
    height: 830, fontFamily: ZRESIN_FONTS.display, fontSize: 205, lineHeight: 0.85,
    color: isStrobe ? '#FFFFFF' : ZRESIN_COLORS.cobalt, textAlign: 'center', letterSpacing: '-0.03em',
    transform: `scale(${bgZoom.toFixed(4)})`,
  }}
>
  <div>ZERO MISSED</div>
  <div>SLOTS</div>
</div>
```

## 4. Beat 12 Alpha-Masked Metallic Logo Sheen (Zero Box Cutoff)
```tsx
<div style={{ position: 'relative', width: 660 }}>
  <Img src={staticFile('assets/logo_dark.png')} style={{ width: 660, height: 'auto', objectFit: 'contain', display: 'block' }} />
  <div
    style={{
      position: 'absolute', inset: 0, overflow: 'hidden', pointerEvents: 'none',
      WebkitMaskImage: `url(${staticFile('assets/logo_dark.png')})`,
      maskImage: `url(${staticFile('assets/logo_dark.png')})`,
      WebkitMaskSize: 'contain', maskSize: 'contain',
      WebkitMaskRepeat: 'no-repeat', maskRepeat: 'no-repeat',
      WebkitMaskPosition: 'center', maskPosition: 'center',
    }}
  >
    <div
      style={{
        position: 'absolute', top: -60, bottom: -60, left: sheenX, width: 170, transform: 'rotate(24deg)',
        background: 'linear-gradient(90deg, rgba(56,189,248,0) 0%, rgba(125,211,252,0.88) 45%, rgba(255,255,255,0.95) 50%, rgba(125,211,252,0.88) 55%, rgba(56,189,248,0) 100%)',
      }}
    />
  </div>
</div>
```
