// =============================================================================
// OPTIMUM Y2K POP-ARCADE 9:16 PIXEL FONT (7x7), CURSORS & 2D MICRO-WORLD KIT V2
// Studio-Polished: Crisp 7x7 Arcade Font, True 2.5D MS-Paint Collage w/ Real Icons,
// Luminous Pastel-Cosmic Risograph, Diagonal Z-Weaving Ribbons & High-Contrast Sunburst
// =============================================================================

export const W = 1080;
export const H = 1920;

export const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
export const lerp = (a, b, t) => a + (b - a) * t;
export const smoothstep = (a, b, x) => {
  const t = clamp((x - a) / (b - a));
  return t * t * (3 - 2 * t);
};
export const easeOutCubic = (x) => 1 - Math.pow(1 - clamp(x), 3);
export const easeInOutCubic = (x) => {
  const t = clamp(x);
  return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
};
export const easeOutBack = (x) => {
  const c1 = 1.70158, c3 = c1 + 1, t = clamp(x);
  return 1 + c3 * Math.pow(t - 1, 3) + c1 * Math.pow(t - 1, 2);
};

export function roundRectPath(ctx, x, y, w, h, r) {
  const rr = Math.min(r, w * 0.5, h * 0.5);
  ctx.beginPath();
  ctx.moveTo(x + rr, y);
  ctx.lineTo(x + w - rr, y);
  ctx.quadraticCurveTo(x + w, y, x + w, y + rr);
  ctx.lineTo(x + w, y + h - rr);
  ctx.quadraticCurveTo(x + w, y + h, x + w - rr, y + h);
  ctx.lineTo(x + rr, y + h);
  ctx.quadraticCurveTo(x, y + h, x, y + h - rr);
  ctx.lineTo(x, y + rr);
  ctx.quadraticCurveTo(x, y, x + rr, y);
  ctx.closePath();
}

export function drawCover(ctx, img, dx, dy, dw, dh, alignY = 0.25, alignX = 0.5, zoom = 1.0) {
  const iw = img.naturalWidth || img.width;
  const ih = img.naturalHeight || img.height;
  const sc = Math.max(dw / iw, dh / ih) * zoom;
  const sw = dw / sc, sh = dh / sc;
  const sx = Math.max(0, Math.min(iw - sw, (iw - sw) * alignX));
  const sy = Math.max(0, Math.min(ih - sh, (ih - sh) * alignY));
  ctx.drawImage(img, sx, sy, sw, sh, dx, dy, dw, dh);
}

export function drawSmoothGlow(ctx, cx, cy, radius, r, g, b, peakAlpha) {
  const grad = ctx.createRadialGradient(cx, cy, 0, cx, cy, radius);
  grad.addColorStop(0.0, `rgba(${r},${g},${b},${peakAlpha.toFixed(3)})`);
  grad.addColorStop(0.32, `rgba(${r},${g},${b},${(peakAlpha * 0.58).toFixed(3)})`);
  grad.addColorStop(0.68, `rgba(${r},${g},${b},${(peakAlpha * 0.16).toFixed(3)})`);
  grad.addColorStop(1.0, `rgba(${r},${g},${b},0)`);
  ctx.fillStyle = grad;
  ctx.beginPath();
  ctx.arc(cx, cy, radius, 0, Math.PI * 2);
  ctx.fill();
}

// =============================================================================
// 1. RAZOR-SHARP 7x7 CHUNKY ARCADE PIXEL FONT (UNMISTAKABLE W, N, M, L, K, E, A!)
// =============================================================================
const FONT_7X7 = {
  A: ['0011100','0110110','1100011','1111111','1100011','1100011','1100011'],
  B: ['1111110','1100011','1100011','1111110','1100011','1100011','1111110'],
  C: ['0111110','1100011','1100000','1100000','1100000','1100011','0111110'],
  D: ['1111100','1100110','1100011','1100011','1100011','1100110','1111100'],
  E: ['1111111','1100000','1100000','1111110','1100000','1100000','1111111'],
  F: ['1111111','1100000','1100000','1111110','1100000','1100000','1100000'],
  G: ['0111110','1100011','1100000','1101111','1100011','1100011','0111110'],
  H: ['1100011','1100011','1100011','1111111','1100011','1100011','1100011'],
  I: ['0111110','0001100','0001100','0001100','0001100','0001100','0111110'],
  J: ['0011111','0000110','0000110','0000110','1100110','1100110','0111100'],
  K: ['1100011','1100110','1101100','1111000','1101100','1100110','1100011'],
  L: ['1100000','1100000','1100000','1100000','1100000','1100000','1111111'],
  M: ['1100011','1110111','1111111','1101011','1100011','1100011','1100011'],
  N: ['1100011','1110011','1111011','1101111','1100111','1100011','1100011'],
  O: ['0111110','1100011','1100011','1100011','1100011','1100011','0111110'],
  P: ['1111110','1100011','1100011','1111110','1100000','1100000','1100000'],
  Q: ['0111110','1100011','1100011','1100011','1101011','1100110','0111101'],
  R: ['1111110','1100011','1100011','1111110','1101100','1100110','1100011'],
  S: ['0111111','1100000','1100000','0111110','0000011','0000011','1111110'],
  T: ['1111111','0011100','0011100','0011100','0011100','0011100','0011100'],
  U: ['1100011','1100011','1100011','1100011','1100011','1100011','0111110'],
  V: ['1100011','1100011','1100011','1100011','0110110','0011100','0001000'],
  W: ['1100011','1100011','1100011','1101011','1111111','0110110','0100010'],
  X: ['1100011','0110110','0011100','0011100','0110110','1100011','1100011'],
  Y: ['1100011','0110110','0011100','0011100','0011100','0011100','0011100'],
  Z: ['1111111','0000110','0001100','0011000','0110000','1100000','1111111'],
  '0': ['0111110','1100111','1101011','1101011','1110011','1100011','0111110'],
  '1': ['0011100','0111100','0001100','0001100','0001100','0001100','0111110'],
  '2': ['0111110','1100011','0000011','0011110','0110000','1100000','1111111'],
  '3': ['0111110','1100011','0000011','0011110','0000011','1100011','0111110'],
  '4': ['1100011','1100011','1100011','1111111','0000011','0000011','0000011'],
  '5': ['1111111','1100000','1111110','0000011','0000011','1100011','0111110'],
  '6': ['0111110','1100000','1111110','1100011','1100011','1100011','0111110'],
  '7': ['1111111','0000011','0000110','0001100','0011000','0011000','0011000'],
  '8': ['0111110','1100011','1100011','0111110','1100011','1100011','0111110'],
  '9': ['0111110','1100011','1100011','0111111','0000011','1100011','0111110'],
  '!': ['0011100','0011100','0011100','0011100','0011100','0000000','0011100'],
  '?': ['0111110','1100011','0000110','0001100','0001100','0000000','0001100'],
  '-': ['0000000','0000000','0000000','1111111','0000000','0000000','0000000'],
  '+': ['0000000','0001000','0001000','0111110','0001000','0001000','0000000'],
  '.': ['0000000','0000000','0000000','0000000','0000000','0011000','0011000'],
  ' ': ['0000000','0000000','0000000','0000000','0000000','0000000','0000000'],
};

export function measurePixelText(text, px, gapPx = Math.round(px * 1.55)) {
  const s = text.toUpperCase();
  return s.length * (7 * px + gapPx) - gapPx;
}

export function drawPixelText(ctx, text, cx, cy, px, opts = {}) {
  const {
    fill = '#FFFFFF',
    colors = null,
    outline = '#111111',
    outlinePx = Math.max(2, Math.round(px * 0.42)),
    extrudeX = 0,
    extrudeY = 0,
    extrudeSteps = 0,
    extrudeColor = '#111111',
    gapPx = Math.round(px * 1.65),
    glowColor = null,
    glowBlur = 0,
    align = 'center',
  } = opts;

  const str = text.toUpperCase();
  const charW = 7 * px;
  const totalW = str.length * (charW + gapPx) - gapPx;
  const totalH = 7 * px;
  const startX = align === 'left' ? cx : (align === 'right' ? cx - totalW : cx - totalW * 0.5);
  const startY = cy - totalH * 0.5;

  // Pass 1: 3D Block Extrusion shadow steps
  if (extrudeSteps > 0) {
    ctx.fillStyle = extrudeColor;
    for (let st = extrudeSteps; st >= 1; st--) {
      const ox = (extrudeX * st) / extrudeSteps;
      const oy = (extrudeY * st) / extrudeSteps;
      for (let i = 0; i < str.length; i++) {
        const glyph = FONT_7X7[str[i]] || FONT_7X7[' '];
        const gx = startX + i * (charW + gapPx) + ox;
        for (let r = 0; r < 7; r++) {
          for (let c = 0; c < 7; c++) {
            if (glyph[r][c] === '1') {
              ctx.fillRect(
                gx + c * px - outlinePx,
                startY + r * px + oy - outlinePx,
                px + outlinePx * 2,
                px + outlinePx * 2
              );
            }
          }
        }
      }
    }
  }

  // Pass 2: Crisp stepped pixel outline
  if (outline && outlinePx > 0) {
    ctx.fillStyle = outline;
    for (let i = 0; i < str.length; i++) {
      const glyph = FONT_7X7[str[i]] || FONT_7X7[' '];
      const gx = startX + i * (charW + gapPx);
      for (let r = 0; r < 7; r++) {
        for (let c = 0; c < 7; c++) {
          if (glyph[r][c] === '1') {
            ctx.fillRect(
              gx + c * px - outlinePx,
              startY + r * px - outlinePx,
              px + outlinePx * 2,
              px + outlinePx * 2
            );
          }
        }
      }
    }
  }

  // Pass 3: Luminous foreground pixel fill
  ctx.save();
  if (glowColor && glowBlur > 0) {
    ctx.shadowColor = glowColor;
    ctx.shadowBlur = glowBlur;
  }
  for (let i = 0; i < str.length; i++) {
    const glyph = FONT_7X7[str[i]] || FONT_7X7[' '];
    const gx = startX + i * (charW + gapPx);
    ctx.fillStyle = colors ? colors[i % colors.length] : fill;
    for (let r = 0; r < 7; r++) {
      for (let c = 0; c < 7; c++) {
        if (glyph[r][c] === '1') {
          ctx.fillRect(gx + c * px, startY + r * px, px + 0.5, px + 0.5);
        }
      }
    }
  }
  ctx.restore();
}

// =============================================================================
// 2. CLASSIC Y2K OS ARROW CURSOR & PIXEL HAND POINTER (w/ optional DoF blur & glow!)
// =============================================================================
export function drawArrowCursor(ctx, x, y, scale = 1.0, rot = 0, fill = '#111111', stroke = '#FFFFFF', blurPx = 0, glowCol = null) {
  ctx.save();
  if (blurPx > 0) ctx.filter = `blur(${blurPx}px)`;
  ctx.translate(x, y);
  ctx.rotate(rot);
  ctx.scale(scale, scale);
  ctx.shadowColor = glowCol || 'rgba(0,0,0,0.48)';
  ctx.shadowBlur = glowCol ? 32 : 14;
  ctx.shadowOffsetY = glowCol ? 0 : 6;
  ctx.beginPath();
  ctx.moveTo(0, 0);
  ctx.lineTo(0, 88);
  ctx.lineTo(22, 68);
  ctx.lineTo(38, 102);
  ctx.lineTo(54, 94);
  ctx.lineTo(38, 62);
  ctx.lineTo(66, 62);
  ctx.closePath();
  ctx.fillStyle = fill;
  ctx.fill();
  ctx.shadowBlur = 0;
  ctx.lineWidth = 6;
  ctx.lineJoin = 'miter';
  ctx.strokeStyle = stroke;
  ctx.stroke();
  ctx.restore();
}

export function drawPixelHandCursor(ctx, x, y, scale = 1.0, rot = 0) {
  ctx.save();
  ctx.translate(x, y);
  ctx.rotate(rot);
  ctx.scale(scale, scale);
  const p = 9;
  const grid = [
    '0001100000',
    '0012210000',
    '0012210000',
    '0012211100',
    '0012212211',
    '1112212212',
    '1222222222',
    '1222222221',
    '0122222221',
    '0012222210',
    '0012222210',
    '0011111110',
  ];
  for (let r = 0; r < grid.length; r++) {
    for (let c = 0; c < grid[r].length; c++) {
      const ch = grid[r][c];
      if (ch === '0') continue;
      ctx.fillStyle = ch === '1' ? '#111111' : '#FFFFFF';
      ctx.fillRect(c * p, r * p, p + 0.5, p + 0.5);
    }
  }
  ctx.restore();
}

// =============================================================================
// 3. ORDERED BAYER 4x4 MAGENTA/WHITE HALFTONE PORTRAIT (FOR MS-PAINT #05/#15)
// =============================================================================
export function createHalftonePortraitCanvas(img, w = 440, h = 440, alignY = 0.22) {
  const c = document.createElement('canvas');
  c.width = w; c.height = h;
  const ctx = c.getContext('2d');
  drawCover(ctx, img, 0, 0, w, h, alignY, 0.5, 1.08);

  const id = ctx.getImageData(0, 0, w, h);
  const d = id.data;
  const bayer = [
    [ 0,  8,  2, 10],
    [12,  4, 14,  6],
    [ 3, 11,  1,  9],
    [15,  7, 13,  5],
  ];
  const cell = 3;
  for (let y = 0; y < h; y++) {
    for (let x = 0; x < w; x++) {
      const idx = (y * w + x) * 4;
      const lum = (0.299 * d[idx] + 0.587 * d[idx + 1] + 0.114 * d[idx + 2]) / 255;
      const contrast = clamp((lum - 0.5) * 1.45 + 0.52);
      const thr = (bayer[Math.floor(y / cell) % 4][Math.floor(x / cell) % 4] + 0.5) / 16.0;
      if (contrast > thr) {
        d[idx] = 252; d[idx + 1] = 246; d[idx + 2] = 254;
      } else {
        d[idx] = 214; d[idx + 1] = 22; d[idx + 2] = 154;
      }
      d[idx + 3] = 255;
    }
  }
  ctx.putImageData(id, 0, 0);
  return c;
}

// =============================================================================
// 4. LUMINOUS PASTEL-COSMIC PAPER-GRAIN POP-RISOGRAPH WORLD (#04 & #14)
// =============================================================================
export function drawRisographWorld(ctx, lt, label = 'right', isSecond = false) {
  // Bright luminous pastel-cobalt -> warm peach-cream -> sky blue cosmic Y2K wash!
  const bg = ctx.createLinearGradient(0, 0, W, H);
  bg.addColorStop(0.0, isSecond ? '#4E8EE8' : '#5EA4EA');
  bg.addColorStop(0.38, '#E7D5AE');
  bg.addColorStop(0.70, '#72B8EA');
  bg.addColorStop(1.0, '#3C7CE0');
  ctx.fillStyle = bg;
  ctx.fillRect(0, 0, W, H);

  // Soft nebula pastel glow pockets
  drawSmoothGlow(ctx, W * 0.25, H * 0.35, 520, 255, 240, 190, 0.52);
  drawSmoothGlow(ctx, W * 0.78, H * 0.65, 540, 255, 110, 210, 0.42);

  const u = easeOutCubic(clamp(lt / 0.42));

  // Dotted orbital motion arcs echoing 18.mp4!
  ctx.save();
  ctx.strokeStyle = 'rgba(255, 255, 255, 0.78)';
  ctx.lineWidth = 5;
  ctx.setLineDash([12, 16]);
  ctx.beginPath(); ctx.arc(540, 960, 440, 0.2, 4.8); ctx.stroke();
  ctx.beginPath(); ctx.arc(380, 1140, 310, -0.6, 2.8); ctx.stroke();
  ctx.setLineDash([]);
  ctx.restore();

  // Giant hot-magenta top semi-circle dropping in
  ctx.fillStyle = '#E622AD';
  ctx.beginPath();
  ctx.arc(W * 0.88, lerp(-260, 180, u), 430, 0, Math.PI * 2);
  ctx.fill();

  const drawPill = (x, y, w, h, col) => {
    ctx.save();
    ctx.shadowColor = 'rgba(25, 38, 86, 0.22)';
    ctx.shadowBlur = 24;
    ctx.fillStyle = col;
    roundRectPath(ctx, x, y, w, h, h * 0.5);
    ctx.fill();
    ctx.restore();
  };
  drawPill(lerp(-500, -80, u), 590, 560, 114, '#F5DB3B');
  drawPill(lerp(-780, -110, u), 742, 890, 214, '#E21FA8');
  drawPill(lerp(W + 120, 410, u), 984, 760, 152, '#4CC9FF');

  // Bold white sans pill label
  ctx.fillStyle = '#FFFFFF';
  ctx.font = '900 116px "Arial Black", Impact, sans-serif';
  ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
  ctx.fillText(label, lerp(180, 435, u), 850);

  // Rim-lit shaded pastel spheres along tracks
  const drawSphere = (cx, cy, r, cTop, cBot) => {
    ctx.save();
    ctx.shadowColor = 'rgba(18, 28, 68, 0.26)';
    ctx.shadowBlur = 24;
    const sg = ctx.createRadialGradient(cx - r * 0.32, cy - r * 0.34, r * 0.08, cx, cy, r);
    sg.addColorStop(0.0, '#FFFFFF');
    sg.addColorStop(0.28, cTop);
    sg.addColorStop(1.0, cBot);
    ctx.fillStyle = sg;
    ctx.beginPath(); ctx.arc(cx, cy, r, 0, Math.PI * 2); ctx.fill();
    ctx.restore();
  };
  drawSphere(lerp(180, 390, u), 648, 145, '#58D8FF', '#1C6CD6');
  drawSphere(lerp(880, 690, u), 925, 114, '#FBE448', '#2AAAE8');
  drawSphere(lerp(-60, 200, u), 1335, 220, '#F53FC4', '#92107C');

  // Glowing 8-point & 4-point starburst flares
  const drawStar = (cx, cy, rOut, rIn, rot, col) => {
    drawSmoothGlow(ctx, cx, cy, rOut * 1.4, 255, 255, 255, 0.55);
    ctx.save();
    ctx.translate(cx, cy);
    ctx.rotate(rot);
    ctx.fillStyle = col;
    ctx.beginPath();
    for (let i = 0; i < 16; i++) {
      const ang = (i * Math.PI) / 8;
      const rr = i % 2 === 0 ? rOut : rIn;
      const px = Math.cos(ang) * rr, py = Math.sin(ang) * rr;
      if (i === 0) ctx.moveTo(px, py); else ctx.lineTo(px, py);
    }
    ctx.closePath(); ctx.fill();
    ctx.restore();
  };
  drawStar(845, 1280, 146, 18, lt * 3.2, '#FFFFFF');
  drawStar(885, 345, 88, 12, -lt * 2.6, '#FFFFFF');
  drawStar(280, 1610, 74, 10, lt * 4.0, '#FEF08A');

  // Rich tactile risograph paper grain
  for (let i = 0; i < 9500; i++) {
    ctx.fillStyle = i % 2 ? 'rgba(255,255,255,0.11)' : 'rgba(28,38,76,0.09)';
    ctx.fillRect((i * 1013 + Math.floor(lt * 90)) % W, (i * 617 + Math.floor(lt * 70)) % H, 3, 3);
  }
}

// =============================================================================
// 5. TRUE 2.5D TILTED RETRO WEBCORE OS + MS-PAINT COLLAGE WITH REAL ICONS (#05/#15)
// =============================================================================
function drawPaintToolIcon(ctx, idx, x, y, sz) {
  ctx.save();
  ctx.translate(x + sz * 0.5, y + sz * 0.5);
  ctx.strokeStyle = '#831843';
  ctx.fillStyle = '#831843';
  ctx.lineWidth = 3;
  switch (idx) {
    case 0: // Dashed marquee box
      ctx.setLineDash([4, 3]); ctx.strokeRect(-14, -12, 28, 24); ctx.setLineDash([]); break;
    case 1: // Eraser
      ctx.rotate(-0.4); ctx.fillStyle = '#F472B6'; ctx.fillRect(-13, -7, 15, 14);
      ctx.fillStyle = '#FFFFFF'; ctx.fillRect(2, -7, 11, 14); ctx.strokeRect(-13, -7, 26, 14); break;
    case 2: // Paint bucket
      ctx.fillStyle = '#38BDF8'; ctx.fillRect(-12, -4, 18, 16); ctx.strokeRect(-12, -4, 18, 16);
      ctx.beginPath(); ctx.arc(10, 8, 5, 0, Math.PI * 2); ctx.fill(); break;
    case 3: // Eyedropper
      ctx.rotate(-0.75); ctx.fillRect(-14, -3, 20, 6); ctx.fillRect(6, -6, 7, 12); break;
    case 4: // Magnifier
      ctx.beginPath(); ctx.arc(-3, -3, 9, 0, Math.PI * 2); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(4, 4); ctx.lineTo(13, 13); ctx.stroke(); break;
    case 5: // Pencil
      ctx.rotate(-0.78); ctx.fillStyle = '#FACC15'; ctx.fillRect(-14, -4, 22, 8); ctx.strokeRect(-14, -4, 22, 8);
      ctx.fillStyle = '#111111'; ctx.beginPath(); ctx.moveTo(8, -4); ctx.lineTo(15, 0); ctx.lineTo(8, 4); ctx.fill(); break;
    case 6: // Brush
      ctx.rotate(-0.6); ctx.fillRect(-14, -2, 16, 4); ctx.beginPath(); ctx.arc(8, 0, 6, 0, Math.PI * 2); ctx.fill(); break;
    case 7: // Spray can
      ctx.fillRect(-4, -2, 12, 16);
      [[-12,-10],[-10,-4],[-14,-6],[-8,-12]].forEach(([dx,dy]) => ctx.fillRect(dx, dy, 3, 3)); break;
    case 8: // Text 'A'
      ctx.font = '900 28px Georgia, serif'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText('A', 0, 2); break;
    case 9: // Diagonal line
      ctx.lineWidth = 4; ctx.beginPath(); ctx.moveTo(-13, 12); ctx.lineTo(13, -12); ctx.stroke(); break;
    case 10: // Rectangle tool
      ctx.strokeRect(-13, -10, 26, 20); break;
    default: // Circle tool
      ctx.beginPath(); ctx.ellipse(0, 0, 13, 9, 0, 0, Math.PI * 2); ctx.stroke(); break;
  }
  ctx.restore();
}

export function drawWebcoreOSWorld(ctx, lt, halftoneCanvas, trackTitle = 'TWO - OPTIMUM', badgeName = 'DAVID') {
  // Bright sky-blue to pastel-pink retro OS grid with subtle 2.5D grid skew
  const bg = ctx.createLinearGradient(0, 0, 0, H);
  bg.addColorStop(0.0, '#72C6F8');
  bg.addColorStop(0.50, '#C6C4F8');
  bg.addColorStop(1.0, '#FBCFE8');
  ctx.fillStyle = bg;
  ctx.fillRect(0, 0, W, H);

  ctx.save();
  ctx.transform(1, -0.04, 0.04, 1, -20, 30);
  ctx.strokeStyle = 'rgba(255,255,255,0.72)';
  ctx.lineWidth = 3;
  for (let x = -120; x <= W + 160; x += 70) {
    ctx.beginPath(); ctx.moveTo(x, -120); ctx.lineTo(x, H + 120); ctx.stroke();
  }
  for (let y = -120; y <= H + 160; y += 70) {
    ctx.beginPath(); ctx.moveTo(-120, y); ctx.lineTo(W + 120, y); ctx.stroke();
  }
  ctx.restore();

  const u = easeOutCubic(clamp(lt / 0.28));

  // Main Pink MS-Paint OS Window with TRUE 2.5D Perspective Tilt & Floating Drop Shadow!
  ctx.save();
  ctx.translate(W * 0.51, 690);
  ctx.transform(0.96, -0.055, 0.045, 0.96, 0, 0);
  const scW = lerp(0.84, 1.0, u);
  ctx.scale(scW, scW);

  ctx.shadowColor = 'rgba(74, 4, 78, 0.42)';
  ctx.shadowBlur = 34;
  ctx.shadowOffsetX = 18;
  ctx.shadowOffsetY = 22;
  ctx.fillStyle = '#FBCFE8';
  ctx.fillRect(-430, -370, 860, 740);
  ctx.shadowBlur = 0; ctx.shadowOffsetX = 0; ctx.shadowOffsetY = 0;
  ctx.strokeStyle = '#9D174D'; ctx.lineWidth = 6;
  ctx.strokeRect(-430, -370, 860, 740);

  // Pink Title Bar
  const tb = ctx.createLinearGradient(-430, -370, 430, -370);
  tb.addColorStop(0, '#DB2777');
  tb.addColorStop(1, '#F472B6');
  ctx.fillStyle = tb;
  ctx.fillRect(-427, -367, 854, 60);
  ctx.fillStyle = '#FFFFFF';
  ctx.font = '900 28px Consolas, monospace';
  ctx.textAlign = 'left'; ctx.textBaseline = 'middle';
  ctx.fillText(`MS-PAINT.EXE  —  ${badgeName}  //  Right`, -406, -337);

  ['_', '□', 'X'].forEach((b, i) => {
    ctx.fillStyle = '#FCE7F3';
    ctx.fillRect(298 + i * 42, -357, 34, 38);
    ctx.strokeStyle = '#831843'; ctx.lineWidth = 3;
    ctx.strokeRect(298 + i * 42, -357, 34, 38);
    ctx.fillStyle = '#831843'; ctx.textAlign = 'center';
    ctx.font = '900 22px Consolas, monospace';
    ctx.fillText(b, 315 + i * 42, -337);
  });

  // Left 2x6 MS-Paint toolbar WITH 12 ACTUAL DRAWN TOOL ICONS!
  for (let r = 0; r < 6; r++) {
    for (let c = 0; c < 2; c++) {
      const tx = -410 + c * 60;
      const ty = -290 + r * 60;
      ctx.fillStyle = (r === 1 && c === 0) ? '#38BDF8' : '#FDF2F8';
      ctx.fillRect(tx, ty, 52, 52);
      ctx.strokeStyle = '#9D174D'; ctx.lineWidth = 3;
      ctx.strokeRect(tx, ty, 52, 52);
      drawPaintToolIcon(ctx, r * 2 + c, tx, ty, 52);
    }
  }

  // Cyan "right" UI pill button
  ctx.fillStyle = '#22D3EE';
  roundRectPath(ctx, -410, 96, 114, 52, 10);
  ctx.fill();
  ctx.strokeStyle = '#0E7490'; ctx.lineWidth = 4; ctx.stroke();
  ctx.fillStyle = '#083344'; ctx.font = '900 26px Consolas, monospace'; ctx.textAlign = 'center';
  ctx.fillText('right', -353, 123);

  // Inner Canvas with Magenta/White Halftone Portrait!
  ctx.fillStyle = '#FFFFFF';
  ctx.fillRect(-272, -292, 678, 634);
  ctx.strokeStyle = '#831843'; ctx.lineWidth = 5;
  ctx.strokeRect(-272, -292, 678, 634);
  if (halftoneCanvas) {
    ctx.drawImage(halftoneCanvas, -268, -288, 670, 626);
  }
  ctx.restore();

  // Floating 2.5D Tilted Glowing Pink Music Player at Bottom-Left!
  ctx.save();
  ctx.translate(390, 1515);
  ctx.transform(0.98, 0.045, -0.035, 0.98, 0, 0);
  ctx.shadowColor = 'rgba(219, 39, 119, 0.42)';
  ctx.shadowBlur = 30;
  ctx.shadowOffsetY = 14;
  const mpg = ctx.createLinearGradient(-320, -140, 320, 140);
  mpg.addColorStop(0, '#FDF2F8');
  mpg.addColorStop(1, '#FBCFE8');
  ctx.fillStyle = mpg;
  roundRectPath(ctx, -320, -140, 640, 280, 22);
  ctx.fill();
  ctx.shadowBlur = 0; ctx.shadowOffsetY = 0;
  ctx.strokeStyle = '#9D174D'; ctx.lineWidth = 6; ctx.stroke();

  ctx.fillStyle = '#EC4899';
  roundRectPath(ctx, -314, -134, 628, 52, 16); ctx.fill();
  ctx.fillStyle = '#FFFFFF'; ctx.font = '900 28px Consolas, monospace'; ctx.textAlign = 'left';
  ctx.fillText(`♪  ${trackTitle}`, -290, -100);

  // Pixel Red Heart icon
  ctx.fillStyle = '#E11D48';
  ctx.fillRect(-275, -52, 26, 26); ctx.fillRect(-223, -52, 26, 26);
  ctx.fillRect(-288, -26, 104, 34); ctx.fillRect(-269, 8, 66, 26); ctx.fillRect(-249, 34, 26, 20);
  ctx.fillStyle = '#FCE7F3'; roundRectPath(ctx, -152, -20, 415, 22, 11); ctx.fill();
  ctx.fillStyle = '#DB2777'; roundRectPath(ctx, -152, -20, 285, 22, 11); ctx.fill();
  ctx.fillStyle = '#831843'; ctx.font = '900 38px Consolas, monospace'; ctx.textAlign = 'center';
  ctx.fillText('⏮   ⏸   ⏭', 55, 62);
  ctx.restore();

  // Floating Y2K Pixel Desk Props: Retro Pixel Camera (top-left), Yellow Heart Note (right), Cassette & Pink X!
  // 1) Retro Pixel Camera (top-left)
  ctx.save();
  ctx.translate(155, 215);
  ctx.rotate(-0.14);
  ctx.fillStyle = '#1E293B'; roundRectPath(ctx, -78, -50, 156, 104, 14); ctx.fill();
  ctx.fillStyle = '#38BDF8'; ctx.fillRect(-52, -68, 48, 22);
  ctx.fillStyle = '#F8FAFC'; ctx.beginPath(); ctx.arc(4, 2, 34, 0, Math.PI * 2); ctx.fill();
  ctx.fillStyle = '#0F172A'; ctx.beginPath(); ctx.arc(4, 2, 22, 0, Math.PI * 2); ctx.fill();
  ctx.fillStyle = '#38F4FF'; ctx.beginPath(); ctx.arc(-4, -5, 7, 0, Math.PI * 2); ctx.fill();
  ctx.restore();

  // 2) Yellow Heart Sticky Note (mid-right)
  ctx.save();
  ctx.translate(905, 1345);
  ctx.rotate(0.12);
  ctx.shadowColor = 'rgba(0,0,0,0.28)'; ctx.shadowBlur = 18;
  ctx.fillStyle = '#FEF08A'; ctx.fillRect(-94, -94, 188, 188);
  ctx.shadowBlur = 0;
  ctx.strokeStyle = '#CA8A04'; ctx.lineWidth = 5; ctx.strokeRect(-94, -94, 188, 188);
  ctx.fillStyle = '#EC4899'; ctx.font = '900 76px Arial, sans-serif'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
  ctx.fillText('♥', 0, 6);
  ctx.restore();

  // 3) Floating Cyan Checklist Mini-Card (top-right)
  ctx.save();
  ctx.translate(925, 200);
  ctx.rotate(0.14);
  ctx.fillStyle = '#E0F2FE'; ctx.fillRect(-75, -85, 150, 170);
  ctx.strokeStyle = '#0284C7'; ctx.lineWidth = 5; ctx.strokeRect(-75, -85, 150, 170);
  ctx.fillStyle = '#0284C7'; ctx.fillRect(-75, -85, 150, 34);
  [0, 1, 2].forEach((r) => {
    ctx.fillStyle = '#22C55E'; ctx.fillRect(-54, -26 + r * 36, 20, 20);
    ctx.fillStyle = '#0369A1'; ctx.fillRect(-24, -20 + r * 36, 76, 10);
  });
  ctx.restore();

  // Cleanly positioned stylized Yellow-Stroked Pixel "LEFT" sitting neatly between MS-Paint & Player (NO awkward cut!)
  const zoomSc = lerp(0.75, 1.08, u);
  ctx.save();
  ctx.translate(W * 0.5, 1215);
  ctx.rotate(-0.04);
  ctx.scale(zoomSc, zoomSc);
  drawPixelText(ctx, 'LEFT', 0, 0, 22, {
    fill: '#FEF08A',
    outline: '#4A044E',
    outlinePx: 10,
    extrudeX: 14,
    extrudeY: 16,
    extrudeSteps: 6,
    extrudeColor: '#4A044E',
    glowColor: '#F472B6',
    glowBlur: 18,
  });
  ctx.restore();

  drawArrowCursor(ctx, 935, 1195, 1.18, -0.25);
}

// =============================================================================
// 6. DIAGONAL Z-WEAVING RIBBONS + CRISP PIXEL LYRICS & DOF CURSORS (#06/#16, #07/#17)
// =============================================================================
export function drawRibbonKineticWorld(ctx, lt, isSlam = false, cycle = 1) {
  const bg = ctx.createRadialGradient(W * 0.5, H * 0.45, 100, W * 0.5, H * 0.5, 1280);
  if (!isSlam) {
    bg.addColorStop(0.0, '#A855F7');
    bg.addColorStop(0.45, '#7E22CE');
    bg.addColorStop(1.0, '#3B0764');
  } else {
    bg.addColorStop(0.0, '#F0ABFC');
    bg.addColorStop(0.38, '#C026D3');
    bg.addColorStop(0.75, '#7E22CE');
    bg.addColorStop(1.0, '#F3D5C0');
  }
  ctx.fillStyle = bg;
  ctx.fillRect(0, 0, W, H);

  const drawRibbon = (pts, width, colMain, colHi) => {
    ctx.save();
    ctx.lineCap = 'round';
    ctx.lineJoin = 'round';
    ctx.shadowColor = 'rgba(20, 4, 42, 0.42)';
    ctx.shadowBlur = 28;
    ctx.shadowOffsetY = 14;
    ctx.strokeStyle = colMain;
    ctx.lineWidth = width;
    ctx.beginPath();
    ctx.moveTo(pts[0][0], pts[0][1]);
    ctx.bezierCurveTo(pts[1][0], pts[1][1], pts[2][0], pts[2][1], pts[3][0], pts[3][1]);
    ctx.stroke();
    ctx.shadowBlur = 0;
    ctx.strokeStyle = colHi;
    ctx.lineWidth = width * 0.26;
    ctx.stroke();
    ctx.restore();
  };

  const wv = Math.sin(lt * 4.8) * 75;
  drawRibbon([[-160, 140 + wv], [280, 620 - wv], [780, 1180 + wv], [1260, 1680 - wv]], 118, '#F97316', 'rgba(255,240,200,0.48)');
  drawRibbon([[1240, 220 - wv], [760, 680 + wv], [320, 1240 - wv], [-160, 1740 + wv]], 106, '#F472B6', 'rgba(255,245,252,0.46)');
  drawRibbon([[-120, 1480 - wv], [420, 1260 + wv], [780, 1460 - wv], [1240, 1240 + wv]], 114, '#FACC15', 'rgba(255,255,220,0.52)');
  if (isSlam) {
    drawRibbon([[-140, 820 + wv], [320, 420 - wv], [760, 740 + wv], [1240, 320 - wv]], 94, '#38BDF8', 'rgba(230,252,255,0.48)');
  }

  if (!isSlam) {
    if (lt < 0.25) {
      const pu = 1 - lt / 0.25;
      ctx.save();
      ctx.translate(W * 0.5, H * 0.5);
      ctx.rotate(pu * 0.35);
      ['#F472B6', '#A855F7', '#7E22CE'].forEach((c, i) => {
        ctx.fillStyle = c;
        ctx.globalAlpha = 0.52 * pu;
        const sz = (320 + i * 240) * (1 + (1 - pu) * 2.2);
        ctx.fillRect(-sz * 0.5, -sz * 0.5, sz, sz);
      });
      ctx.restore();
    }

    // Strict non-overlapping 4-beat cadence (previous word rises cleanly to upper y=490 well clear of active word at y=1020!)
    const words = cycle === 1
      ? [
          { t0: 0.00, t1: 0.46, txt: 'GO!',   pill: false, x: 540, y: 980, px: 22, rot: -0.05 },
          { t0: 0.46, t1: 0.94, txt: '10X',   pill: false, x: 540, y: 980, px: 22, rot: 0.04 },
          { t0: 0.94, t1: 1.42, txt: 'RLNC',  pill: true,  x: 540, y: 1020, px: 20, rot: -0.03 },
          { t0: 1.42, t1: 1.95, txt: 'SPEED', pill: false, x: 540, y: 1040, px: 19, rot: 0.04 },
        ]
      : [
          { t0: 0.00, t1: 0.46, txt: 'GO!',   pill: false, x: 540, y: 980, px: 22, rot: 0.05 },
          { t0: 0.46, t1: 0.94, txt: 'ZERO',  pill: false, x: 540, y: 980, px: 20, rot: -0.04 },
          { t0: 0.94, t1: 1.42, txt: 'LAG',   pill: true,  x: 540, y: 1020, px: 22, rot: 0.03 },
          { t0: 1.42, t1: 1.95, txt: 'NOW!',  pill: false, x: 540, y: 1040, px: 22, rot: -0.04 },
        ];

    words.forEach((w, idx) => {
      if (lt < w.t0 || lt > w.t1 + 0.34) return;
      const age = lt - w.t0;
      const isBg = lt >= w.t1;
      const bgProg = isBg ? easeOutCubic(clamp((lt - w.t1) / 0.22)) : 0;
      const sc = age < 0.18 ? easeOutBack(clamp(age / 0.18)) : (isBg ? lerp(1.0, 0.72, bgProg) : 1.0 + Math.max(0, age - 0.18) * 0.16);
      const fadeOut = isBg ? clamp(1 - (lt - w.t1) / 0.34) * 0.78 : 1.0;

      ctx.save();
      ctx.globalAlpha = fadeOut;
      // Previous word smoothly rises UP to y=470 (550px vertical separation from active y=1020 -> ZERO text collision!)
      const wy = isBg ? lerp(w.y, 470, bgProg) : w.y;
      const wx = isBg ? lerp(w.x, idx % 2 ? 620 : 460, bgProg) : w.x;
      ctx.translate(wx, wy);
      ctx.rotate(w.rot);
      ctx.scale(sc, sc);

      if (w.pill) {
        const tw = measurePixelText(w.txt, w.px, Math.round(w.px * 1.65)) + 110;
        ctx.fillStyle = '#1E1168';
        ctx.fillRect(-tw * 0.5 + 16, -104 + 16, tw, 208);
        ctx.fillStyle = '#3B28CC';
        ctx.fillRect(-tw * 0.5, -104, tw, 208);
        ctx.strokeStyle = '#FFFFFF'; ctx.lineWidth = 6;
        ctx.strokeRect(-tw * 0.5, -104, tw, 208);
      }

      drawPixelText(ctx, w.txt, 0, 0, w.px, {
        fill: isBg ? '#E0F7FF' : '#FFFFFF',
        outline: '#111111',
        outlinePx: Math.round(w.px * 0.42),
        extrudeX: 12,
        extrudeY: 14,
        extrudeSteps: 5,
        glowColor: isBg ? '#38F4FF' : null,
        glowBlur: isBg ? 14 : 0,
      });
      ctx.restore();
    });

    // Cursors strictly in safe outer bottom & upper-right margins (y>=1440 and y<=350 -> 0% text overlap!)
    drawArrowCursor(ctx, lerp(110, 880, clamp(lt / 1.85)), lerp(1540, 1440, clamp(lt / 1.85)), 1.32, -0.20);
    drawArrowCursor(ctx, lerp(910, 860, clamp(lt / 1.85)), lerp(260, 340, clamp(lt / 1.85)), 1.08, 0.35);
  } else {
    // SLAM SHOT (#07 "FAST", #17 "10X!"): Heavy 3D extruded pixel block + crisp corner cursors + DoF-blurred foreground cursor!
    const u = easeOutBack(clamp(lt / 0.24));
    const slamWord = cycle === 1 ? 'FAST' : '10X!';
    ctx.save();
    ctx.translate(W * 0.5, H * 0.49);
    ctx.rotate(lerp(-0.16, -0.04, u));
    ctx.scale(lerp(1.42, 1.02, u), lerp(1.42, 1.02, u));
    drawPixelText(ctx, slamWord, 0, 0, 25, {
      fill: '#FFFFFF',
      outline: '#111111',
      outlinePx: 11,
      extrudeX: 24,
      extrudeY: 30,
      extrudeSteps: 12,
      extrudeColor: '#111111',
    });
    ctx.restore();

    const cu = easeOutCubic(clamp(lt / 0.26));
    // Crisp cursors cleanly OUTSIDE upper-right & lower-left letter corners (0% overlap on 'T' or 'F'!)
    drawArrowCursor(ctx, lerp(1020, 965, cu), lerp(520, 625, cu), 1.22, 0.85);
    drawArrowCursor(ctx, lerp(50, 125, cu), lerp(1310, 1175, cu), 1.05, -0.55);
    // Large foreground cursor with authentic DoF Gaussian blur cleanly below letters!
    drawArrowCursor(ctx, lerp(860, 745, cu), lerp(1520, 1305, cu), 2.05, -0.20, '#111111', '#FFFFFF', 7);
  }

  for (let i = 0; i < 4200; i++) {
    ctx.fillStyle = i % 2 ? 'rgba(255,255,255,0.06)' : 'rgba(20,8,36,0.06)';
    ctx.fillRect((i * 887 + Math.floor(lt * 120)) % W, (i * 541 + Math.floor(lt * 95)) % H, 2, 2);
  }
}

// =============================================================================
// 7. HIGH-CONTRAST COMIC HALFTONE SUNBURST HERO POSTER (#08 & #18)
// =============================================================================
export function drawComicSunburstHeroWorld(ctx, lt, cutoutImg, bgFaceImg, assets, cycle = 1) {
  const cx = W * 0.5, cy = H * 0.42;

  // Bright pure-white & vivid yellow comic sunburst base (NO dark muddy olive!)
  ctx.fillStyle = '#F7F7F4';
  ctx.fillRect(0, 0, W, H);

  ctx.save();
  ctx.translate(cx, cy);
  ctx.rotate(lt * 0.65);
  const rays = 24;
  for (let i = 0; i < rays; i++) {
    const a0 = (i / rays) * Math.PI * 2;
    const a1 = ((i + 0.5) / rays) * Math.PI * 2;
    ctx.beginPath();
    ctx.moveTo(0, 0);
    ctx.arc(0, 0, 1650, a0, a1);
    ctx.closePath();
    ctx.fillStyle = i % 2 === 0 ? '#1A1A1D' : '#FACC15';
    ctx.fill();
  }
  ctx.restore();

  // Bright crisp white-screened halftone portrait backdrop for authentic zine depth!
  if (bgFaceImg) {
    ctx.save();
    ctx.globalAlpha = 0.28;
    ctx.filter = 'grayscale(100%) contrast(165%) brightness(1.18)';
    drawCover(ctx, bgFaceImg, 0, 0, W, H * 0.84, 0.16, 0.5, 1.15);
    ctx.filter = 'none';
    ctx.restore();
  }

  // Crisp comic halftone dot texture across ENTIRE upper poster (both #08 and #18!)
  ctx.fillStyle = 'rgba(255, 255, 255, 0.28)';
  for (let y = 14; y < H * 0.82; y += 22) {
    for (let x = 14; x < W; x += 22) {
      ctx.beginPath();
      ctx.arc(x + ((y / 22) % 2) * 11, y, 4.8, 0, Math.PI * 2);
      ctx.fill();
    }
  }

  // Luminous soft radial halo directly behind hero cutout so foreground pops cleanly from sunburst!
  drawSmoothGlow(ctx, W * 0.5, H * 0.46, 520, 255, 245, 150, 0.52);

  // Spotless BiRefNet Foreground Team Cutout
  const pop = easeOutBack(clamp(lt / 0.22));
  if (cutoutImg) {
    const targetH = cycle === 1 ? 1240 : 1290;
    const sc = (targetH / cutoutImg.naturalHeight) * lerp(0.88, 1.04, clamp(lt / 0.55));
    const dw = cutoutImg.naturalWidth * sc;
    const dh = cutoutImg.naturalHeight * sc;
    ctx.save();
    ctx.translate(W * 0.5, H * 0.82 - dh * 0.45 + (1 - pop) * 150);
    ctx.shadowColor = 'rgba(0,0,0,0.52)';
    ctx.shadowBlur = 22;
    ctx.shadowOffsetX = -10;
    ctx.shadowOffsetY = 10;
    ctx.drawImage(cutoutImg, -dw * 0.5, -dh * 0.5, dw, dh);
    ctx.restore();
  }

  // Playful S-curved orange squiggle spline + Lively Tilted Ransom-Style Pixel Tiles!
  ctx.save();
  ctx.strokeStyle = '#F97316';
  ctx.lineWidth = 24;
  ctx.lineCap = 'round';
  ctx.beginPath();
  ctx.moveTo(-40, 1170);
  ctx.bezierCurveTo(280, 960, 620, 1220, W + 50, 1020);
  ctx.stroke();

  const letters = cycle === 1 ? ['L', 'E', 'F', 'T'] : ['R', 'L', 'N', 'C'];
  const tileCols = ['#2563EB', '#EC4899', '#22C55E', '#7C3AED'];
  const rots = [-0.20, 0.16, -0.15, 0.22];
  const yOffs = [34, -46, 26, -38];
  letters.forEach((ch, idx) => {
    const tx = 148 + idx * 260;
    const ty = 1095 + yOffs[idx] + Math.sin(lt * 14 + idx) * 8;
    ctx.save();
    ctx.translate(tx, ty);
    ctx.rotate(rots[idx]);
    ctx.fillStyle = '#111111';
    ctx.fillRect(-84 + 12, -88 + 12, 168, 176);
    ctx.fillStyle = tileCols[idx];
    ctx.fillRect(-84, -88, 168, 176);
    ctx.strokeStyle = '#111111'; ctx.lineWidth = 8;
    ctx.strokeRect(-84, -88, 168, 176);
    drawPixelText(ctx, ch, 0, 4, 15, { fill: '#FEF08A', outline: '#111111', outlinePx: 6 });
    ctx.restore();
  });
  ctx.restore();

  // Solid #F5E000 Editorial Yellow Bottom Banner (18% height)
  const barY = Math.round(H * 0.82);
  ctx.fillStyle = '#F5E000';
  ctx.fillRect(0, barY, W, H - barY);
  ctx.fillStyle = '#111111';
  ctx.fillRect(0, barY, W, 10);

  ctx.fillStyle = '#111111';
  ctx.font = '900 72px "Arial Black", Impact, sans-serif';
  ctx.textAlign = 'center';
  ctx.fillText(cycle === 1 ? 'OPTIMUM × BANGKOK' : 'OPTIMUM × MIT', W * 0.5, barY + 125);
  ctx.font = '900 38px Consolas, monospace';
  ctx.fillText(cycle === 1 ? 'KENT & DAVID  •  BBW LIVE' : 'PROF. MURIEL  •  RLNC LAYER', W * 0.5, barY + 205);
}

// =============================================================================
// 8. LUMINOUS COSMIC '+' PIXEL STARFIELD + HALATION RAINBOW + NYAN-∞ (#10-#12, #20-#21)
// =============================================================================
export function drawPixelStarfieldBg(ctx, t, desat = 0.0, bokeh = 0.0) {
  ctx.fillStyle = '#050508';
  ctx.fillRect(0, 0, W, H);

  // Subtle ambient deep nebula glow so dark cosmos feels alive, never dead MS-Paint black
  if (desat < 0.7) {
    drawSmoothGlow(ctx, W * 0.5, H * 0.45, 760, 140, 28, 190, 0.14 * (1 - desat));
    drawSmoothGlow(ctx, W * 0.5, H * 0.72, 620, 28, 170, 220, 0.10 * (1 - desat));
  }

  const starCols = [
    { hex: '#22D3EE', rgb: [34, 211, 238] },
    { hex: '#4ADE80', rgb: [74, 222, 128] },
    { hex: '#F472B6', rgb: [244, 114, 182] },
    { hex: '#FACC15', rgb: [250, 204, 21] },
    { hex: '#A855F7', rgb: [168, 85, 247] },
    { hex: '#FB7185', rgb: [251, 113, 133] },
    { hex: '#FFFFFF', rgb: [255, 255, 255] },
  ];
  const count = 74;
  for (let i = 0; i < count; i++) {
    const sx = ((i * 239 + 61) % (W - 56)) + 28;
    const sy = ((i * 419 + 97 + Math.floor(t * (26 + (i % 5) * 16))) % (H + 120)) - 60;
    const tw = 0.50 + 0.50 * Math.sin(t * (4.2 + (i % 4) * 1.6) + i * 2.1);
    const sz = (12 + (i % 4) * 5) * (0.85 + tw * 0.35);
    const entry = starCols[i % starCols.length];
    const r = Math.round(lerp(entry.rgb[0], 255, desat));
    const g = Math.round(lerp(entry.rgb[1], 255, desat));
    const b = Math.round(lerp(entry.rgb[2], 255, desat));

    ctx.save();
    if (bokeh > 0.12) {
      // Soft glowing silver-white out-of-focus '+' bokeh particles (GPU-fast pure radial soft glow — zero CPU blur stall!)
      drawSmoothGlow(ctx, sx, sy, sz * (3.4 + bokeh * 2.6), r, g, b, 0.48 * tw);
      drawSmoothGlow(ctx, sx, sy, sz * 1.4, 255, 255, 255, 0.30 * tw);
    } else {
      // Intense Y2K/VHS bloomed multicolor pixel '+' cross star!
      drawSmoothGlow(ctx, sx, sy, sz * 3.4, r, g, b, 0.58 * tw);
      ctx.globalAlpha = 0.95 * tw;
      ctx.fillStyle = `rgb(${r},${g},${b})`;
      const arm = Math.max(4, Math.round(sz * 0.36));
      ctx.fillRect(sx - sz, sy - arm * 0.5, sz * 2, arm);
      ctx.fillRect(sx - arm * 0.5, sy - sz, arm, sz * 2);
      ctx.fillStyle = '#FFFFFF';
      ctx.fillRect(sx - arm * 0.65, sy - arm * 0.65, arm * 1.3, arm * 1.3);
    }
    ctx.restore();
  }
}

export function drawPastelRainbowArch(ctx, cx, cy, outerR, lt) {
  const bands = ['#FF3EA5', '#FF9248', '#FEF08A', '#4ADE80', '#38BDF8', '#A855F7'];
  const w = 30;
  ctx.save();
  ctx.translate(cx, cy);
  const sc = easeOutBack(clamp(lt / 0.24));
  ctx.scale(sc, sc);
  // Soft VHS halation glow behind the rainbow arch!
  drawSmoothGlow(ctx, 0, -outerR * 0.45, outerR * 1.25, 255, 86, 200, 0.34);
  ctx.shadowColor = 'rgba(255, 120, 230, 0.72)';
  ctx.shadowBlur = 26;
  bands.forEach((col, i) => {
    ctx.beginPath();
    ctx.arc(0, 0, outerR - i * w, Math.PI, 0, false);
    ctx.strokeStyle = col;
    ctx.lineWidth = w + 2;
    ctx.stroke();
  });
  ctx.restore();
}

export function drawNyanInfinityComet(ctx, x, y, infinityCanvas, lt) {
  const trailCols = ['#FF2A6D', '#FF9E22', '#FACC15', '#4ADE80', '#38BDF8', '#A855F7'];
  const segW = 28, segH = 16;
  ctx.save();
  ctx.translate(x, y);
  ctx.shadowColor = 'rgba(255, 80, 220, 0.55)';
  ctx.shadowBlur = 16;
  for (let s = 0; s < 14; s++) {
    const wy = Math.sin(lt * 18 + s * 0.85) * 9;
    trailCols.forEach((col, ci) => {
      ctx.fillStyle = col;
      ctx.fillRect(-s * segW - 30, (ci - 2.5) * segH + wy, segW + 2, segH + 1);
    });
  }
  ctx.shadowBlur = 0;
  drawSmoothGlow(ctx, 24, 0, 125, 56, 244, 255, 0.68);
  ctx.drawImage(infinityCanvas, -48, -68, 140, 140);
  ctx.restore();
}

export function drawHeroPose(ctx, img, cx, cy, targetH, opts = {}) {
  const { scale = 1.0, rot = 0, flipX = false, glowColor = 'rgba(56,244,255,0.85)', glowBlur = 38 } = opts;
  const sc = (targetH / img.naturalHeight) * scale;
  const dw = img.naturalWidth * sc;
  const dh = img.naturalHeight * sc;
  ctx.save();
  ctx.translate(cx, cy);
  ctx.rotate(rot);
  if (flipX) ctx.scale(-1, 1);
  if (glowBlur > 0) {
    ctx.shadowColor = glowColor;
    ctx.shadowBlur = glowBlur;
  }
  ctx.drawImage(img, -dw * 0.5, -dh * 0.5, dw, dh);
  ctx.restore();
}
