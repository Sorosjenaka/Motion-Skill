import React from 'react';
import {
  AbsoluteFill,
  Img,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from 'remotion';
import {
  WF_ASSETS,
  WF_BEATS,
  WF_COLORS,
  WF_OPTIMUM_COPY,
} from '../../config/wireframeOptimumTimeline';
import { OptimumTrueMark } from '../cinematic/CinematicVfxPrimitives';
import {
  applyEase,
  FlyingKineticText,
  useIosCamera,
} from '../ios/IosCameraAndKineticRig';

const clamp01 = (v: number) => Math.max(0, Math.min(1, v));

/** Subtle Light Paper textured backdrop with faint spirograph construction rings & vignette (CPU-safe) */
const PaperSurface: React.FC<{ base?: string; edge?: string; showMandala?: boolean }> = ({
  base = WF_COLORS.paperLight,
  edge = '#BDBDBD',
  showMandala = false,
}) => (
  <AbsoluteFill
    style={{
      background: `radial-gradient(ellipse at 50% 50%, ${base} 0%, ${edge} 78%, #544C4D 120%)`,
      overflow: 'hidden',
    }}
  >
    <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{ position: 'absolute', inset: 0, pointerEvents: 'none' }}>
      <line x1="0" y1="540" x2="1920" y2="540" stroke="rgba(30,35,42,0.06)" strokeWidth={1.2} />
      <line x1="960" y1="0" x2="960" y2="1080" stroke="rgba(30,35,42,0.06)" strokeWidth={1.2} />
      {showMandala && (
        <g transform="translate(820, 540)" opacity={0.11}>
          {[140, 240, 340, 440, 540].map((r) => (
            <circle key={r} r={r} fill="none" stroke="#1E232A" strokeWidth={1.4} strokeDasharray="10 8" />
          ))}
          {[0, 30, 60, 90, 120, 150].map((deg) => (
            <ellipse
              key={deg}
              rx={380}
              ry={160}
              fill="none"
              stroke="#1E232A"
              strokeWidth={1.1}
              transform={`rotate(${deg})`}
            />
          ))}
        </g>
      )}
    </svg>
  </AbsoluteFill>
);

/** Matte Charcoal Blackboard surface with faint chalk geometry & warm edge vignette */
const CharcoalSurface: React.FC<{ base?: string; showRings?: boolean }> = ({
  base = WF_COLORS.charcoalA,
  showRings = true,
}) => (
  <AbsoluteFill
    style={{
      background: `radial-gradient(ellipse at 50% 48%, ${base} 0%, #191516 74%, #0E0B0C 100%)`,
      overflow: 'hidden',
    }}
  >
    {showRings && (
      <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{ position: 'absolute', inset: 0, pointerEvents: 'none' }}>
        <g transform="translate(960, 540)" opacity={0.08}>
          {[220, 340, 460, 580].map((r, i) => (
            <circle key={r} r={r} fill="none" stroke="#FFFFFF" strokeWidth={1.3} strokeDasharray={i % 2 === 0 ? '14 10' : undefined} />
          ))}
        </g>
      </svg>
    )}
  </AbsoluteFill>
);

/** Crisp UI Wireframe Dashed Bounding Box with optional 8-node corner handles & corner annotations */
const DashedWireframeBox: React.FC<{
  width: number;
  height: number;
  darkTheme?: boolean;
  handles?: boolean;
  topTag?: string;
  bottomTag?: string;
  rotateDeg?: number;
  children?: React.ReactNode;
}> = ({
  width,
  height,
  darkTheme = false,
  handles = false,
  topTag,
  bottomTag,
  rotateDeg = 0,
  children,
}) => {
  const strokeCol = darkTheme ? 'rgba(255,255,255,0.88)' : 'rgba(30,35,42,0.72)';
  const tagCol = darkTheme ? 'rgba(226,232,240,0.78)' : 'rgba(30,35,42,0.68)';
  const handlePositions: Array<[number | string, number | string]> = [
    [-5, -5],
    ['calc(50% - 5px)', -5],
    [width - 5, -5],
    [-5, 'calc(50% - 5px)'],
    [width - 5, 'calc(50% - 5px)'],
    [-5, height - 5],
    ['calc(50% - 5px)', height - 5],
    [width - 5, height - 5],
  ];

  return (
    <div
      style={{
        position: 'relative',
        width,
        height,
        border: `2.2px dashed ${strokeCol}`,
        borderRadius: 10,
        display: 'flex',
        justifyContent: 'center',
        alignItems: 'center',
        transform: rotateDeg !== 0 ? `rotate(${rotateDeg.toFixed(1)}deg)` : undefined,
      }}
    >
      {topTag && (
        <div
          style={{
            position: 'absolute',
            left: 4,
            top: -30,
            fontFamily: 'Inter, system-ui, sans-serif',
            fontSize: 16,
            fontWeight: 600,
            letterSpacing: '0.06em',
            color: tagCol,
            whiteSpace: 'nowrap',
          }}
        >
          {topTag}
        </div>
      )}
      {bottomTag && (
        <div
          style={{
            position: 'absolute',
            left: 4,
            bottom: -28,
            fontFamily: 'Inter, system-ui, sans-serif',
            fontSize: 16,
            fontWeight: 600,
            letterSpacing: '0.06em',
            color: tagCol,
            whiteSpace: 'nowrap',
          }}
        >
          {bottomTag}
        </div>
      )}
      {handles &&
        handlePositions.map(([lx, ty], i) => (
          <div
            key={i}
            style={{
              position: 'absolute',
              left: lx,
              top: ty,
              width: 10,
              height: 10,
              backgroundColor: darkTheme ? '#FFFFFF' : '#1E232A',
              border: `1px solid ${darkTheme ? '#111115' : '#FFFFFF'}`,
            }}
          />
        ))}
      {children}
    </div>
  );
};

/** Glowing Bezier Spline Ribbon that draws head-to-tail and retracts smoothly */
const LaserSplineStroke: React.FC<{
  d: string;
  length: number;
  progress: number;
  color: string;
  glow?: boolean;
  coreWidth?: number;
}> = ({ d, length, progress, color, glow = true, coreWidth = 5 }) => {
  const p = clamp01(progress);
  if (p <= 0.01 || p >= 0.99) return null;
  const visibleLen = length * Math.sin(p * Math.PI) * 0.65;
  const dashOffset = length * (1 - p * 1.15);

  return (
    <g>
      {glow && (
        <path
          d={d}
          fill="none"
          stroke={color}
          strokeWidth={coreWidth * 3.2}
          strokeLinecap="round"
          strokeDasharray={`${visibleLen.toFixed(1)} ${(length * 2).toFixed(1)}`}
          strokeDashoffset={dashOffset.toFixed(1)}
          opacity={0.28}
        />
      )}
      <path
        d={d}
        fill="none"
        stroke={color}
        strokeWidth={coreWidth}
        strokeLinecap="round"
        strokeDasharray={`${visibleLen.toFixed(1)} ${(length * 2).toFixed(1)}`}
        strokeDashoffset={dashOffset.toFixed(1)}
      />
    </g>
  );
};

// ============================================================================
// BEAT 1 (0–82f): Light Paper Macro Wireframe Pan + Coral/Green Laser Ribbons
// ============================================================================
export const WfBeat1WireframePan: React.FC = () => {
  const f = useCurrentFrame(); // local 0..81
  const cam = useIosCamera(
    [
      { f: 0, x: 640, y: 15, zoom: 1.92, rz: -5.5 },
      { f: 24, x: 180, y: -12, zoom: 1.85, rz: 2.2, ease: 'easeInOutQuart' },
      { f: 42, x: -95, y: 12, zoom: 1.9, rz: 4.0, ease: 'easeInOutQuint' },
      { f: 68, x: -620, y: -8, zoom: 1.72, rz: -2.5, ease: 'easeInOutQuart' },
      { f: 81, x: -420, y: 0, zoom: 1.56, rz: -1.5, ease: 'easeSmooth' },
    ],
    { autoBlur: false, breathAmp: 2.8, rotBreathAmp: 0.35 },
  );

  const blackFade = f < 8 ? 1 - clamp01(f / 8) : 0;

  return (
    <AbsoluteFill style={{ backgroundColor: WF_COLORS.mintPaper, overflow: 'hidden' }}>
      <PaperSurface base={WF_COLORS.mintPaper} edge="#B6C6C6" />

      <AbsoluteFill style={{ justifyContent: 'center', alignItems: 'center', ...cam.cameraStyle }}>
        <div style={{ width: 2800, height: 900, position: 'relative', display: 'flex', justifyContent: 'center', alignItems: 'center', gap: 58 }}>
          {/* Box 1: Can */}
          <div style={{ position: 'relative' }}>
            <DashedWireframeBox width={360} height={186} topTag="Thinking..." bottomTag="Analyzing... 010" rotateDeg={-3.5}>
              <FlyingKineticText
                text="Can"
                startFrame={6}
                mode="flyUpElastic"
                staggerFrames={2.0}
                floatAmp={2.2}
                style={{ fontFamily: 'Inter, system-ui, sans-serif', fontSize: 108, fontWeight: 700, color: WF_COLORS.inkDark }}
              />
            </DashedWireframeBox>
            <span style={{ position: 'absolute', right: 24, bottom: -32, fontFamily: 'monospace', fontSize: 14, color: 'rgba(30,35,42,0.55)' }}>
              001
            </span>
          </div>

          {/* Box 2: OptimumTrueMark + RLNC */}
          <div style={{ position: 'relative' }}>
            <DashedWireframeBox width={400} height={210} topTag="Generating..." bottomTag="MIT RLNC · 100" rotateDeg={2.5}>
              <div style={{ display: 'flex', alignItems: 'center', gap: 16 }}>
                <OptimumTrueMark width={92} strokeColor={WF_COLORS.optTeal} strokeWidth={18} />
                <FlyingKineticText
                  text="RLNC"
                  startFrame={20}
                  mode="typePopFlexible"
                  staggerFrames={1.8}
                  floatAmp={2.0}
                  style={{ fontFamily: 'Inter, system-ui, sans-serif', fontSize: 82, fontWeight: 900, color: WF_COLORS.optTeal }}
                />
              </div>
            </DashedWireframeBox>
          </div>

          {/* Box 3: scale? */}
          <div style={{ position: 'relative' }}>
            <DashedWireframeBox width={490} height={186} topTag="Rendering..." bottomTag="mump2p · 2.3–3.5×" rotateDeg={-2.5}>
              <FlyingKineticText
                text="scale?"
                startFrame={38}
                mode="flyUpElastic"
                staggerFrames={1.8}
                floatAmp={2.2}
                style={{ fontFamily: 'Inter, system-ui, sans-serif', fontSize: 108, fontWeight: 700, color: WF_COLORS.inkDark }}
              />
            </DashedWireframeBox>
          </div>

          {/* Glowing Coral & Neon-Green Laser Spline Flicks */}
          <svg width={2800} height={900} viewBox="0 0 2800 900" style={{ position: 'absolute', inset: 0, pointerEvents: 'none', overflow: 'visible' }}>
            <LaserSplineStroke d="M 650 280 Q 820 180 980 310" length={480} progress={(f - 4) / 34} color={WF_COLORS.coral} coreWidth={6} />
            <LaserSplineStroke d="M 980 570 Q 1240 650 1520 490" length={640} progress={(f - 18) / 36} color={WF_COLORS.neonGreen} coreWidth={6} />
            <LaserSplineStroke d="M 1420 260 Q 1680 175 1960 320" length={620} progress={(f - 34) / 36} color={WF_COLORS.coral} coreWidth={5.5} />
            <LaserSplineStroke d="M 1840 580 Q 2040 640 2260 510" length={520} progress={(f - 48) / 30} color={WF_COLORS.neonGreen} coreWidth={5.5} />
          </svg>
        </div>
      </AbsoluteFill>

      {blackFade > 0.01 && <AbsoluteFill style={{ backgroundColor: WF_COLORS.voidBlack, opacity: blackFade }} />}
    </AbsoluteFill>
  );
};

// ============================================================================
// BEAT 2 (82–131f): Pullback Alignment + White Flicker + Circular Iris Close
// ============================================================================
export const WfBeat2IrisPullback: React.FC = () => {
  const f = useCurrentFrame(); // local 0..48
  const cam = useIosCamera(
    [
      { f: 0, x: -220, y: 0, zoom: 1.66, rz: -2.4 },
      { f: 18, x: 0, y: 0, zoom: 1.06, rz: 0, ease: 'easeOutExpo' },
      { f: 48, x: 0, y: 0, zoom: 1.18, rz: 0, ease: 'easeInExpo' },
    ],
    { autoBlur: false, breathAmp: 2.0, rotBreathAmp: 0.25 },
  );

  const isGlint = (f >= 13 && f <= 16) || (f >= 26 && f <= 29);
  const irisR =
    f >= 22
      ? interpolate(applyEase(clamp01((f - 22) / 26), 'easeInExpo'), [0, 1], [1160, 72])
      : 1160;

  return (
    <AbsoluteFill style={{ backgroundColor: WF_COLORS.mintPaper, overflow: 'hidden' }}>
      <PaperSurface base={WF_COLORS.mintPaper} edge="#B4C4C4" />

      <AbsoluteFill style={{ justifyContent: 'center', alignItems: 'center', ...cam.cameraStyle }}>
        <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 36 }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: 28 }}>
            <DashedWireframeBox width={290} height={154} topTag="Rendering..." bottomTag="Analyzing...">
              <span style={{ fontFamily: 'Inter, system-ui, sans-serif', fontSize: 88, fontWeight: 700, color: WF_COLORS.inkDark }}>
                Can
              </span>
            </DashedWireframeBox>

            <div style={{ position: 'relative' }}>
              <DashedWireframeBox width={340} height={172}>
                <div style={{ display: 'flex', alignItems: 'center', gap: 14 }}>
                  <OptimumTrueMark width={74} strokeColor={WF_COLORS.optTeal} strokeWidth={18} />
                  <span style={{ fontFamily: 'Inter, system-ui, sans-serif', fontSize: 70, fontWeight: 900, color: WF_COLORS.optTeal }}>
                    RLNC
                  </span>
                </div>
              </DashedWireframeBox>
              {isGlint && (
                <div
                  style={{
                    position: 'absolute',
                    inset: 14,
                    backgroundColor: 'rgba(255,255,255,0.88)',
                    borderRadius: 6,
                  }}
                />
              )}
            </div>

            <DashedWireframeBox width={400} height={154} bottomTag="Analyzing...">
              <span style={{ fontFamily: 'Inter, system-ui, sans-serif', fontSize: 88, fontWeight: 700, color: WF_COLORS.inkDark }}>
                scale?
              </span>
            </DashedWireframeBox>
          </div>

          <div
            style={{
              padding: '8px 24px',
              borderRadius: 999,
              border: '1.5px dashed rgba(30,35,42,0.35)',
              fontFamily: 'Inter, system-ui, sans-serif',
              fontSize: 18,
              fontWeight: 700,
              letterSpacing: '0.18em',
              color: WF_COLORS.optTeal,
            }}
          >
            {WF_OPTIMUM_COPY.releaseTag}
          </div>
        </div>
      </AbsoluteFill>

      {/* Circular dark spotlight iris closing inward onto [RLNC] */}
      <div
        style={{
          position: 'absolute',
          inset: 0,
          pointerEvents: 'none',
          background: `radial-gradient(circle at 50% 50%, transparent ${irisR.toFixed(0)}px, #1D1819 ${(irisR + 150).toFixed(0)}px)`,
        }}
      />
    </AbsoluteFill>
  );
};

// ============================================================================
// BEAT 3 (131–175f): Charcoal VELOCITY + Star Eye + Jumping Crowd + optimumSlash
// ============================================================================
export const WfBeat3StarEye: React.FC = () => {
  const f = useCurrentFrame(); // local 0..43
  const { fps } = useVideoConfig();

  const cam = useIosCamera(
    [
      { f: 0, x: 0, y: 0, zoom: 0.9, rz: -3.0 },
      { f: 16, x: 0, y: 0, zoom: 1.05, rz: 0.8, ease: 'easeOutExpo' },
      { f: 34, x: 0, y: 0, zoom: 1.12, rz: 0, ease: 'easeSmooth' },
      { f: 43, x: 0, y: -90, zoom: 1.24, rz: -2.2, ease: 'easeInExpo' },
    ],
    { autoBlur: false, breathAmp: 2.5, rotBreathAmp: 0.3 },
  );

  const heroPop = spring({ frame: Math.max(0, f - 4), fps, config: { damping: 11, stiffness: 220, mass: 0.7 } });
  const blinkY = f >= 16 && f <= 21 ? interpolate(f, [16, 18, 21], [1, 0.08, 1]) : 1;
  const bulbGlow = f >= 26 ? spring({ frame: f - 26, fps, config: { damping: 10, stiffness: 250 } }) : 0;

  return (
    <AbsoluteFill style={{ backgroundColor: WF_COLORS.charcoalA, overflow: 'hidden' }}>
      <CharcoalSurface base={WF_COLORS.charcoalA} />

      <AbsoluteFill style={{ ...cam.cameraStyle }}>
        {/* Left Symbolic Stage */}
        <div style={{ position: 'absolute', left: 150, top: 150, width: 920 }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: 18 }}>
            <FlyingKineticText
              text="VELOCITY |"
              startFrame={1}
              mode="slamStretch"
              floatAmp={2.0}
              style={{ fontFamily: 'Inter, system-ui, sans-serif', fontSize: 84, fontWeight: 900, color: '#FFFFFF', letterSpacing: '-0.02em' }}
            />
          </div>
          <div style={{ marginTop: 8, fontFamily: 'Inter, system-ui, sans-serif', fontSize: 20, fontWeight: 700, letterSpacing: '0.2em', color: WF_COLORS.optCyan }}>
            mump2p · 2.3–3.5× FASTER PROPAGATION
          </div>

          {/* Olive-Gold Vector Eye with Rotating 5-Point Star Pupil */}
          <div style={{ marginTop: 58, display: 'flex', alignItems: 'center', gap: 48 }}>
            <svg width={320} height={160} viewBox="0 0 320 160" style={{ transform: `scaleY(${blinkY.toFixed(2)})` }}>
              <path d="M 16 80 Q 160 -20 304 80 Q 160 180 16 80 Z" fill="#F8FAFC" />
              <circle cx={160} cy={80} r={54} fill={WF_COLORS.oliveGold} />
              <g transform={`translate(160, 80) rotate(${(f * 3).toFixed(1)})`}>
                <polygon points="0,-32 9,-10 32,-10 14,5 20,28 0,14 -20,28 -14,5 -32,-10 -9,-10" fill="#FFFFFF" />
              </g>
            </svg>

            {bulbGlow > 0.01 && (
              <div style={{ transform: `scale(${bulbGlow.toFixed(3)})`, opacity: bulbGlow }}>
                <svg width={88} height={88} viewBox="0 0 64 64" fill="none">
                  <circle cx="32" cy="26" r="14" stroke="#FFFFFF" strokeWidth="3.5" fill="rgba(255,255,255,0.16)" />
                  <path d="M26 42H38M28 48H36" stroke="#FFFFFF" strokeWidth="3.5" strokeLinecap="round" />
                  <path d="M32 4V10M10 26H16M48 26H54M16 11L20 15M48 11L44 15" stroke="#FFFFFF" strokeWidth="3" strokeLinecap="round" />
                </svg>
              </div>
            )}
          </div>

          {/* 7 Jumping Minimalist White Pill Silhouettes */}
          <div style={{ marginTop: 48, display: 'flex', gap: 28, alignItems: 'flex-end', height: 110 }}>
            {Array.from({ length: 7 }).map((_, idx) => {
              const jump = Math.abs(Math.sin(f * 0.44 + idx * 0.68)) * 26;
              return (
                <div
                  key={idx}
                  style={{
                    display: 'flex',
                    flexDirection: 'column',
                    alignItems: 'center',
                    gap: 6,
                    transform: `translateY(${(-jump).toFixed(1)}px)`,
                  }}
                >
                  <div style={{ width: 22, height: 22, borderRadius: '50%', backgroundColor: '#FFFFFF' }} />
                  <div style={{ width: 26, height: 54, borderRadius: 8, backgroundColor: 'rgba(255,255,255,0.92)' }} />
                </div>
              );
            })}
          </div>
        </div>

        {/* Hero Pose #1: Optimum Slash cleanly grounded right */}
        <div
          style={{
            position: 'absolute',
            right: 170,
            bottom: 130,
            width: 580,
            height: 680,
            display: 'flex',
            flexDirection: 'column',
            alignItems: 'center',
            justifyContent: 'flex-end',
            transform: `translateY(${(interpolate(heroPop, [0, 1], [80, 0]) + Math.sin(f * 0.14) * 5).toFixed(1)}px) scale(${heroPop.toFixed(3)})`,
            opacity: clamp01(heroPop * 1.4),
          }}
        >
          <Img
            src={staticFile(WF_ASSETS.poses.optimumSlash)}
            style={{ height: 610, width: 'auto', maxWidth: '100%', objectFit: 'contain', filter: 'drop-shadow(0 24px 36px rgba(0,0,0,0.65))' }}
          />
          <div style={{ marginTop: 14, padding: '8px 22px', borderRadius: 999, border: '1.5px dashed rgba(255,255,255,0.45)', fontFamily: 'Inter, system-ui, sans-serif', fontSize: 18, fontWeight: 800, color: '#FFFFFF', letterSpacing: '0.16em' }}>
            OPTIMUM · VELOCITY
          </div>
        </div>

        {/* Sweeping White Exit Ribbon */}
        <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{ position: 'absolute', inset: 0, pointerEvents: 'none' }}>
          <LaserSplineStroke d="M 180 620 C 620 420, 1180 780, 1740 160" length={1850} progress={(f - 31) / 14} color="#FFFFFF" glow={false} coreWidth={8} />
        </svg>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// ============================================================================
// BEAT 4 (175–217f): Light Paper MAINNET + 5-Line Musical Waveform + sundayVogueCoat
// ============================================================================
export const WfBeat4MusicStaff: React.FC = () => {
  const f = useCurrentFrame(); // local 0..41
  const { fps } = useVideoConfig();

  const cam = useIosCamera(
    [
      { f: 0, x: 0, y: 40, zoom: 1.02, rz: 1.8 },
      { f: 18, x: 0, y: 0, zoom: 1.08, rz: -0.6, ease: 'easeOutExpo' },
      { f: 41, x: 0, y: -45, zoom: 1.14, rz: -1.4, ease: 'easeInExpo' },
    ],
    { autoBlur: false, breathAmp: 2.2, rotBreathAmp: 0.25 },
  );

  const lineDraw = applyEase(clamp01(f / 18), 'easeOutExpo');
  const heroPop = spring({ frame: Math.max(0, f - 2), fps, config: { damping: 10, stiffness: 240, mass: 0.68 } });
  const impactWave = Math.sin(clamp01((f - 3) / 14) * Math.PI);
  const beatBounce = -Math.abs(Math.sin(f * 0.42)) * 12;
  const conductRot = Math.sin(f * 0.34) * 4.2;
  const conductX = Math.cos(f * 0.34) * 6;
  const squashX = 1 + impactWave * 0.08;
  const squashY = 1 - impactWave * 0.06;

  return (
    <AbsoluteFill style={{ backgroundColor: WF_COLORS.paperLight, overflow: 'hidden' }}>
      <PaperSurface base={WF_COLORS.paperLight} edge="#BDBDBD" showMandala />

      <AbsoluteFill style={{ ...cam.cameraStyle }}>
        <div style={{ position: 'absolute', left: 150, top: 155, width: 980 }}>
          <FlyingKineticText
            text="MAINNET"
            startFrame={1}
            mode="flyUpElastic"
            staggerFrames={1.4}
            floatAmp={2.4}
            style={{ fontFamily: 'Inter, system-ui, sans-serif', fontSize: 96, fontWeight: 900, color: WF_COLORS.inkDark, letterSpacing: '-0.03em' }}
          />
          <div style={{ marginTop: 8, fontFamily: 'Inter, system-ui, sans-serif', fontSize: 22, fontWeight: 800, letterSpacing: '0.18em', color: WF_COLORS.optTeal }}>
            9/10 FIRST-SEEN RATE · LIVE SCORE
          </div>

          {/* 5-Line Horizontal Musical Staff with Reactive Waveform Spikes & Bouncing Notes */}
          <svg width={960} height={320} viewBox="0 0 960 320" style={{ marginTop: 72, overflow: 'visible' }}>
            {[50, 95, 140, 185, 230].map((y, idx) => (
              <line
                key={y}
                x1={0}
                y1={y}
                x2={960 * clamp01(lineDraw * 1.15 - idx * 0.05)}
                y2={y}
                stroke="rgba(30,35,42,0.52)"
                strokeWidth={2.2}
              />
            ))}
            {/* Reactive waveform line riding middle staff line */}
            <polyline
              fill="none"
              stroke={WF_COLORS.inkDark}
              strokeWidth={3.2}
              points={Array.from({ length: 36 })
                .map((_, i) => {
                  const x = (i / 35) * 920;
                  const pulse =
                    i >= 8 && i <= 28
                      ? Math.sin(f * 0.55 + i * 0.9) * (16 + Math.sin(i * 0.6) * 14) * clamp01((f - 6) / 10)
                      : 0;
                  return `${x.toFixed(1)},${(140 + pulse).toFixed(1)}`;
                })
                .join(' ')}
            />
            {/* Dancing Vector Eighth Notes */}
            {[220, 440, 660, 810].map((nx, idx) => {
              const pop = f >= 7 + idx * 4 ? clamp01((f - (7 + idx * 4)) / 5) : 0;
              const ny = 120 - Math.abs(Math.sin(f * 0.45 + idx * 1.2)) * 42;
              return (
                <g key={nx} transform={`translate(${nx}, ${ny.toFixed(1)}) scale(${pop.toFixed(2)})`} opacity={pop}>
                  <ellipse cx={0} cy={0} rx={11} ry={8} fill={WF_COLORS.inkDark} transform="rotate(-18)" />
                  <line x1={9} y1={-2} x2={9} y2={-44} stroke={WF_COLORS.inkDark} strokeWidth={3.5} />
                  <path d="M9 -44 Q 26 -34 22 -18" fill="none" stroke={WF_COLORS.inkDark} strokeWidth={3.5} strokeLinecap="round" />
                </g>
              );
            })}
          </svg>
        </div>

        {/* Hero Pose #2: Sunday Coat Conductor with Beat Bounce & Conducting Sway */}
        <div
          style={{
            position: 'absolute',
            right: 160,
            bottom: 110,
            width: 560,
            height: 700,
            display: 'flex',
            flexDirection: 'column',
            alignItems: 'center',
            justifyContent: 'flex-end',
            transform: `translateY(${interpolate(heroPop, [0, 1], [65, 0]).toFixed(1)}px) scale(${(0.9 + 0.1 * heroPop).toFixed(3)})`,
            opacity: clamp01(heroPop * 1.4),
          }}
        >
          <Img
            src={staticFile(WF_ASSETS.poses.sundayCoatConductor)}
            style={{
              height: 590,
              width: 'auto',
              maxWidth: '100%',
              objectFit: 'contain',
              transformOrigin: '50% 88%',
              transform: `translate(${conductX.toFixed(1)}px, ${beatBounce.toFixed(1)}px) rotate(${conductRot.toFixed(2)}deg) scale(${squashX.toFixed(3)}, ${squashY.toFixed(3)})`,
              filter: 'drop-shadow(0 20px 30px rgba(0,0,0,0.28))',
            }}
          />
          <div style={{ marginTop: 14, padding: '8px 22px', borderRadius: 999, backgroundColor: WF_COLORS.inkDark, fontFamily: 'Inter, system-ui, sans-serif', fontSize: 18, fontWeight: 800, color: '#FFFFFF', letterSpacing: '0.14em' }}>
            SUNDAY · 1.4M+ STAKED ETH · $3.4B+ TVB
          </div>
        </div>

        {/* Sweeping Charcoal Curve Wipe */}
        <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{ position: 'absolute', inset: 0, pointerEvents: 'none' }}>
          <LaserSplineStroke d="M 140 940 C 780 910, 1280 820, 1780 280" length={1950} progress={(f - 29) / 13} color={WF_COLORS.inkDark} glow={false} coreWidth={10} />
        </svg>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// ============================================================================
// BEAT 5 (217–258f): Charcoal VALIDATORS + Spline Heart/Sword/Trophy + sorosWindDash
// ============================================================================
export const WfBeat5SplineIcons: React.FC = () => {
  const f = useCurrentFrame(); // local 0..40
  const { fps } = useVideoConfig();

  const cam = useIosCamera(
    [
      { f: 0, x: 0, y: 0, zoom: 1.03, rz: -1.4 },
      { f: 22, x: 0, y: 0, zoom: 1.1, rz: 0.8, ease: 'easeOutExpo' },
      { f: 32, x: 0, y: 0, zoom: 1.12, rz: 1.4, ease: 'easeSmooth' },
      { f: 40, x: -320, y: 0, zoom: 1.24, rz: 3.5, ease: 'easeInExpo' },
    ],
    { autoBlur: false, breathAmp: 2.5, rotBreathAmp: 0.3 },
  );

  const isWhipExit = f >= 34;
  const heroPop = spring({ frame: Math.max(0, f - 2), fps, config: { damping: 11, stiffness: 230, mass: 0.7 } });
  const dashEase = applyEase(clamp01(f / 14), 'easeOutExpo');
  const dashSlideX = interpolate(dashEase, [0, 1], [180, 0]) + Math.sin(f * 0.28) * -10;
  const dashRot = interpolate(dashEase, [0, 1], [-8.0, -1.8]) + Math.sin(f * 0.32) * 1.8;
  const dashBobY = -Math.abs(Math.sin(f * 0.48)) * 9;
  const icon1 = f >= 9 ? spring({ frame: f - 9, fps, config: { damping: 10, stiffness: 260 } }) : 0;
  const icon2 = f >= 17 ? spring({ frame: f - 17, fps, config: { damping: 10, stiffness: 260 } }) : 0;
  const icon3 = f >= 24 ? spring({ frame: f - 24, fps, config: { damping: 10, stiffness: 260 } }) : 0;

  return (
    <AbsoluteFill style={{ backgroundColor: WF_COLORS.charcoalB, overflow: 'hidden' }}>
      <CharcoalSurface base={WF_COLORS.charcoalB} />

      <AbsoluteFill style={{ ...cam.cameraStyle, filter: isWhipExit ? 'url(#cin-blur-x-heavy)' : undefined }}>
        <div style={{ position: 'absolute', left: 150, top: 150, width: 980 }}>
          <div style={{ position: 'relative', display: 'inline-block' }}>
            {f <= 12 && (
              <span style={{ position: 'absolute', left: -8, top: 3, fontFamily: 'Inter, system-ui, sans-serif', fontSize: 90, fontWeight: 900, color: WF_COLORS.crimson, opacity: 0.68 }}>
                VALIDATORS
              </span>
            )}
            <FlyingKineticText
              text="VALIDATORS"
              startFrame={1}
              mode="slamStretch"
              floatAmp={2.0}
              style={{ position: 'relative', fontFamily: 'Inter, system-ui, sans-serif', fontSize: 90, fontWeight: 900, color: '#FFFFFF', letterSpacing: '-0.02em' }}
            />
          </div>
          <div style={{ marginTop: 8, fontFamily: 'Inter, system-ui, sans-serif', fontSize: 21, fontWeight: 800, letterSpacing: '0.18em', color: WF_COLORS.coral }}>
            16 INSTITUTIONAL OPERATORS · 22K+ ETHER.FI
          </div>

          {/* Flowing White Spline Launching Heart / Sword / Trophy Icons */}
          <svg width={940} height={420} viewBox="0 0 940 420" style={{ marginTop: 48, overflow: 'visible' }}>
            <LaserSplineStroke d="M 30 340 C 260 220, 420 340, 620 210 C 760 120, 860 240, 960 150" length={1180} progress={f / 32} color="#FFFFFF" glow={false} coreWidth={5} />

            {/* Heart Icon */}
            <g transform={`translate(210, 175) scale(${icon1.toFixed(2)})`} opacity={icon1}>
              <path d="M0 14 C-32 -12 -38 28 0 54 C38 28 32 -12 0 14 Z" fill="#FFFFFF" />
            </g>
            {/* Sword Icon */}
            <g transform={`translate(490, 215) rotate(-32) scale(${icon2.toFixed(2)})`} opacity={icon2}>
              <rect x={-6} y={-52} width={12} height={74} rx={3} fill="#FFFFFF" />
              <rect x={-22} y={14} width={44} height={9} rx={4} fill="#FFFFFF" />
              <rect x={-5} y={22} width={10} height={24} rx={3} fill="#FFFFFF" />
            </g>
            {/* Trophy Icon */}
            <g transform={`translate(765, 130) scale(${icon3.toFixed(2)})`} opacity={icon3}>
              <path d="M-28 -26 H28 V0 C28 24 -28 24 -28 0 Z" fill="#FFFFFF" />
              <rect x={-7} y={18} width={14} height={24} fill="#FFFFFF" />
              <rect x={-22} y={40} width={44} height={10} rx={4} fill="#FFFFFF" />
              <path d="M-28 -18 C-44 -18 -44 6 -28 6 M28 -18 C44 -18 44 6 28 6" stroke="#FFFFFF" strokeWidth={5} fill="none" />
            </g>
          </svg>
        </div>

        {/* Hero Pose #3: Soros Wind Dash with Forward Lunge Banking */}
        <div
          style={{
            position: 'absolute',
            right: 160,
            bottom: 115,
            width: 580,
            height: 690,
            display: 'flex',
            flexDirection: 'column',
            alignItems: 'center',
            justifyContent: 'flex-end',
            transform: `scale(${(0.94 + 0.06 * heroPop).toFixed(3)})`,
            opacity: clamp01(heroPop * 1.4),
          }}
        >
          <Img
            src={staticFile(WF_ASSETS.poses.sorosWindDash)}
            style={{
              height: 590,
              width: 'auto',
              maxWidth: '100%',
              objectFit: 'contain',
              transformOrigin: '50% 85%',
              transform: `translate(${dashSlideX.toFixed(1)}px, ${dashBobY.toFixed(1)}px) rotate(${dashRot.toFixed(2)}deg)`,
              filter: 'drop-shadow(0 22px 34px rgba(0,0,0,0.7))',
            }}
          />
          <div style={{ marginTop: 14, padding: '8px 22px', borderRadius: 999, border: '1.5px dashed rgba(255,255,255,0.45)', fontFamily: 'Inter, system-ui, sans-serif', fontSize: 18, fontWeight: 800, color: '#FFFFFF', letterSpacing: '0.16em' }}>
            SOROS · 16 OPERATORS
          </div>
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// ============================================================================
// BEAT 6 (258–296f): Paper Puppet Wires + Magenta Brain on Pillars + flashSprintDash
// ============================================================================
export const WfBeat6BrainPillars: React.FC = () => {
  const f = useCurrentFrame(); // local 0..37
  const { fps } = useVideoConfig();

  const cam = useIosCamera(
    [
      { f: 0, x: 0, y: 0, zoom: 1.03, rz: 1.2 },
      { f: 18, x: 0, y: 0, zoom: 1.1, rz: -0.6, ease: 'easeOutExpo' },
      { f: 37, x: 0, y: -30, zoom: 1.18, rz: -1.8, ease: 'easeInExpo' },
    ],
    { autoBlur: false, breathAmp: 2.4, rotBreathAmp: 0.25 },
  );

  const heroPop = spring({ frame: Math.max(0, f - 3), fps, config: { damping: 11, stiffness: 220, mass: 0.7 } });
  const brainT = clamp01(f / 34);
  const brainX = interpolate(brainT, [0, 1], [180, 960]);
  const bounceArc = Math.abs(Math.sin(brainT * Math.PI * 3.0)) * 165;
  const brainY = 470 - bounceArc;

  return (
    <AbsoluteFill style={{ backgroundColor: WF_COLORS.paperWarm, overflow: 'hidden' }}>
      <PaperSurface base={WF_COLORS.paperWarm} edge="#ADADAD" showMandala />

      <AbsoluteFill style={{ ...cam.cameraStyle }}>
        {/* Left Title & Metric cleanly clear of puppet hand */}
        <div style={{ position: 'absolute', left: 105, top: 72, maxWidth: 480 }}>
          <div style={{ fontFamily: 'Inter, system-ui, sans-serif', fontSize: 19, fontWeight: 800, letterSpacing: '0.16em', color: WF_COLORS.magenta }}>
            BLOCK ARRIVAL SPREAD
          </div>
          <FlyingKineticText
            text="-53% LATENCY"
            startFrame={2}
            mode="flyUpElastic"
            staggerFrames={1.1}
            floatAmp={1.8}
            style={{ marginTop: 4, fontFamily: 'Inter, system-ui, sans-serif', fontSize: 52, fontWeight: 900, color: WF_COLORS.inkDark }}
          />
          <div style={{ marginTop: 6, fontFamily: 'Inter, system-ui, sans-serif', fontSize: 20, fontWeight: 800, letterSpacing: '0.12em', color: '#475569' }}>
            388 → 181ms · MIT RLNC
          </div>
        </div>

        {/* Robotic Puppet Hand + Wires + Bouncing Magenta Brain + Gradient Bar Columns */}
        <svg width={1160} height={920} viewBox="0 0 1160 920" style={{ position: 'absolute', left: 80, top: 140, overflow: 'visible' }}>
          {/* Dangling dark robot cables from top (shifted cleanly right of header text) */}
          <path d="M 600 -150 Q 640 50 700 120" stroke="#1E1E22" strokeWidth={5} fill="none" />
          <path d="M 810 -150 Q 780 40 735 135" stroke="#1E1E22" strokeWidth={4} fill="none" />
          <path d="M 920 -150 Q 855 30 785 95" stroke="#1E1E22" strokeWidth={4} fill="none" />
          {/* Robotic hand silhouette */}
          <path d="M 675 -40 L 705 55 L 740 48 L 760 88 L 783 76 L 765 28 L 745 -40 Z" fill="#1E1E22" />

          {/* 6 Tall Charcoal Gradient Columns */}
          {[140, 290, 440, 590, 740, 890].map((cx, idx) => {
            const colH = 260 + (idx % 2 === 0 ? 55 : 15) + Math.sin(f * 0.25 + idx) * 20;
            return (
              <rect
                key={cx}
                x={cx}
                y={820 - colH}
                width={118}
                height={colH}
                rx={6}
                fill={idx % 2 === 0 ? '#272426' : '#353133'}
              />
            );
          })}

          {/* Bouncing Vivid Magenta Brain Motif */}
          <g transform={`translate(${brainX.toFixed(1)}, ${brainY.toFixed(1)})`}>
            <path
              d="M-38 8 C-56 -22 -24 -52 0 -40 C24 -52 56 -22 38 8 C46 28 20 42 4 32 C-14 44 -46 30 -38 8 Z"
              fill={WF_COLORS.magenta}
              stroke="#FFFFFF"
              strokeWidth={3}
            />
            <path d="M0 -34 V28 M-20 -16 C-8 -10 -12 4 -24 8 M20 -16 C8 -10 12 4 24 8" stroke="rgba(255,255,255,0.65)" strokeWidth={2.5} fill="none" strokeLinecap="round" />
          </g>
        </svg>

        {/* Hero Pose #4: Flash Sprint Dash */}
        <div
          style={{
            position: 'absolute',
            right: 135,
            bottom: 110,
            width: 540,
            height: 670,
            display: 'flex',
            flexDirection: 'column',
            alignItems: 'center',
            justifyContent: 'flex-end',
            transform: `translateY(${(interpolate(heroPop, [0, 1], [65, 0]) + Math.sin(f * 0.14) * 5).toFixed(1)}px) scale(${heroPop.toFixed(3)})`,
            opacity: clamp01(heroPop * 1.4),
          }}
        >
          <Img
            src={staticFile(WF_ASSETS.poses.flashSprintDash)}
            style={{ height: 585, width: 'auto', maxWidth: '100%', objectFit: 'contain', filter: 'drop-shadow(0 20px 30px rgba(0,0,0,0.3))' }}
          />
          <div style={{ marginTop: 14, padding: '8px 22px', borderRadius: 999, backgroundColor: WF_COLORS.inkDark, fontFamily: 'Inter, system-ui, sans-serif', fontSize: 18, fontWeight: 800, color: '#FFFFFF', letterSpacing: '0.14em' }}>
            FLASH · +16% MEV BID UPLIFT
          </div>
        </div>

        <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{ position: 'absolute', inset: 0, pointerEvents: 'none' }}>
          <LaserSplineStroke d="M 120 820 Q 920 680 1820 340" length={1850} progress={(f - 28) / 10} color="#1E232A" glow={false} coreWidth={10} />
        </svg>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// ============================================================================
// BEAT 7A (296–340f): Dark Charcoal 4 Cascading 8-Handle Bounding Boxes (Expression -> Identity)
// ============================================================================
export const WfBeat7CascadeCards: React.FC = () => {
  const f = useCurrentFrame(); // local 0..43
  const { fps } = useVideoConfig();

  const cam = useIosCamera(
    [
      { f: 0, x: 90, y: 20, zoom: 1.04, rz: -1.6 },
      { f: 16, x: 0, y: 0, zoom: 1.14, rz: 0.4, ease: 'easeOutExpo' },
      { f: 34, x: -50, y: -15, zoom: 1.08, rz: 1.6, ease: 'easeInOutQuart' },
      { f: 43, x: -240, y: 0, zoom: 1.18, rz: 2.5, ease: 'easeInExpo' },
    ],
    { autoBlur: false, breathAmp: 2.2, rotBreathAmp: 0.25 },
  );

  const cascadeCards = [
    { keyword: 'Expression', metric: 'OPTIMUM · mump2p LIVE', pose: WF_ASSETS.poses.optimumNoirWatch, grad: 'linear-gradient(145deg, #0F172A, #1D4ED8)', trigger: 0 },
    { keyword: 'Creativity', metric: 'SUNDAY · 1.4M+ ETH', pose: WF_ASSETS.poses.sundayCoatGogglesTip, grad: 'linear-gradient(145deg, #3B0D14, #991B1B)', trigger: 11 },
    { keyword: 'Curiosity', metric: 'SOROS · $3.4B+ TVB', pose: WF_ASSETS.poses.sorosPeaceGourd, grad: 'linear-gradient(145deg, #1E1B4B, #3F6EC8)', trigger: 22 },
    { keyword: 'Identity', metric: 'FLASH · -53% SPREAD', pose: WF_ASSETS.poses.flashHypeFist, grad: 'linear-gradient(145deg, #2D1609, #B45309)', trigger: 32 },
  ] as const;

  const activeIdx = f >= 32 ? 3 : f >= 22 ? 2 : f >= 11 ? 1 : 0;
  const activeCard = cascadeCards[activeIdx];

  return (
    <AbsoluteFill style={{ backgroundColor: WF_COLORS.charcoalC, overflow: 'hidden' }}>
      <CharcoalSurface base={WF_COLORS.charcoalC} />

      <AbsoluteFill style={{ justifyContent: 'center', alignItems: 'center', ...cam.cameraStyle }}>
        <div style={{ position: 'relative', width: 1320, height: 760 }}>
          {cascadeCards.map((c, idx) => {
            if (f < c.trigger) return null;
            const localF = f - c.trigger;
            const pop = spring({ frame: localF, fps, config: { damping: 10, stiffness: 250, mass: 0.65 } });
            const popTilt = interpolate(clamp01(localF / 10), [0, 1], [idx % 2 === 0 ? -9 : 9, 0]);
            const danceRot = Math.sin(localF * 0.38 + idx * 1.4) * 3.4 + popTilt;
            const danceBob = -Math.abs(Math.sin(localF * 0.44 + idx)) * 8;
            const danceScale = 1 + Math.sin(localF * 0.32 + idx) * 0.03;
            const lx = 150 + idx * 96;
            const ty = 135 + idx * 52;
            return (
              <div
                key={c.keyword}
                style={{
                  position: 'absolute',
                  left: lx,
                  top: ty,
                  zIndex: idx + 1,
                  transform: `scale(${pop.toFixed(3)})`,
                  opacity: clamp01(pop * 1.4),
                }}
              >
                <DashedWireframeBox width={300} height={300} darkTheme handles>
                  <div
                    style={{
                      width: '100%',
                      height: '100%',
                      borderRadius: 8,
                      paddingTop: 6,
                      background: c.grad,
                      overflow: 'hidden',
                      display: 'flex',
                      justifyContent: 'center',
                      alignItems: 'flex-end',
                    }}
                  >
                    <Img
                      src={staticFile(c.pose)}
                      style={{
                        height: '90%',
                        width: 'auto',
                        maxWidth: '92%',
                        objectFit: 'contain',
                        transformOrigin: '50% 88%',
                        transform: `translateY(${danceBob.toFixed(1)}px) rotate(${danceRot.toFixed(2)}deg) scale(${danceScale.toFixed(3)})`,
                      }}
                    />
                  </div>
                </DashedWireframeBox>
              </div>
            );
          })}

          {/* Dynamic Editorial Keyword + Sub-metric Cleanly Clear of Mascot Faces */}
          <div style={{ position: 'absolute', left: 785, top: 285, zIndex: 20 }}>
            <FlyingKineticText
              key={activeCard.keyword}
              text={activeCard.keyword}
              startFrame={activeCard.trigger}
              mode="flyUpElastic"
              staggerFrames={0.9}
              floatAmp={2.2}
              style={{
                fontFamily: 'Inter, system-ui, sans-serif',
                fontSize: 82,
                fontWeight: 900,
                color: '#FFFFFF',
                letterSpacing: '-0.03em',
                textShadow: '0 10px 30px rgba(0,0,0,0.85)',
              }}
            />
            <div style={{ marginTop: 10, padding: '8px 20px', borderRadius: 999, backgroundColor: 'rgba(0,0,0,0.78)', border: '1px solid rgba(255,255,255,0.24)', display: 'inline-block', fontFamily: 'Inter, system-ui, sans-serif', fontSize: 17, fontWeight: 800, color: '#BAE6FD', letterSpacing: '0.14em' }}>
              {activeCard.metric}
            </div>
          </div>
        </div>

        <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{ position: 'absolute', inset: 0, pointerEvents: 'none', zIndex: 30 }}>
          <LaserSplineStroke d="M 1050 220 Q 1340 420 1220 760" length={760} progress={(f - 36) / 8} color="#FFFFFF" glow={false} coreWidth={7} />
        </svg>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// ============================================================================
// BEAT 7B (340–378f): 3-Panel Skewed Diorama Triptych (Cloud/Ochre/Indigo + Un-Skewed Heroes)
// ============================================================================
export const WfBeat7Triptych: React.FC = () => {
  const f = useCurrentFrame(); // local 0..37

  const cam = useIosCamera(
    [
      { f: 0, x: -160, y: 0, zoom: 1.05, rz: -2.0 },
      { f: 20, x: 0, y: 0, zoom: 1.12, rz: 0.6, ease: 'easeOutExpo' },
      { f: 37, x: -240, y: 0, zoom: 1.18, rz: 2.2, ease: 'easeInExpo' },
    ],
    { autoBlur: false, breathAmp: 2.2, rotBreathAmp: 0.25 },
  );

  const glideX = interpolate(applyEase(clamp01(f / 26), 'easeOutExpo'), [0, 1], [680, 0]);
  const exitX = f >= 31 ? interpolate(applyEase(clamp01((f - 31) / 6), 'easeInExpo'), [0, 1], [0, -1420]) : 0;
  const isWhipExit = f >= 32;

  const panels = [
    { bg: WF_COLORS.skyBlue, pose: WF_ASSETS.poses.optimumDjHype, title: 'OPTIMUM', sub: 'mump2p Mainnet', badgeBg: 'rgba(15,23,42,0.84)', kind: 'sky' as const },
    { bg: WF_COLORS.ochre, pose: WF_ASSETS.poses.sundayCoatStrideLeap, title: 'SUNDAY', sub: WF_OPTIMUM_COPY.foundersShort, badgeBg: 'rgba(17,17,21,0.84)', kind: 'ochre' as const },
    { bg: WF_COLORS.indigo, pose: WF_ASSETS.poses.sorosAirSpinSlash, title: 'SOROS', sub: WF_OPTIMUM_COPY.teamShort, badgeBg: 'rgba(0,0,0,0.84)', kind: 'indigo' as const },
  ] as const;

  const panelMotion = (idx: number) => {
    if (idx === 0) {
      const y = -Math.abs(Math.sin(f * 0.42)) * 9;
      const rot = Math.sin(f * 0.34) * 3.0;
      return `translateY(${y.toFixed(1)}px) rotate(${rot.toFixed(2)}deg)`;
    }
    if (idx === 1) {
      const x = Math.sin(f * 0.25) * -8;
      const y = -10 + Math.sin(f * 0.42) * 9;
      const rot = -3.0 + Math.cos(f * 0.36) * 3.4;
      return `translate(${x.toFixed(1)}px, ${y.toFixed(1)}px) rotate(${rot.toFixed(2)}deg)`;
    }
    const x = Math.cos(f * 0.28) * 9;
    const y = -8 + Math.cos(f * 0.38) * 10;
    const rot = Math.sin(f * 0.32) * 4.0;
    return `translate(${x.toFixed(1)}px, ${y.toFixed(1)}px) rotate(${rot.toFixed(2)}deg)`;
  };

  return (
    <AbsoluteFill style={{ backgroundColor: WF_COLORS.charcoalC, overflow: 'hidden' }}>
      <CharcoalSurface base={WF_COLORS.charcoalC} />

      <AbsoluteFill style={{ justifyContent: 'center', alignItems: 'center', ...cam.cameraStyle, filter: isWhipExit ? 'url(#cin-blur-x-heavy)' : undefined }}>
        <div
          style={{
            display: 'flex',
            transform: `translateX(${(glideX + exitX).toFixed(1)}px)`,
            filter: 'drop-shadow(0 32px 64px rgba(0,0,0,0.65))',
          }}
        >
          {panels.map((p, idx) => (
            <div
              key={p.title}
              style={{
                width: 430,
                height: 600,
                marginLeft: idx === 0 ? 0 : -60,
                backgroundColor: p.bg,
                clipPath: 'polygon(14% 0%, 100% 0%, 86% 100%, 0% 100%)',
                position: 'relative',
                overflow: 'hidden',
              }}
            >
              {/* Stylized Background Motifs Matching 7.mp4 Panels */}
              {p.kind === 'sky' && (
                <>
                  <div style={{ position: 'absolute', left: 30, top: 68, width: 290, height: 86, borderRadius: 999, backgroundColor: 'rgba(255,255,255,0.92)' }} />
                  <div style={{ position: 'absolute', right: 20, bottom: 75, width: 280, height: 90, borderRadius: 999, backgroundColor: 'rgba(255,255,255,0.9)' }} />
                </>
              )}
              {p.kind === 'ochre' && (
                <svg width={430} height={600} viewBox="0 0 430 600" style={{ position: 'absolute', inset: 0 }}>
                  <polygon points="430,0 295,85 430,125" fill="#4D7C0F" />
                  <polygon points="430,90 320,160 430,185" fill="#65A30D" />
                  <polygon points="0,560 175,470 270,600" fill="#4D7C0F" />
                  <polygon points="145,600 320,490 430,600" fill="#65A30D" />
                </svg>
              )}
              {p.kind === 'indigo' && (
                <svg width={430} height={600} viewBox="0 0 430 600" style={{ position: 'absolute', inset: 0 }}>
                  <rect x={0} y={450} width={430} height={150} fill="#090826" />
                  <rect x={85} y={140} width={22} height={320} fill="#090826" />
                  <line x1={0} y1={170} x2={430} y2={155} stroke="#090826" strokeWidth={5} />
                </svg>
              )}

              {/* Upright inner frame safely inside polygon(14% 0, 100% 0, 86% 100%, 0 100%) */}
              <div
                style={{
                  position: 'absolute',
                  inset: 0,
                  display: 'flex',
                  flexDirection: 'column',
                  justifyContent: 'space-between',
                  alignItems: 'center',
                  padding: '26px 46px 26px 56px',
                }}
              >
                <div style={{ marginLeft: 16, maxWidth: 295, padding: '7px 14px', borderRadius: 999, backgroundColor: p.badgeBg, fontFamily: 'Inter, system-ui, sans-serif', fontSize: 13.5, fontWeight: 800, color: '#FFFFFF', letterSpacing: '0.08em', textAlign: 'center' }}>
                  {p.title} · {p.sub}
                </div>
                <Img
                  src={staticFile(p.pose)}
                  style={{
                    marginRight: p.kind === 'indigo' ? 0 : 10,
                    marginLeft: p.kind === 'indigo' ? 6 : 0,
                    height: p.kind === 'indigo' ? 362 : p.kind === 'ochre' ? 390 : 405,
                    width: 'auto',
                    maxWidth: p.kind === 'indigo' ? '86%' : '90%',
                    objectFit: 'contain',
                    transformOrigin: '50% 80%',
                    transform: panelMotion(idx),
                    filter: 'drop-shadow(0 16px 24px rgba(0,0,0,0.45))',
                  }}
                />
              </div>
            </div>
          ))}
        </div>

        <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{ position: 'absolute', inset: 0, pointerEvents: 'none' }}>
          <LaserSplineStroke d="M 100 540 C 640 460, 1280 620, 1840 490" length={1860} progress={(f - 30) / 8} color="#FFFFFF" glow={false} coreWidth={7} />
        </svg>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// ============================================================================
// BEAT 8 (378–419f): Minimal Light Paper Seeds + Approaching Right Eclipse
// ============================================================================
export const WfBeat8EclipseSeeds: React.FC = () => {
  const f = useCurrentFrame(); // local 0..40
  const cam = useIosCamera(
    [
      { f: 0, x: 40, y: 0, zoom: 1.02, rz: 0 },
      { f: 40, x: -65, y: 0, zoom: 1.14, rz: 0.8, ease: 'easeInOutQuart' },
    ],
    { autoBlur: false, breathAmp: 2.0, rotBreathAmp: 0.2 },
  );

  const eclipseShift = interpolate(applyEase(clamp01(f / 40), 'easeInOutQuart'), [0, 1], [-680, -160]);
  const emberOp = f >= 24 ? clamp01((f - 24) / 14) : 0;

  return (
    <AbsoluteFill style={{ backgroundColor: WF_COLORS.paperMuted, overflow: 'hidden' }}>
      <PaperSurface base={WF_COLORS.paperMuted} edge="#9E9E9E" />

      <AbsoluteFill style={{ ...cam.cameraStyle }}>
        <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{ position: 'absolute', inset: 0 }}>
          {/* Orbiting tracking circles around polygonal pebble dots */}
          <g transform={`translate(${(520 + Math.sin(f * 0.1) * 14).toFixed(1)}, ${(360 + Math.cos(f * 0.12) * 10).toFixed(1)})`}>
            <circle r={48} fill="none" stroke="rgba(30,35,42,0.35)" strokeWidth={1.6} strokeDasharray="6 5" />
            <polygon points="-16,-8 4,-20 18,-4 10,16 -12,14" fill="#18181B" />
          </g>
          <g transform={`translate(${(720 + Math.cos(f * 0.11) * 12).toFixed(1)}, ${(590 + Math.sin(f * 0.09) * 12).toFixed(1)})`}>
            <circle r={34} fill="none" stroke="rgba(30,35,42,0.55)" strokeWidth={2.0} />
            <polygon points="-10,-6 6,-12 12,4 -4,11" fill="#18181B" />
          </g>
          <g transform={`translate(${(940 - f * 1.4).toFixed(1)}, 470)`}>
            <polygon points="-11,-7 8,-10 11,8 -6,11" fill="#18181B" />
          </g>
        </svg>

        <div style={{ position: 'absolute', left: 235, bottom: 130, fontFamily: 'Inter, system-ui, sans-serif', fontSize: 19, fontWeight: 700, letterSpacing: '0.2em', color: 'rgba(30,35,42,0.72)' }}>
          {WF_OPTIMUM_COPY.seedTag}
        </div>
      </AbsoluteFill>

      {/* Soft Dark Radial Eclipse Approaching From Right (creamy penumbra feathering) */}
      <div
        style={{
          position: 'absolute',
          right: eclipseShift,
          top: '50%',
          transform: 'translateY(-50%)',
          width: 1260,
          height: 1260,
          borderRadius: '50%',
          background: 'radial-gradient(closest-side, #181314 0%, #2B2222 42%, rgba(100,58,47,0.72) 64%, rgba(150,125,119,0.22) 84%, rgba(150,125,119,0) 100%)',
          display: 'flex',
          justifyContent: 'center',
          alignItems: 'center',
          pointerEvents: 'none',
        }}
      >
        {emberOp > 0.01 && (
          <div style={{ opacity: emberOp * 0.85, filter: 'drop-shadow(0 0 22px #EF4444)' }}>
            <OptimumTrueMark width={110} variant="neon" strokeColor={WF_COLORS.crimson} strokeWidth={18} />
          </div>
        )}
      </div>
    </AbsoluteFill>
  );
};

// ============================================================================
// BEAT 9 (419–458f): Split Eclipse Penumbra -> Glowing Thermal OptimumTrueMark -> White Slash
// ============================================================================
export const WfBeat9ThermalEmber: React.FC = () => {
  const f = useCurrentFrame(); // local 0..38
  const cam = useIosCamera(
    [
      { f: 0, x: 0, y: 0, zoom: 1.03, rz: 0 },
      { f: 38, x: -70, y: 0, zoom: 1.24, rz: 0.6, ease: 'easeInExpo' },
    ],
    { autoBlur: false, breathAmp: 2.0, rotBreathAmp: 0.2 },
  );

  const isCrimsonShift = f >= 25;
  const emberColor = isCrimsonShift ? WF_COLORS.crimson : WF_COLORS.thermalAmber;
  const pulse = 1 + Math.sin(f * 0.45) * 0.06;

  return (
    <AbsoluteFill style={{ backgroundColor: WF_COLORS.paperEdge, overflow: 'hidden' }}>
      <PaperSurface base={WF_COLORS.paperEdge} edge="#8A746E" />

      <AbsoluteFill style={{ ...cam.cameraStyle }}>
        {/* Giant Dark Radial Eclipse Sphere on Right Two-Thirds (creamy shadow feathering) */}
        <div
          style={{
            position: 'absolute',
            right: -140,
            top: '50%',
            transform: 'translateY(-50%)',
            width: 1620,
            height: 1620,
            borderRadius: '50%',
            background: 'radial-gradient(closest-side, #140F10 0%, #2B2222 42%, rgba(100,58,47,0.72) 64%, rgba(150,125,119,0.22) 84%, rgba(150,125,119,0) 100%)',
            display: 'flex',
            flexDirection: 'column',
            justifyContent: 'center',
            alignItems: 'center',
            gap: 26,
          }}
        >
          <div
            style={{
              transform: `scale(${pulse.toFixed(3)})`,
              filter: `drop-shadow(0 0 28px ${emberColor}) drop-shadow(0 0 12px ${WF_COLORS.neonGreen})`,
            }}
          >
            <OptimumTrueMark width={260} variant="neon" strokeColor={emberColor} strokeWidth={16} />
          </div>
          <Img src={staticFile(WF_ASSETS.wordmarkWhite)} style={{ height: 46, width: 'auto', objectFit: 'contain', opacity: 0.9 }} />
          <div style={{ fontFamily: 'Inter, system-ui, sans-serif', fontSize: 18, fontWeight: 700, letterSpacing: '0.24em', color: '#FDE68A', opacity: 0.85 }}>
            {WF_OPTIMUM_COPY.domain} · MIT RLNC
          </div>
        </div>

        {/* Closing White Arc Slash into Beat 10 Void */}
        <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{ position: 'absolute', inset: 0, pointerEvents: 'none' }}>
          <LaserSplineStroke d="M 760 660 Q 1080 610 1320 480" length={700} progress={(f - 30) / 8} color="#FFFFFF" glow={false} coreWidth={7} />
        </svg>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// ============================================================================
// BEAT 10 (458–517f): Clean Pure Black Void Hold Synced to Piano Ending
// ============================================================================
export const WfBeat10BlackHold: React.FC = () => (
  <AbsoluteFill style={{ backgroundColor: WF_COLORS.voidBlack }} />
);

/** Subtle edge exposure flash strictly at polarity transitions (auto-off on Beat 8–10) */
export const WfPolarityOverlay: React.FC = () => {
  const f = useCurrentFrame();
  if (f >= WF_BEATS.b8EclipseSeeds.start) return null;
  const cuts = [
    WF_BEATS.b3StarEye.start,
    WF_BEATS.b4MusicStaff.start,
    WF_BEATS.b5SplineIcons.start,
    WF_BEATS.b6BrainPillars.start,
    WF_BEATS.b7CascadeCards.start,
  ];
  let flash = 0;
  for (const c of cuts) {
    const d = Math.abs(f - c);
    if (d <= 2) flash = Math.max(flash, interpolate(d, [0, 2], [0.12, 0]));
  }
  return flash > 0.01 ? (
    <AbsoluteFill style={{ backgroundColor: '#FFFFFF', opacity: flash.toFixed(3), pointerEvents: 'none', zIndex: 90 }} />
  ) : null;
};
