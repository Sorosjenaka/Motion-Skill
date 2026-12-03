import React from 'react';
import { interpolate, spring, useCurrentFrame, useVideoConfig } from 'remotion';

export type EaseName =
  | 'linear'
  | 'easeSmooth'
  | 'easeOutExpo'
  | 'easeInExpo'
  | 'easeInOutQuint'
  | 'easeInOutQuart'
  | 'easeOutBack';

const clamp01 = (t: number) => Math.max(0, Math.min(1, t));

export const applyEase = (t: number, ease: EaseName = 'easeInOutQuart'): number => {
  const x = clamp01(t);
  switch (ease) {
    case 'linear':
      return x;
    case 'easeSmooth':
      return x * x * (3 - 2 * x);
    case 'easeOutExpo':
      return x === 1 ? 1 : 1 - Math.pow(2, -10 * x);
    case 'easeInExpo':
      return x === 0 ? 0 : Math.pow(2, 10 * x - 10);
    case 'easeInOutQuint':
      return x < 0.5 ? 16 * x * x * x * x * x : 1 - Math.pow(-2 * x + 2, 5) / 2;
    case 'easeInOutQuart':
      return x < 0.5 ? 8 * x * x * x * x : 1 - Math.pow(-2 * x + 2, 4) / 2;
    case 'easeOutBack': {
      const c1 = 1.70158;
      const c3 = c1 + 1;
      return 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2);
    }
  }
};

export interface CamKeyframe {
  f: number;
  x?: number;
  y?: number;
  zoom?: number;
  rz?: number;
  rx?: number;
  ry?: number;
  ease?: EaseName;
}

interface ResolvedCam {
  x: number;
  y: number;
  zoom: number;
  rz: number;
  rx: number;
  ry: number;
}

const sampleKeyframes = (keyframes: readonly CamKeyframe[], frame: number): ResolvedCam => {
  if (keyframes.length === 0) {
    return { x: 0, y: 0, zoom: 1, rz: 0, rx: 0, ry: 0 };
  }
  const first = keyframes[0];
  if (frame <= first.f) {
    return {
      x: first.x ?? 0,
      y: first.y ?? 0,
      zoom: first.zoom ?? 1,
      rz: first.rz ?? 0,
      rx: first.rx ?? 0,
      ry: first.ry ?? 0,
    };
  }
  const last = keyframes[keyframes.length - 1];
  if (frame >= last.f) {
    return {
      x: last.x ?? 0,
      y: last.y ?? 0,
      zoom: last.zoom ?? 1,
      rz: last.rz ?? 0,
      rx: last.rx ?? 0,
      ry: last.ry ?? 0,
    };
  }
  for (let i = 0; i < keyframes.length - 1; i++) {
    const a = keyframes[i];
    const b = keyframes[i + 1];
    if (frame >= a.f && frame <= b.f) {
      const span = Math.max(0.0001, b.f - a.f);
      const u = applyEase((frame - a.f) / span, b.ease ?? 'easeInOutQuart');
      const lerp = (va: number | undefined, vb: number | undefined, def: number) =>
        (va ?? def) + ((vb ?? def) - (va ?? def)) * u;
      return {
        x: lerp(a.x, b.x, 0),
        y: lerp(a.y, b.y, 0),
        zoom: lerp(a.zoom, b.zoom, 1),
        rz: lerp(a.rz, b.rz, 0),
        rx: lerp(a.rx, b.rx, 0),
        ry: lerp(a.ry, b.ry, 0),
      };
    }
  }
  return { x: 0, y: 0, zoom: 1, rz: 0, rx: 0, ry: 0 };
};

export const useIosCamera = (
  keyframes: readonly CamKeyframe[],
  options?: { breathAmp?: number; autoBlur?: boolean; rotBreathAmp?: number; frameOverride?: number },
) => {
  const rawFrame = useCurrentFrame();
  const f = options?.frameOverride ?? rawFrame;
  const breathAmp = options?.breathAmp ?? 3.2;
  const rotBreathAmp = options?.rotBreathAmp ?? 0.35;
  const autoBlur = options?.autoBlur ?? true;

  const cur = sampleKeyframes(keyframes, f);
  const prev = sampleKeyframes(keyframes, Math.max(0, f - 1));

  // Continuous multi-frequency gimbal float so zero holds appear frozen
  const floatX = Math.sin(f * 0.085) * breathAmp + Math.cos(f * 0.145) * (breathAmp * 0.35);
  const floatY = Math.cos(f * 0.072) * (breathAmp * 0.85) + Math.sin(f * 0.125) * (breathAmp * 0.3);
  const floatRz = Math.sin(f * 0.068) * rotBreathAmp;

  const vx = (cur.x - prev.x) * cur.zoom;
  const vy = (cur.y - prev.y) * cur.zoom;
  const vZoom = Math.abs(cur.zoom - prev.zoom);
  const speed = Math.hypot(vx, vy) + vZoom * 90;

  let motionBlurFilter: string | undefined;
  if (autoBlur) {
    if (Math.abs(vx) > 95 || (vZoom > 0.45 && Math.abs(vx) > 45)) {
      motionBlurFilter = 'url(#cin-blur-x-heavy)';
    } else if (Math.abs(vx) > 60) {
      motionBlurFilter = 'url(#cin-blur-x-med)';
    } else if (Math.abs(vy) > 85 && Math.abs(vy) > Math.abs(vx) * 1.3) {
      motionBlurFilter = 'url(#cin-blur-y-heavy)';
    }
  }

  const finalX = cur.x + floatX;
  const finalY = cur.y + floatY;
  const finalRz = cur.rz + floatRz;

  // CSS right-to-left: translate moves target to origin BEFORE rotation & scale lock on it!
  const cameraTransform = `perspective(1600px) scale(${cur.zoom.toFixed(4)}) rotateZ(${finalRz.toFixed(2)}deg) rotateX(${cur.rx.toFixed(2)}deg) rotateY(${cur.ry.toFixed(2)}deg) translate3d(${finalX.toFixed(1)}px, ${finalY.toFixed(1)}px, 0px)`;

  const chromaShiftPx = speed > 55 ? Math.min(8, (speed - 55) * 0.09) : 0;

  return {
    cur,
    speed,
    vx,
    vy,
    motionBlurFilter,
    chromaShiftPx,
    cameraTransform,
    cameraStyle: {
      transformOrigin: '50% 50%',
      transform: cameraTransform,
      filter: motionBlurFilter,
      willChange: 'transform',
    } as React.CSSProperties,
  };
};

export type KineticTextMode = 'flyUpElastic' | 'typePopFlexible' | 'slamStretch' | 'wordWave';

export const FlyingKineticText: React.FC<{
  text: string;
  startFrame?: number;
  frameOverride?: number;
  mode?: KineticTextMode;
  staggerFrames?: number;
  floatAmp?: number;
  style?: React.CSSProperties;
  accentColor?: string;
}> = ({
  text,
  startFrame = 0,
  frameOverride,
  mode = 'flyUpElastic',
  staggerFrames = 1.6,
  floatAmp = 2.0,
  style,
  accentColor,
}) => {
  const rawFrame = useCurrentFrame();
  const f = frameOverride ?? rawFrame;
  const { fps } = useVideoConfig();

  if (mode === 'wordWave') {
    const words = text.split(' ');
    return (
      <span style={{ display: 'inline-flex', flexWrap: 'wrap', gap: '0.26em', alignItems: 'baseline', ...style }}>
        {words.map((word, wIdx) => {
          const trigger = startFrame + wIdx * Math.max(2, staggerFrames * 2.2);
          const local = Math.max(0, f - trigger);
          const sp = spring({ frame: local, fps, config: { damping: 10, stiffness: 250, mass: 0.65 } });
          const visible = f >= trigger - 1;
          const yOff = visible ? interpolate(sp, [0, 1], [46, 0]) + Math.sin(f * 0.14 + wIdx * 1.1) * floatAmp : 46;
          const sy = visible ? interpolate(sp, [0, 0.55, 1], [1.38, 0.92, 1]) : 1.38;
          const sx = visible ? interpolate(sp, [0, 0.55, 1], [0.76, 1.07, 1]) : 0.76;
          const rz = visible ? interpolate(sp, [0, 1], [-8, 0]) : -8;
          return (
            <span
              key={wIdx}
              style={{
                display: 'inline-block',
                opacity: visible ? clamp01(sp * 1.5) : 0,
                transform: `translateY(${yOff.toFixed(1)}px) scale(${sx.toFixed(3)}, ${sy.toFixed(3)}) rotateZ(${rz.toFixed(2)}deg)`,
                transformOrigin: '50% 80%',
                color: wIdx === words.length - 1 && accentColor ? accentColor : undefined,
              }}
            >
              {word}
            </span>
          );
        })}
      </span>
    );
  }

  if (mode === 'slamStretch') {
    const local = Math.max(0, f - startFrame);
    const sp = spring({ frame: local, fps, config: { damping: 9.5, stiffness: 280, mass: 0.6 } });
    const sx = interpolate(sp, [0, 0.45, 0.8, 1], [1.65, 0.88, 1.04, 1]);
    const sy = interpolate(sp, [0, 0.45, 0.8, 1], [0.55, 1.16, 0.97, 1]);
    const tx = interpolate(sp, [0, 1], [-70, 0]);
    const floatY = Math.sin(f * 0.12) * floatAmp;
    return (
      <span
        style={{
          display: 'inline-block',
          opacity: f >= startFrame ? clamp01(local / 2) : 0,
          transform: `translate3d(${tx.toFixed(1)}px, ${floatY.toFixed(1)}px, 0) scale(${sx.toFixed(3)}, ${sy.toFixed(3)})`,
          transformOrigin: '50% 55%',
          ...style,
        }}
      >
        {text}
      </span>
    );
  }

  const chars = Array.from(text);

  if (mode === 'typePopFlexible') {
    return (
      <span style={{ display: 'inline-flex', alignItems: 'baseline', whiteSpace: 'pre', ...style }}>
        {chars.map((ch, idx) => {
          const trigger = startFrame + idx * staggerFrames;
          if (f < trigger) return null;
          const local = f - trigger;
          const sp = spring({ frame: local, fps, config: { damping: 10.5, stiffness: 320, mass: 0.55 } });
          const sc = interpolate(sp, [0, 0.55, 1], [0.32, 1.16, 1]);
          const ty = interpolate(sp, [0, 1], [18, 0]) + Math.sin(f * 0.16 + idx * 0.5) * floatAmp;
          const rz = interpolate(sp, [0, 1], [-9, 0]);
          return (
            <span
              key={idx}
              style={{
                display: 'inline-block',
                whiteSpace: 'pre',
                opacity: clamp01(local / 1.5),
                transform: `translateY(${ty.toFixed(1)}px) scale(${sc.toFixed(3)}) rotateZ(${rz.toFixed(2)}deg)`,
                transformOrigin: '50% 75%',
              }}
            >
              {ch}
            </span>
          );
        })}
      </span>
    );
  }

  // Default: 'flyUpElastic' — 3D flying per-character waterfall with rubber squash/stretch + organic float
  return (
    <span style={{ display: 'inline-flex', alignItems: 'baseline', whiteSpace: 'pre', perspective: '900px', ...style }}>
      {chars.map((ch, idx) => {
        const trigger = startFrame + idx * staggerFrames;
        const local = Math.max(0, f - trigger);
        const sp = spring({ frame: local, fps, config: { damping: 9.5, stiffness: 260, mass: 0.65 } });
        const visible = f >= trigger - 1;
        const ty = visible ? interpolate(sp, [0, 1], [58, 0]) + Math.sin(f * 0.14 + idx * 0.48) * floatAmp : 58;
        const rx = visible ? interpolate(sp, [0, 1], [-55, 0]) : -55;
        const skY = visible ? interpolate(sp, [0, 1], [12, 0]) : 12;
        const sy = visible ? interpolate(sp, [0, 0.55, 1], [1.42, 0.91, 1]) : 1.42;
        const sx = visible ? interpolate(sp, [0, 0.55, 1], [0.76, 1.07, 1]) : 0.76;
        return (
          <span
            key={idx}
            style={{
              display: 'inline-block',
              whiteSpace: 'pre',
              opacity: visible ? clamp01(local / 2.2) : 0,
              transform: `translateY(${ty.toFixed(1)}px) rotateX(${rx.toFixed(1)}deg) skewY(${skY.toFixed(1)}deg) scale(${sx.toFixed(3)}, ${sy.toFixed(3)})`,
              transformOrigin: '50% 75%',
            }}
          >
            {ch}
          </span>
        );
      })}
    </span>
  );
};

/** Undulating liquid capsule outer rim (matches 6.mp4 04.00s elastic Spotify border) */
export const LiquidMembraneBorder: React.FC<{
  width: number;
  height: number;
  phase: number;
  amp: number;
  strokeColor?: string;
}> = ({ width, height, phase, amp, strokeColor = 'rgba(255,255,255,0.48)' }) => {
  const pad = 4;
  const r = height / 2 + pad;
  const cxLeft = height / 2;
  const cxRight = Math.max(cxLeft + 10, width - cxLeft);
  const topY = -pad;
  const botY = height + pad;
  const segments = 24;
  const span = cxRight - cxLeft;

  const topPoints: string[] = [];
  for (let i = 0; i <= segments; i++) {
    const u = i / segments;
    const x = cxLeft + span * u;
    const env = Math.sin(u * Math.PI);
    const wave = env * Math.sin(u * Math.PI * 3.5 + phase) * amp;
    topPoints.push(`${i === 0 ? 'M' : 'L'} ${x.toFixed(1)},${(topY - Math.abs(wave) * 0.35 + wave * 0.65).toFixed(1)}`);
  }

  const botPoints: string[] = [];
  for (let i = segments; i >= 0; i--) {
    const u = i / segments;
    const x = cxLeft + span * u;
    const env = Math.sin(u * Math.PI);
    const wave = env * Math.cos(u * Math.PI * 3.5 + phase * 1.1) * amp;
    botPoints.push(`L ${x.toFixed(1)},${(botY + Math.abs(wave) * 0.35 + wave * 0.65).toFixed(1)}`);
  }

  const d = [
    ...topPoints,
    `A ${r},${r} 0 0 1 ${cxRight.toFixed(1)},${botY.toFixed(1)}`,
    ...botPoints.slice(1),
    `A ${r},${r} 0 0 1 ${cxLeft.toFixed(1)},${topY.toFixed(1)}`,
    'Z',
  ].join(' ');

  return (
    <svg
      width={width}
      height={height}
      viewBox={`0 0 ${width} ${height}`}
      style={{ position: 'absolute', inset: 0, pointerEvents: 'none', overflow: 'visible' }}
    >
      <path d={d} fill="none" stroke={strokeColor} strokeWidth={2.5} strokeLinejoin="round" />
    </svg>
  );
};

/** Concentric spinning glass-ring shards during Camera portal fracture (Beat 3 -> Beat 4) */
export const CameraRingFractureOverlay: React.FC<{
  progress: number;
  cx?: number;
  cy?: number;
}> = ({ progress, cx = 960, cy = 540 }) => {
  const p = clamp01(progress);
  if (p <= 0 || p >= 1) return null;

  const rings = [
    { r: 120 + p * 260, dash: '90 48', rot: p * 195, sw: 6, op: (1 - p) * 0.72, col: '#FFFFFF' },
    { r: 175 + p * 380, dash: '130 65', rot: -p * 240, sw: 4, op: (1 - p) * 0.58, col: '#38BDF8' },
    { r: 230 + p * 520, dash: '60 95', rot: p * 310, sw: 3, op: (1 - p) * 0.42, col: '#E2E8F0' },
  ];

  return (
    <svg
      width={1920}
      height={1080}
      viewBox="0 0 1920 1080"
      style={{ position: 'absolute', inset: 0, pointerEvents: 'none', zIndex: 40 }}
    >
      <g transform={`translate(${cx}, ${cy})`}>
        {rings.map((rg, i) => (
          <circle
            key={i}
            r={rg.r}
            fill="none"
            stroke={rg.col}
            strokeWidth={rg.sw}
            strokeDasharray={rg.dash}
            opacity={rg.op.toFixed(3)}
            transform={`rotate(${rg.rot.toFixed(1)})`}
          />
        ))}
      </g>
    </svg>
  );
};

/** Crisp 6-frame geometric block shatter reveal entering Beat 8 Light Safari */
export const PixelMosaicWipeOverlay: React.FC<{ localFrame: number }> = ({ localFrame }) => {
  if (localFrame >= 7) return null;
  const cols = 12;
  const rows = 7;
  const cw = 1920 / cols;
  const ch = 1080 / rows;
  const tiles: Array<{ x: number; y: number; visible: boolean }> = [];
  for (let r = 0; r < rows; r++) {
    for (let c = 0; c < cols; c++) {
      const hash = ((c * 37 + r * 17) % 10) / 10;
      const threshold = 1 - clamp01(localFrame / 6.2);
      if (hash < threshold) {
        tiles.push({ x: c * cw, y: r * ch, visible: true });
      }
    }
  }

  return (
    <div style={{ position: 'absolute', inset: 0, pointerEvents: 'none', zIndex: 50 }}>
      {tiles.map((t, i) => (
        <div
          key={i}
          style={{
            position: 'absolute',
            left: t.x,
            top: t.y,
            width: cw + 1,
            height: ch + 1,
            backgroundColor: i % 4 === 0 ? '#111115' : '#000000',
          }}
        />
      ))}
    </div>
  );
};
