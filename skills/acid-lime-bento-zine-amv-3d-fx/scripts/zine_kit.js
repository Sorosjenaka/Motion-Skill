// =============================================================================
// OPTIMUM ACID-LIME BENTO-ZINE 2D/2.5D GRAPHICS & HUD KIT V2 (1080x892 @ 30fps)
// Dual-forensically built to match 19.mp4 ("20 Min" - Lil Uzi Vert, 123.3 BPM)
// V2 Studio Upgrade: True sRGB pastel bento, chest-up monochrome duo, DSLR full
// HUD + pentagon slam, spiral olive vortex, sunlit cyber-arena & cobalt blast,
// pixel-dust starburst seal.
// =============================================================================

export const W = 1080;
export const H = 892;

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

export function drawSmoothGlow(ctx, cx, cy, radius, r, g, b, peakAlpha) {
  const grad = ctx.createRadialGradient(cx, cy, 0, cx, cy, radius);
  grad.addColorStop(0.0, `rgba(${r},${g},${b},${peakAlpha.toFixed(3)})`);
  grad.addColorStop(0.35, `rgba(${r},${g},${b},${(peakAlpha * 0.55).toFixed(3)})`);
  grad.addColorStop(0.7, `rgba(${r},${g},${b},${(peakAlpha * 0.14).toFixed(3)})`);
  grad.addColorStop(1.0, `rgba(${r},${g},${b},0)`);
  ctx.fillStyle = grad;
  ctx.beginPath();
  ctx.arc(cx, cy, radius, 0, Math.PI * 2);
  ctx.fill();
}

export function drawFourPointStar(ctx, cx, cy, rOuter, rInner, color = '#FFFFFF') {
  ctx.save();
  ctx.fillStyle = color;
  ctx.beginPath();
  for (let i = 0; i < 8; i++) {
    const a = (i * Math.PI) / 4;
    const rad = i % 2 === 0 ? rOuter : rInner;
    const px = cx + Math.cos(a) * rad;
    const py = cy + Math.sin(a) * rad;
    if (i === 0) ctx.moveTo(px, py); else ctx.lineTo(px, py);
  }
  ctx.closePath();
  ctx.fill();
  ctx.restore();
}

export function drawStrokedText(ctx, text, x, y, font, fill, stroke, strokeW, align = 'center') {
  ctx.save();
  ctx.font = font;
  ctx.textAlign = align;
  ctx.textBaseline = 'middle';
  ctx.lineJoin = 'round';
  if (stroke && strokeW > 0) {
    ctx.strokeStyle = stroke;
    ctx.lineWidth = strokeW;
    ctx.strokeText(text, x, y);
  }
  ctx.fillStyle = fill;
  ctx.fillText(text, x, y);
  ctx.restore();
}

// =============================================================================
// 1. TINTED OFFICIAL WORDMARK & INFINITY ICON HELPERS
// =============================================================================
export function buildTintedLogoCanvas(logoImg, hexColor, w = 640, h = 152) {
  const c = document.createElement('canvas');
  c.width = w; c.height = h;
  const ctx = c.getContext('2d');
  ctx.drawImage(logoImg, 0, 0, w, h);
  ctx.globalCompositeOperation = 'source-in';
  ctx.fillStyle = hexColor;
  ctx.fillRect(0, 0, w, h);
  ctx.globalCompositeOperation = 'source-over';
  return c;
}

export function buildInfinityIconCanvas(logoImg, hexColor = '#FFFFFF') {
  const sw = Math.round(logoImg.naturalWidth * 0.235);
  const sh = logoImg.naturalHeight;
  const c = document.createElement('canvas');
  c.width = 512; c.height = 512;
  const ctx = c.getContext('2d');
  const sc = Math.min(440 / sw, 440 / sh);
  const dw = sw * sc, dh = sh * sc;
  ctx.drawImage(logoImg, 0, 0, sw, sh, (512 - dw) * 0.5, (512 - dh) * 0.5, dw, dh);
  ctx.globalCompositeOperation = 'source-in';
  ctx.fillStyle = hexColor;
  ctx.fillRect(0, 0, 512, 512);
  ctx.globalCompositeOperation = 'source-over';
  return c;
}

// =============================================================================
// 2. CLEAN CRISP 1-BIT ACID-LIME (#C8F724) / SOLID INK (#0B0B0D) SILHOUETTE (#02)
// =============================================================================
export function createAcidSilhouetteCanvas(cutoutImg) {
  const w = 560, h = 700;
  const c = document.createElement('canvas');
  c.width = w; c.height = h;
  const ctx = c.getContext('2d');
  const sc = Math.min((w - 28) / cutoutImg.naturalWidth, (h - 28) / cutoutImg.naturalHeight);
  const dw = cutoutImg.naturalWidth * sc, dh = cutoutImg.naturalHeight * sc;
  ctx.drawImage(cutoutImg, (w - dw) * 0.5, h - dh - 12, dw, dh);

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
      if (d[idx + 3] < 110) { d[idx + 3] = 0; continue; }
      const lum = (0.299 * d[idx] + 0.587 * d[idx + 1] + 0.114 * d[idx + 2]) / 255;
      const thr = (bayer[Math.floor(y / cell) % 4][Math.floor(x / cell) % 4] + 0.5) / 16.0;
      // Clean high-contrast silhouette: solid black jacket/body, vivid acid-lime head/visor/hands!
      const isUpper = y < h * 0.44;
      const cutoff = isUpper ? 0.50 : 0.62;
      if (lum > cutoff + (thr - 0.5) * 0.14) {
        d[idx] = 204; d[idx + 1] = 245; d[idx + 2] = 36;
      } else {
        d[idx] = 12; d[idx + 1] = 12; d[idx + 2] = 16;
      }
      d[idx + 3] = 255;
    }
  }
  ctx.putImageData(id, 0, 0);
  return c;
}

// =============================================================================
// 3. COMIC-GRADED WHITE-STROKED STICKER CUTOUT (#08B PROF. MURIEL)
// =============================================================================
export function createStickerOutlineCanvas(cutoutImg, strokePx = 7, strokeColor = '#FFFFFF') {
  const pad = strokePx + 10;
  const w = cutoutImg.naturalWidth + pad * 2;
  const h = cutoutImg.naturalHeight + pad * 2;
  const c = document.createElement('canvas');
  c.width = w; c.height = h;
  const ctx = c.getContext('2d');

  // Solid crisp white sticker border
  const m = document.createElement('canvas');
  m.width = cutoutImg.naturalWidth; m.height = cutoutImg.naturalHeight;
  const mctx = m.getContext('2d');
  mctx.drawImage(cutoutImg, 0, 0);
  mctx.globalCompositeOperation = 'source-in';
  mctx.fillStyle = strokeColor;
  mctx.fillRect(0, 0, m.width, m.height);

  for (let a = 0; a < 20; a++) {
    const ang = (a / 20) * Math.PI * 2;
    ctx.drawImage(m, pad + Math.cos(ang) * strokePx, pad + Math.sin(ang) * strokePx);
  }

  // Subtle editorial/comic contrast grade on subject so she blends naturally into comic vortex!
  ctx.save();
  ctx.filter = 'contrast(112%) saturate(108%) brightness(1.03)';
  ctx.drawImage(cutoutImg, pad, pad);
  ctx.restore();
  return c;
}

// =============================================================================
// 4. MONOCHROME SILVER-GELATIN CHEST-UP DUO PORTRAIT (#03A KENT & DAVID)
// Crops upper 62% (heads + shoulders + upper torso), removing dark tuk-tuk!
// =============================================================================
export function createMonochromeDuoBustCanvas(cutoutImg) {
  const sw = cutoutImg.naturalWidth;
  const sh = Math.round(cutoutImg.naturalHeight * 0.62);
  const pad = 16;
  const w = sw + pad * 2;
  const h = sh + pad * 2;
  const c = document.createElement('canvas');
  c.width = w; c.height = h;
  const ctx = c.getContext('2d');

  // Tight crisp 3.5px electric-cyan rim silhouette (zero blurry blue halo!)
  const rim = document.createElement('canvas');
  rim.width = sw; rim.height = sh;
  const rctx = rim.getContext('2d');
  rctx.drawImage(cutoutImg, 0, 0, sw, sh, 0, 0, sw, sh);
  rctx.globalCompositeOperation = 'source-in';
  rctx.fillStyle = '#38D6FF';
  rctx.fillRect(0, 0, sw, sh);

  for (let a = 0; a < 12; a++) {
    const ang = (a / 12) * Math.PI * 2;
    ctx.drawImage(rim, pad + Math.cos(ang) * 3.5, pad + Math.sin(ang) * 3.5);
  }

  // Crisp silver-gelatin monochrome bust
  ctx.save();
  ctx.filter = 'grayscale(100%) contrast(128%) brightness(1.08)';
  ctx.drawImage(cutoutImg, 0, 0, sw, sh, pad, pad, sw, sh);
  ctx.restore();

  // SINGLE full-height destination-in mask (keeps 0..84% 100% opaque, fades smoothly 84..100%!)
  ctx.globalCompositeOperation = 'destination-in';
  const mg = ctx.createLinearGradient(0, 0, 0, h);
  mg.addColorStop(0.0, 'rgba(255,255,255,1)');
  mg.addColorStop(0.84, 'rgba(255,255,255,1)');
  mg.addColorStop(1.0, 'rgba(255,255,255,0)');
  ctx.fillStyle = mg;
  ctx.fillRect(0, 0, w, h);
  ctx.globalCompositeOperation = 'source-over';
  return c;
}

// =============================================================================
// 5. ORGANIC GRUNGE TIRE-TRACK SKID CANVAS (TAPERED RUBBER SPLATTER FOR #03A)
// =============================================================================
export function createTireTrackCanvas() {
  const c = document.createElement('canvas');
  c.width = 920; c.height = 250;
  const ctx = c.getContext('2d');

  let seed = 1337;
  const rnd = () => { seed = (seed * 16807) % 2147483647; return (seed - 1) / 2147483646; };

  // Two parallel organic tire treads with feathered ends + asymmetric grunge rubber splatter!
  for (let rib = 0; rib < 2; rib++) {
    const ry = rib === 0 ? 52 : 156;
    for (let x = 20; x < 900; x += 18) {
      const u = (x - 20) / 880;
      const env = Math.pow(Math.sin(u * Math.PI), 0.75); // Natural tapered skid fade-in/out!
      const jitter = (rnd() - 0.5) * 6;
      // Organic rubber smudge strokes
      ctx.fillStyle = `rgba(16,16,20,${(env * (0.28 + rnd() * 0.25)).toFixed(3)})`;
      ctx.fillRect(x, ry - 14 + jitter, 22, 52 + (rnd() - 0.5) * 14);

      // Jagged diagonal chevron tread lugs
      ctx.fillStyle = `rgba(12,12,15,${(env * (0.65 + rnd() * 0.35)).toFixed(3)})`;
      ctx.beginPath();
      ctx.moveTo(x, ry - 12 + jitter);
      ctx.lineTo(x + 11, ry - 12 + jitter);
      ctx.lineTo(x + 17, ry + 8 + jitter);
      ctx.lineTo(x + 6, ry + 8 + jitter);
      ctx.closePath();
      ctx.fill();

      ctx.beginPath();
      ctx.moveTo(x + 4, ry + 15 + jitter);
      ctx.lineTo(x + 15, ry + 15 + jitter);
      ctx.lineTo(x + 9, ry + 35 + jitter);
      ctx.lineTo(x - 2, ry + 35 + jitter);
      ctx.closePath();
      ctx.fill();
    }
  }

  // Organic scattered rubber flecks / splatter dots outside tread edges!
  for (let i = 0; i < 180; i++) {
    const sx = 60 + rnd() * 800;
    const sy = 18 + rnd() * 214;
    const env = Math.sin(((sx - 60) / 800) * Math.PI);
    ctx.fillStyle = `rgba(14,14,18,${(env * (0.35 + rnd() * 0.5)).toFixed(3)})`;
    ctx.beginPath();
    ctx.ellipse(sx, sy, 2 + rnd() * 7, 1 + rnd() * 3, rnd() * 0.6, 0, Math.PI * 2);
    ctx.fill();
  }

  // Distress grunge dry-brush eraser scratches
  ctx.globalCompositeOperation = 'destination-out';
  for (let i = 0; i < 820; i++) {
    ctx.fillStyle = `rgba(0,0,0,${(0.35 + rnd() * 0.65).toFixed(2)})`;
    ctx.fillRect(rnd() * 920, rnd() * 250, 3 + rnd() * 14, 1 + rnd() * 4);
  }
  ctx.globalCompositeOperation = 'source-over';
  return c;
}

// =============================================================================
// 6. MICRO COPYRIGHT FOOTER (DRAWN INSIDE BEZEL SAFE AREA ON #01-#10)
// =============================================================================
export function drawCopyrightFooter(ctx) {
  ctx.save();
  ctx.font = '700 14px Consolas, monospace';
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.strokeStyle = 'rgba(0,0,0,0.82)';
  ctx.lineWidth = 4;
  ctx.strokeText('Copyright © 2026 OPTIMUM All Rights Reserved.', W * 0.5, H - 34);
  ctx.fillStyle = '#FFFFFF';
  ctx.fillText('Copyright © 2026 OPTIMUM All Rights Reserved.', W * 0.5, H - 34);
  ctx.restore();
}

// =============================================================================
// 7. SHOT #02: AIRY PAPER-WHITE x PERIWINKLE SWISS-GRID ZINE POSTER (0.83-1.93s)
// =============================================================================
export function drawSwissZinePoster(ctx, lt, silCanvases) {
  // Exact 19.mp4 polarity: Crisp Paper White (#F7F8FA) base + Periwinkle (#7B70F2) grid slabs!
  ctx.fillStyle = '#F7F8FA';
  ctx.fillRect(0, 0, W, H);

  // Subtle Swiss drafting grid lines on paper
  ctx.strokeStyle = 'rgba(123, 112, 242, 0.14)';
  ctx.lineWidth = 1.5;
  for (let x = 0; x <= W; x += 54) { ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, H); ctx.stroke(); }
  for (let y = 0; y <= H; y += 54) { ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(W, y); ctx.stroke(); }

  // Periwinkle central editorial showcase slab behind silhouette!
  ctx.fillStyle = '#7B70F2';
  roundRectPath(ctx, 256, 138, 568, 690, 22);
  ctx.fill();

  // Giant full-bleed background display typography BEHIND mascot silhouette!
  const topSlide = easeOutCubic(clamp(lt / 0.24));
  ctx.save();
  ctx.font = '900 132px Impact, "Arial Black", sans-serif';
  ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
  ctx.fillStyle = '#111116';
  ctx.fillText('TARGET IT', lerp(W * 0.5 + 150, W * 0.5, topSlide), 86);
  // Giant hollow background watermark text inside Periwinkle slab behind mascot
  ctx.font = '900 172px Impact, sans-serif';
  ctx.fillStyle = 'rgba(255, 255, 255, 0.16)';
  ctx.fillText('RLNC', W * 0.5, 310);
  ctx.strokeStyle = 'rgba(204, 245, 36, 0.42)';
  ctx.lineWidth = 4;
  ctx.strokeText('10X', W * 0.5, 480);
  ctx.restore();

  // Clean White Left Editorial Spec Column (zero overlap with mascot!)
  ctx.save();
  ctx.fillStyle = '#FFFFFF';
  roundRectPath(ctx, 32, 162, 206, 650, 14); ctx.fill();
  ctx.strokeStyle = '#111116'; ctx.lineWidth = 2.5; ctx.stroke();

  ctx.fillStyle = '#111116';
  ctx.font = '900 22px Impact, sans-serif'; ctx.textAlign = 'left';
  ctx.fillText('OPTIMUM RLNC', 46, 202);
  ctx.font = '700 14px Consolas, monospace';
  ctx.fillText('20 MIN • 123 BPM', 46, 228);

  // Acid-lime highlight tag
  ctx.fillStyle = '#C8F724';
  roundRectPath(ctx, 44, 244, 180, 34, 6); ctx.fill();
  ctx.fillStyle = '#111116';
  ctx.font = '900 20px Impact, sans-serif';
  ctx.fillText('EDITED BY OPTIMUM', 52, 268);

  ctx.fillStyle = '#141418';
  ctx.font = '900 23px "Arial Black", sans-serif';
  ctx.fillText('OPTIMUM 10X', 46, 322);
  ctx.font = '600 13px "Segoe UI", Arial, sans-serif';
  [
    'Random Linear Network',
    'Coding (RLNC) engineered',
    'at MIT for 10x faster',
    'global block propagation',
    '& zero mempool lag.',
  ].forEach((ln, i) => ctx.fillText(ln, 46, 348 + i * 20));

  // Crisp barcode graphic at bottom-left of spec card
  ctx.fillStyle = '#111116';
  const bars = [4, 2, 6, 2, 3, 5, 2, 4, 2, 6, 3, 2, 5, 2, 4, 2, 3, 6, 2, 4];
  let bx = 48;
  bars.forEach((bw, idx) => {
    if (idx % 2 === 0) ctx.fillRect(bx, 718, bw * 2.2, 52);
    bx += bw * 2.6;
  });
  ctx.font = '700 12px Consolas, monospace';
  ctx.fillText('OPT-RLNC-2026', 48, 788);
  ctx.restore();

  // Clean White Right Editorial Spec Column (with bold red "10X" badge tucked cleanly upper-right!)
  ctx.save();
  ctx.fillStyle = '#FFFFFF';
  roundRectPath(ctx, 842, 162, 206, 650, 14); ctx.fill();
  ctx.strokeStyle = '#111116'; ctx.lineWidth = 2.5; ctx.stroke();

  ctx.fillStyle = '#141418';
  ctx.font = 'italic 900 26px "Arial Black", sans-serif'; ctx.textAlign = 'left';
  ctx.fillText('////RLNC', 858, 204);

  // Crisp Red-White "10X" badge completely inside right editorial column (never behind mascot head!)
  ctx.fillStyle = '#E11D48';
  roundRectPath(ctx, 858, 232, 174, 112, 12); ctx.fill();
  drawStrokedText(ctx, '10X', 945, 290, '900 80px Impact, sans-serif', '#FFFFFF', '#111116', 6);

  // Periwinkle "20MIN / OPTIMUM" card
  ctx.fillStyle = '#7B70F2';
  roundRectPath(ctx, 858, 374, 174, 134, 12); ctx.fill();
  ctx.fillStyle = '#FFFFFF';
  ctx.font = '900 44px Impact, sans-serif'; ctx.textAlign = 'center';
  ctx.fillText('20MIN', 945, 424);
  ctx.fillStyle = '#C8F724';
  ctx.font = '900 32px Impact, sans-serif';
  ctx.fillText('OPTIMUM', 945, 474);

  // Lower right editorial stack: solid + hollow "OPTIMUM" neatly placed cleanly outside silhouette!
  ctx.fillStyle = '#111116';
  ctx.font = '900 34px Impact, sans-serif';
  ctx.fillText('ZERO LAG', 945, 578);
  ctx.fillStyle = '#C8F724';
  roundRectPath(ctx, 858, 608, 174, 42, 8); ctx.fill();
  ctx.fillStyle = '#111116';
  ctx.font = '900 26px Impact, sans-serif';
  ctx.fillText('MULTIPATH', 945, 636);
  ctx.fillStyle = '#52525B';
  ctx.font = '700 13px Consolas, monospace';
  ctx.fillText('NODE SYNC: 100%', 945, 686);
  ctx.fillText('MIT RESEARCH LAB', 945, 710);
  ctx.restore();

  // Slot 1: Center Crisp 1-Bit Acid-Lime/Ink Silhouette Cycling 3 Dynamic Poses!
  const poseIdx = lt < 0.36 ? 0 : (lt < 0.72 ? 1 : 2);
  const sil = silCanvases[poseIdx % silCanvases.length];
  const bounce = 1.0 + Math.sin(lt * 18) * 0.025;
  if (sil) {
    ctx.save();
    ctx.translate(W * 0.5, 495);
    ctx.scale(bounce, bounce);
    ctx.drawImage(sil, -270, -338, 540, 676);
    ctx.restore();
  }

  // Clean Lower Acid-Lime Ribbon Banner below silhouette (no leg overlap — anchored bottom edge!)
  const lowSlide = easeOutCubic(clamp((lt - 0.08) / 0.28));
  ctx.save();
  ctx.translate(lerp(-90, 0, lowSlide), 0);
  ctx.fillStyle = '#111116';
  roundRectPath(ctx, 272, 744, 536, 70, 12); ctx.fill();
  drawStrokedText(ctx, 'OPTIMUM 10X RLNC', W * 0.5, 780, '900 46px Impact, "Arial Black", sans-serif', '#C8F724', null, 0);
  ctx.restore();
}

// =============================================================================
// 8. SHOT #03: GRAPH PAPER TIRE-TRACK -> OLIVE-LIME STREET SIGN WHIP (1.93-3.93s)
// =============================================================================
export function drawGraphPaperAndLimeSign(ctx, lt, kentDavidBustCanvas, tireTrackCanvas) {
  const whip = easeInOutCubic(clamp((lt - 0.96) / 0.24));
  const panX = -whip * W;

  ctx.save();
  ctx.translate(panX, 0);

  // --- PANEL A (x: 0..W) — WARM CREAM GRAPH PAPER + LARGE CHEST-UP DUO PORTRAIT ---
  ctx.fillStyle = '#F4F2DF';
  ctx.fillRect(0, 0, W, H);
  ctx.strokeStyle = 'rgba(42, 42, 34, 0.22)';
  ctx.lineWidth = 2;
  for (let x = 0; x <= W; x += 64) { ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, H); ctx.stroke(); }
  for (let y = 0; y <= H; y += 64) { ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(W, y); ctx.stroke(); }

  // Violet & White Checkered Racing Flag tucked behind duo's shoulders!
  ctx.save();
  ctx.translate(775, 295);
  ctx.rotate(-0.18);
  for (let r = 0; r < 5; r++) {
    for (let c = 0; c < 10; c++) {
      ctx.fillStyle = (r + c) % 2 === 0 ? '#7E72F2' : '#FFFFFF';
      ctx.fillRect(-170 + c * 36, -80 + r * 34, 36, 34);
    }
  }
  ctx.restore();

  // Authentic Distressed Diagonal Tire-Track Skid Texture Bottom-Left (-28 deg)!
  if (tireTrackCanvas) {
    ctx.save();
    ctx.translate(235, 600);
    ctx.rotate(0.46);
    ctx.drawImage(tireTrackCanvas, -420, -110, 840, 224);
    ctx.restore();
  }

  // Enlarged Bold Comic '"JUMP IN"' Top-Left!
  ctx.save();
  ctx.translate(310, 178);
  ctx.rotate(-0.07);
  drawStrokedText(ctx, '"JUMP IN"', 0, 0, 'italic 900 124px Impact, "Arial Black", sans-serif', '#FFFFFF', '#111116', 16);
  ctx.restore();

  // Slot 2: Large Chest-Up Silver-Gelatin Monochrome Duo Portrait of Kent & David (~65% frame height!)
  const pop = easeOutBack(clamp(lt / 0.28));
  if (kentDavidBustCanvas) {
    const targetH = 605 * lerp(0.92, 1.04, clamp(lt / 0.95));
    const sc = targetH / kentDavidBustCanvas.height;
    const dw = kentDavidBustCanvas.width * sc;
    const dh = targetH;
    // Subtle clean radial ambient glow behind shoulders (zero blurry matte halo!)
    drawSmoothGlow(ctx, 685, 490, 280, 56, 189, 248, 0.24);
    ctx.save();
    ctx.translate(675, 565 + (1 - pop) * 75);
    ctx.drawImage(kentDavidBustCanvas, -dw * 0.5, -dh * 0.5, dw, dh);
    ctx.restore();
  }

  // Metallic Silver/Chrome Beveled "OPTIMUM" Badge cleanly separated at bottom-left/center!
  ctx.save();
  ctx.fillStyle = 'rgba(18, 18, 24, 0.88)';
  roundRectPath(ctx, 130, 738, 415, 86, 14); ctx.fill();
  ctx.strokeStyle = '#7E72F2'; ctx.lineWidth = 4; ctx.stroke();
  const chg = ctx.createLinearGradient(0, 745, 0, 818);
  chg.addColorStop(0.0, '#FFFFFF');
  chg.addColorStop(0.45, '#CBD5E1');
  chg.addColorStop(0.55, '#64748B');
  chg.addColorStop(1.0, '#F1F5F9');
  drawStrokedText(ctx, 'OPTIMUM', 338, 782, 'italic 900 68px Impact, "Arial Black", sans-serif', chg, '#0F172A', 6);
  ctx.restore();

  // --- PANEL B (x: W..2W) — BRIGHT OLIVE-CHARTREUSE + SOFT PERIWINKLE SHADOW + 2.5D STREET SIGN ---
  const lx = W;
  const rg = ctx.createRadialGradient(lx + W * 0.45, H * 0.5, 60, lx + W * 0.5, H * 0.5, 680);
  rg.addColorStop(0.0, '#A4BA26');
  rg.addColorStop(0.65, '#869A19');
  rg.addColorStop(1.0, '#5E6E10');
  ctx.fillStyle = rg;
  ctx.fillRect(lx, 0, W, H);

  // Subtle horizontal whip speed streaks across olive backdrop
  const ltb = Math.max(0, lt - 1.02);
  ctx.save();
  ctx.fillStyle = 'rgba(255,255,255,0.09)';
  for (let i = 0; i < 14; i++) {
    const sy = 90 + i * 56;
    const sx = lx + ((i * 211 + ltb * 900) % 900);
    ctx.fillRect(sx, sy, 180 + (i % 3) * 90, 4);
  }
  ctx.restore();

  // Italicized crisp white lyrics with soft periwinkle-lavender shadow (#6D5EFF) + light bloom!
  const drawSoftLyric = (txt, x, y, sz) => {
    ctx.save();
    ctx.font = `italic 900 ${sz}px "Arial Black", Impact, sans-serif`;
    ctx.textAlign = 'left'; ctx.textBaseline = 'middle';
    ctx.shadowColor = 'rgba(109, 94, 255, 0.85)';
    ctx.shadowBlur = 18;
    ctx.shadowOffsetX = -6;
    ctx.shadowOffsetY = 8;
    ctx.strokeStyle = '#6D5EFF';
    ctx.lineWidth = 10;
    ctx.lineJoin = 'round';
    ctx.strokeText(txt, x, y);
    ctx.fillStyle = '#FFFFFF';
    ctx.fillText(txt, x, y);
    ctx.restore();
  };
  drawSoftLyric("FAST,", lx + 82, 325, 112);
  drawSoftLyric("I AIN'T", lx + 82, 456, 112);
  drawSoftLyric("STOPPIN' IT", lx + 82, 588, 92);

  // 2.5D Metallic-Rimmed Street Sign whipping in cleanly from right with zero text overlap!
  const stackIn = easeOutCubic(clamp(ltb / 0.28));
  const signX = lx + lerp(W + 240, 928, stackIn);
  const drawSignPlate = (ox, alpha) => {
    ctx.save();
    ctx.globalAlpha = alpha;
    ctx.translate(signX + ox, 545);
    ctx.rotate(0.15);
    // Shaded 3D cylindrical metal pole
    const poleGrad = ctx.createLinearGradient(-16, 0, 16, 0);
    poleGrad.addColorStop(0.0, '#1E293B');
    poleGrad.addColorStop(0.38, '#94A3B8');
    poleGrad.addColorStop(0.75, '#334155');
    poleGrad.addColorStop(1.0, '#0F172A');
    ctx.fillStyle = poleGrad;
    ctx.fillRect(-15, 95, 30, 380);

    // 3D metallic edge extrusion behind sign plate
    ctx.fillStyle = '#334155';
    roundRectPath(ctx, -118 + 12, -162 + 8, 248, 268, 24); ctx.fill();

    // Brushed metallic sign plate face
    const plateGrad = ctx.createLinearGradient(-120, -160, 120, 120);
    plateGrad.addColorStop(0.0, '#FFFFFF');
    plateGrad.addColorStop(0.5, '#E2E8F0');
    plateGrad.addColorStop(1.0, '#CBD5E1');
    ctx.fillStyle = plateGrad;
    roundRectPath(ctx, -124, -164, 248, 268, 24); ctx.fill();
    ctx.strokeStyle = '#6D5EFF'; ctx.lineWidth = 10; ctx.stroke();
    ctx.strokeStyle = '#1E1B4B'; ctx.lineWidth = 3;
    roundRectPath(ctx, -108, -148, 216, 236, 16); ctx.stroke();

    ctx.fillStyle = '#111116';
    ctx.font = '900 54px Impact, sans-serif'; ctx.textAlign = 'center';
    ctx.fillText('10X', 0, -82);
    ctx.font = '900 44px Impact, sans-serif';
    ctx.fillText('NO STOP', 0, -18);
    ctx.fillStyle = '#6D5EFF';
    ctx.font = 'italic 900 32px "Arial Black", sans-serif';
    ctx.fillText('////RLNC', 0, 52);
    ctx.restore();
  };
  // Directional motion blur ghost echoes for authentic whip momentum!
  drawSignPlate(42, 0.16);
  drawSignPlate(20, 0.30);
  drawSignPlate(0, 1.0);

  ctx.restore();
}

// =============================================================================
// 9. SHOTS #04-#05: FULL DSLR CAMERA VIEWFINDER HUD + PENTAGON EMBLEM SLAM
// =============================================================================
export function drawDSLRViewfinderHUD(ctx, lt, isDarkPhase, infWhiteCanvas) {
  if (!isDarkPhase) {
    // Shot #04 (3.93-4.33s): Live blown-out bright olive-lime lyric carry-over + GIANT PENTAGON SLAM!
    const bg = ctx.createRadialGradient(W * 0.5, H * 0.5, 40, W * 0.5, H * 0.5, 680);
    bg.addColorStop(0.0, '#E9F57A');
    bg.addColorStop(0.55, '#B2CC2A');
    bg.addColorStop(1.0, '#7B8E16');
    ctx.fillStyle = bg;
    ctx.fillRect(0, 0, W, H);

    // Faint blown-out lyric carry-over behind viewfinder glass
    ctx.save();
    ctx.globalAlpha = 0.24;
    ctx.font = 'italic 900 108px "Arial Black", Impact, sans-serif';
    ctx.fillStyle = '#FFFFFF'; ctx.textAlign = 'left';
    ctx.fillText("FAST,", 88, 325);
    ctx.fillText("I AIN'T", 88, 456);
    ctx.fillText("STOPPIN' IT", 88, 588);
    ctx.restore();

    // GIANT ROTATED HOLOGRAPHIC PENTAGON / EMBLEM CARD SLAMMING DEAD-CENTER INSIDE AF BRACKETS!
    const slam = easeOutBack(clamp(lt / 0.20));
    const cardSc = lerp(0.55, 1.0, slam);
    ctx.save();
    ctx.translate(W * 0.5, H * 0.48);
    ctx.rotate(-0.12 + (1 - slam) * 0.24);
    ctx.scale(cardSc, cardSc);

    // Rainbow prism halo flare around emblem card
    drawSmoothGlow(ctx, -90, -80, 220, 56, 189, 248, 0.45);
    drawSmoothGlow(ctx, 110, 90, 220, 192, 132, 252, 0.42);

    // Sculpted pentagon shield polygon
    const drawPentagon = (r) => {
      ctx.beginPath();
      for (let i = 0; i < 5; i++) {
        const a = -Math.PI * 0.5 + (i * Math.PI * 2) / 5;
        const px = Math.cos(a) * r, py = Math.sin(a) * r;
        if (i === 0) ctx.moveTo(px, py); else ctx.lineTo(px, py);
      }
      ctx.closePath();
    };

    // Outer holographic metallic bevel
    const holo = ctx.createLinearGradient(-240, -240, 240, 240);
    holo.addColorStop(0.0, '#E2F855');
    holo.addColorStop(0.35, '#38BDF8');
    holo.addColorStop(0.7, '#A855F7');
    holo.addColorStop(1.0, '#F8FAFC');
    drawPentagon(258);
    ctx.fillStyle = holo; ctx.fill();

    // Inner deep-obsidian tech shield
    drawPentagon(236);
    const innerG = ctx.createLinearGradient(0, -240, 0, 240);
    innerG.addColorStop(0.0, '#1E2438');
    innerG.addColorStop(1.0, '#090B12');
    ctx.fillStyle = innerG; ctx.fill();
    ctx.strokeStyle = '#FFFFFF'; ctx.lineWidth = 5; ctx.stroke();

    // Crisp ∞ emblem top-center inside pentagon
    if (infWhiteCanvas) {
      ctx.drawImage(infWhiteCanvas, -76, -182, 152, 152);
    }
    drawStrokedText(ctx, 'NO STOP', 0, 16, 'italic 900 72px Impact, "Arial Black", sans-serif', '#FFFFFF', '#6D5EFF', 8);
    drawStrokedText(ctx, '10X RLNC', 0, 96, '900 56px Impact, sans-serif', '#C8F724', '#111116', 6);
    ctx.fillStyle = 'rgba(255,255,255,0.75)';
    ctx.font = '700 18px Consolas, monospace'; ctx.textAlign = 'center';
    ctx.fillText('OPTIMUM • MULTIPATH', 0, 152);
    ctx.restore();

    // Bold "SKRRT!" popping bottom-left!
    drawStrokedText(ctx, 'SKRRT!', 245, 690, 'italic 900 94px "Arial Black", Impact, sans-serif', '#FFFFFF', '#6D5EFF', 14);
  } else {
    // Shot #05 (4.33-4.80s): Deep Shuttered Viewfinder Void + Razor-Sharp "RLNC IS"
    const bg = ctx.createRadialGradient(W * 0.5, H * 0.5, 40, W * 0.5, H * 0.5, 620);
    bg.addColorStop(0.0, '#1C1826');
    bg.addColorStop(1.0, '#07060A');
    ctx.fillStyle = bg;
    ctx.fillRect(0, 0, W, H);

    const sc = easeOutBack(clamp(lt / 0.18));
    ctx.save();
    ctx.translate(W * 0.5, H * 0.49);
    ctx.scale(sc, sc);
    // Crisp vector #7B68FF stroke + controlled tight bloom (zero fuzzy blur!)
    ctx.shadowColor = 'rgba(123, 104, 255, 0.65)';
    ctx.shadowBlur = 12;
    drawStrokedText(ctx, 'RLNC IS', 0, 0, '900 142px Impact, "Arial Black", sans-serif', '#FFFFFF', '#7B68FF', 16);
    ctx.restore();
  }

  // COMPLETE 19.mp4 DSLR CAMERA VIEWFINDER HUD OVERLAY
  ctx.save();
  ctx.strokeStyle = '#FFFFFF';
  ctx.fillStyle = '#FFFFFF';
  ctx.lineWidth = 3.5;

  // Top-left Camcorder / Still Camera Toggle Icons!
  roundRectPath(ctx, 52, 58, 48, 32, 6); ctx.stroke();
  ctx.beginPath(); ctx.moveTo(100, 68); ctx.lineTo(116, 58); ctx.lineTo(116, 90); ctx.lineTo(100, 80); ctx.closePath(); ctx.stroke();
  roundRectPath(ctx, 52, 104, 52, 34, 6); ctx.stroke();
  ctx.beginPath(); ctx.arc(78, 121, 9, 0, Math.PI * 2); ctx.stroke();

  // Top 4 AF Mode Boxes across top
  [210, 410, 610, 810].forEach((bx, i) => {
    roundRectPath(ctx, bx - 44, 56, 88, 50, 8);
    ctx.stroke();
    if (i === 0) { ctx.font = '800 20px Consolas, monospace'; ctx.textAlign = 'center'; ctx.fillText('AF-C', bx, 87); }
    if (i === 1) { ctx.beginPath(); ctx.arc(bx, 81, 13, 0, Math.PI * 2); ctx.stroke(); }
    if (i === 2) { ctx.strokeRect(bx - 16, 70, 32, 22); }
    if (i === 3) { ctx.font = '800 18px Consolas, monospace'; ctx.textAlign = 'center'; ctx.fillText('RAW', bx, 87); }
  });

  // Exposure metering dots top-center
  ctx.font = '700 20px Consolas, monospace'; ctx.textAlign = 'center';
  ctx.fillText('◀ • • • • • ▼ • • • • • ▶', W * 0.5, 152);

  // Battery icon top-right
  ctx.strokeRect(910, 64, 72, 34);
  ctx.fillRect(982, 74, 8, 14);
  ctx.fillRect(916, 70, 50, 22);

  // Left vertical exposure scale ruler
  ctx.beginPath(); ctx.moveTo(116, 200); ctx.lineTo(116, 620); ctx.stroke();
  for (let y = 200; y <= 620; y += 26) {
    const tick = ((y - 200) % 78 === 0) ? 22 : 11;
    ctx.beginPath(); ctx.moveTo(116, y); ctx.lineTo(116 + tick, y); ctx.stroke();
  }

  // Center Circular Lens Crosshair + AF Reticle Brackets!
  const ax = W * 0.5, ay = H * 0.49;
  ctx.save();
  ctx.strokeStyle = 'rgba(255,255,255,0.45)'; ctx.lineWidth = 2.5;
  ctx.beginPath(); ctx.arc(ax, ay, 210, 0, Math.PI * 2); ctx.stroke();
  ctx.beginPath();
  ctx.moveTo(ax - 235, ay); ctx.lineTo(ax - 190, ay);
  ctx.moveTo(ax + 190, ay); ctx.lineTo(ax + 235, ay);
  ctx.moveTo(ax, ay - 235); ctx.lineTo(ax, ay - 190);
  ctx.moveTo(ax, ay + 190); ctx.lineTo(ax, ay + 235);
  ctx.stroke();
  ctx.restore();

  const aw = 165, ah = 112, cl = 34;
  ctx.lineWidth = 5;
  [[ax-aw,ay-ah,1,1],[ax+aw,ay-ah,-1,1],[ax-aw,ay+ah,1,-1],[ax+aw,ay+ah,-1,-1]].forEach(([x,y,sx,sy]) => {
    ctx.beginPath();
    ctx.moveTo(x + sx * cl, y); ctx.lineTo(x, y); ctx.lineTo(x, y + sy * cl);
    ctx.stroke();
  });

  // Right 6-Icon Vertical DSLR Mode Stack (crisp geometric vector icons — zero missing glyphs!)
  const rx = 950;
  [180, 260, 340, 420, 500, 580].forEach((ry, idx) => {
    ctx.save();
    ctx.translate(rx, ry);
    ctx.lineWidth = 3;
    if (idx === 0) { // Flash bolt
      ctx.beginPath(); ctx.moveTo(4, -18); ctx.lineTo(-10, 2); ctx.lineTo(2, 2); ctx.lineTo(-4, 18); ctx.lineTo(10, -2); ctx.lineTo(-2, -2); ctx.closePath(); ctx.fill();
    } else if (idx === 1) { // Macro flower
      for (let p = 0; p < 5; p++) { const a = (p / 5) * Math.PI * 2; ctx.beginPath(); ctx.arc(Math.cos(a)*9, Math.sin(a)*9, 6, 0, Math.PI*2); ctx.stroke(); }
    } else if (idx === 2) { // Portrait person
      ctx.beginPath(); ctx.arc(0, -10, 8, 0, Math.PI*2); ctx.stroke();
      ctx.beginPath(); ctx.arc(0, 16, 15, Math.PI, 0); ctx.stroke();
    } else if (idx === 3) { // Sport / speed icon
      ctx.beginPath(); ctx.moveTo(-14, 10); ctx.lineTo(0, -12); ctx.lineTo(14, 10); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(-18, 0); ctx.lineTo(-6, 0); ctx.stroke();
    } else if (idx === 4) { // Sun / WB
      ctx.beginPath(); ctx.arc(0, 0, 9, 0, Math.PI*2); ctx.stroke();
      for (let p = 0; p < 8; p++) { const a = (p / 8) * Math.PI * 2; ctx.beginPath(); ctx.moveTo(Math.cos(a)*13, Math.sin(a)*13); ctx.lineTo(Math.cos(a)*18, Math.sin(a)*18); ctx.stroke(); }
    } else { // Eye AF
      ctx.beginPath(); ctx.ellipse(0, 0, 16, 10, 0, 0, Math.PI*2); ctx.stroke();
      ctx.beginPath(); ctx.arc(0, 0, 5, 0, Math.PI*2); ctx.fill();
    }
    ctx.restore();
  });

  // Bottom 4 Exposure Mode Square Boxes (P / A / S / M) + ISO 200 right!
  ['P', 'A', 'S', 'M'].forEach((m, i) => {
    const bx = 270 + i * 74;
    roundRectPath(ctx, bx - 22, 700, 44, 42, 6);
    if (i === 3) { ctx.fillStyle = '#FFFFFF'; ctx.fill(); ctx.fillStyle = '#111116'; }
    else { ctx.stroke(); ctx.fillStyle = '#FFFFFF'; }
    ctx.font = '900 22px Consolas, monospace'; ctx.textAlign = 'center';
    ctx.fillText(m, bx, 728);
    ctx.fillStyle = '#FFFFFF';
  });

  ctx.font = '900 30px Consolas, monospace'; ctx.textAlign = 'right';
  ctx.fillText('ISO  200', 980, 728);
  ctx.font = '700 20px Consolas, monospace'; ctx.textAlign = 'center';
  ctx.fillText('AUTO     ISO 50    100    200    400    800    1600    ISO 3200', W * 0.5, 804);
  ctx.restore();
}

// =============================================================================
// 10. SHOTS #06-#07: PASTEL-PINK 3x3 ROUNDED BENTO GRID (HIGH-CONTRAST TRUE sRGB!)
// =============================================================================
export function drawBentoGridPoster(ctx, lt, optShadesImg, optBlackLogo) {
  // Exact 19.mp4 Pastel Lavender-Pink Canvas #F6D2F8
  ctx.fillStyle = '#F6D2F8';
  ctx.fillRect(0, 0, W, H);

  // Dynamic zoom-in settle on #06 -> energetic zoom push into liquid pill wipe on #07!
  const settleZoom = lerp(1.18, 0.99, easeOutCubic(clamp(lt / 0.52)));
  const wipePush = lt > 1.15 ? lerp(1.0, 1.15, easeInOutCubic(clamp((lt - 1.15) / 0.38))) : 1.0;
  const totalZoom = settleZoom * wipePush;

  ctx.save();
  ctx.translate(W * 0.5, H * 0.5);
  ctx.scale(totalZoom, totalZoom);
  ctx.translate(-W * 0.5, -H * 0.5);

  const gap = 20;
  const cw = 304, ch = 250;
  const x0 = 64, y0 = 48;

  const drawCard = (col, row, bgCol) => {
    const x = x0 + col * (cw + gap);
    const y = y0 + row * (ch + gap);
    ctx.fillStyle = bgCol;
    roundRectPath(ctx, x, y, cw, ch, 28);
    ctx.fill();
    return { x, y, w: cw, h: ch, cx: x + cw * 0.5, cy: y + ch * 0.5 };
  };

  // R1C1 (Periwinkle #7E72F2): Glowing Cosmic Nebula Planet + Accretion Ring + Star Bloom!
  const c00 = drawCard(0, 0, '#7E72F2');
  drawSmoothGlow(ctx, c00.cx, c00.cy, 118, 186, 230, 253, 0.52);
  drawSmoothGlow(ctx, c00.cx, c00.cy, 88, 168, 85, 247, 0.65);
  const orbG = ctx.createRadialGradient(c00.cx - 22, c00.cy - 22, 10, c00.cx, c00.cy, 66);
  orbG.addColorStop(0.0, '#3B2878');
  orbG.addColorStop(0.55, '#130D2B');
  orbG.addColorStop(1.0, '#070510');
  ctx.fillStyle = orbG;
  ctx.beginPath(); ctx.arc(c00.cx, c00.cy, 64, 0, Math.PI * 2); ctx.fill();
  ctx.strokeStyle = '#E0F2FE'; ctx.lineWidth = 5;
  ctx.beginPath(); ctx.ellipse(c00.cx, c00.cy, 102, 28, -0.42, 0, Math.PI * 2); ctx.stroke();
  ctx.strokeStyle = 'rgba(200, 247, 36, 0.72)'; ctx.lineWidth = 2.5;
  ctx.beginPath(); ctx.ellipse(c00.cx, c00.cy, 92, 22, -0.42, 0, Math.PI * 2); ctx.stroke();
  drawFourPointStar(ctx, c00.cx + 76, c00.cy - 44, 18, 4, '#FFFFFF');
  drawFourPointStar(ctx, c00.cx - 72, c00.cy + 42, 12, 3, '#E0F2FE');

  // R1C2 (Soft Chartreuse #BEE33B): Larger Crisp Official Black ∞ptimum Wordmark!
  const c10 = drawCard(1, 0, '#BEE33B');
  if (optBlackLogo) {
    ctx.drawImage(optBlackLogo, c10.x + 14, c10.cy - 38, c10.w - 28, 76);
  }

  // R1C3 (Periwinkle #7E72F2): Crisp HIGH-CONTRAST Pure White Editorial Lyric Quote Card (100% unclipped!)
  const c20 = drawCard(2, 0, '#7E72F2');
  ctx.save();
  ctx.fillStyle = '#FFFFFF';
  ctx.shadowColor = 'rgba(22, 14, 58, 0.42)'; ctx.shadowBlur = 5; ctx.shadowOffsetY = 2;
  ctx.font = '800 15px "Segoe UI", Arial, sans-serif'; ctx.textAlign = 'left';
  [
    'Multipath coded chunks',
    'on every global node.',
    'From Bangkok to MIT —',
    '10x speed unlocked.',
    '"OPTIMUM NEVER STOPS!"',
  ].forEach((l, i) => ctx.fillText(l, c20.x + 24, c20.y + 56 + i * 34));
  ctx.restore();

  // R2C1 (Periwinkle #7E72F2): Crisp HIGH-CONTRAST White "SPEED IS SO / COLD" w/ Ink Depth!
  const c01 = drawCard(0, 1, '#7E72F2');
  ctx.save();
  ctx.shadowColor = 'rgba(20, 12, 54, 0.5)'; ctx.shadowBlur = 0; ctx.shadowOffsetX = 4; ctx.shadowOffsetY = 4;
  ctx.fillStyle = '#FFFFFF';
  ctx.font = '900 46px Impact, sans-serif'; ctx.textAlign = 'center';
  ctx.fillText('SPEED IS SO', c01.cx, c01.cy - 32);
  ctx.fillStyle = '#E8FA8A';
  ctx.font = '900 94px Impact, sans-serif';
  ctx.fillText('COLD', c01.cx, c01.cy + 46);
  ctx.restore();

  // R2C2 (Soft Chartreuse #BEE33B): Deep Forest Emerald "10X / RLNC"!
  const c11 = drawCard(1, 1, '#BEE33B');
  ctx.fillStyle = '#14532D';
  ctx.font = '900 84px Impact, sans-serif'; ctx.textAlign = 'center';
  ctx.fillText('10X', c11.cx, c11.cy - 32);
  ctx.font = '900 80px Impact, sans-serif';
  ctx.fillText('RLNC', c11.cx, c11.cy + 50);

  // R3C1 (Periwinkle #7E72F2): Pure WHITE Spotify Waveform Circle Icon (exact 19.mp4 parity!)
  const c02 = drawCard(0, 2, '#7E72F2');
  ctx.fillStyle = '#FFFFFF';
  ctx.beginPath(); ctx.arc(c02.cx, c02.cy, 74, 0, Math.PI * 2); ctx.fill();
  ctx.strokeStyle = '#7E72F2'; ctx.lineWidth = 11; ctx.lineCap = 'round';
  [-24, 0, 24].forEach((dy, i) => {
    ctx.beginPath();
    ctx.arc(c02.cx, c02.cy + 58 + dy, 74 - i * 10, -Math.PI * 0.66, -Math.PI * 0.34);
    ctx.stroke();
  });

  // R3C2 (Soft Chartreuse #BEE33B): Bold "20MIN" Sticker Badge!
  const c12 = drawCard(1, 2, '#BEE33B');
  drawStrokedText(ctx, '20MIN', c12.cx, c12.cy, '900 78px Impact, sans-serif', '#FFFFFF', '#111116', 10);

  // R2C3 & R3C3 Soft Pastel Accent Tiles behind Foreground Mascot
  drawCard(2, 1, '#ECC2F4');
  drawCard(2, 2, '#ECC2F4');

  ctx.restore();

  // Slot 3: Full-Color Standing Foreground Hero Cutout (opt_punk_shades.png) w/ Pastel-Pink Bounce Rim!
  const slide = easeOutCubic(clamp((lt - 0.10) / 0.32));
  if (optShadesImg) {
    const targetH = 575 * wipePush;
    const sc = targetH / optShadesImg.naturalHeight;
    const dw = optShadesImg.naturalWidth * sc;
    ctx.save();
    ctx.translate(lerp(W + 220, 825, slide), 618);
    // Soft pastel lavender bounce glow instead of muddy black drop shadow!
    ctx.shadowColor = 'rgba(246, 210, 248, 0.85)';
    ctx.shadowBlur = 16;
    ctx.drawImage(optShadesImg, -dw * 0.5, -targetH * 0.5, dw, targetH);
    ctx.restore();
  }
}

// =============================================================================
// 11. VERTICAL DESCENDING LIQUID PILL / DRIP WIPE (COHESIVE PERIWINKLE + OLIVE-LIME!)
// =============================================================================
export function drawLiquidPillWipe(ctx, prog) {
  if (prog <= 0.001 || prog >= 0.999) return;
  const cols = [
    { x: -10, w: 235, delay: 0.00, col: '#A4B81B' },
    { x: 210, w: 245, delay: 0.09, col: '#7363EB' },
    { x: 435, w: 235, delay: 0.04, col: '#B4CB24' },
    { x: 650, w: 245, delay: 0.13, col: '#7E72F2' },
    { x: 868, w: 225, delay: 0.07, col: '#A4B81B' },
  ];
  cols.forEach((c) => {
    const u = easeInOutCubic(clamp((prog - c.delay) / 0.65));
    const h = u * (H + 300);
    ctx.fillStyle = c.col;
    roundRectPath(ctx, c.x, -165, c.w, h, 118);
    ctx.fill();
  });
}

// =============================================================================
// 12. SHOT #08: SLANTED "SPEED" BANNER -> ORGANIC SPIRAL OLIVE-LIME VORTEX "THEY APPLAUND"
// =============================================================================
export function drawDiagonalBannerAndVortex(ctx, lt, optMegaImg, murielStickerCanvas) {
  const isVortex = lt >= 0.86;

  if (!isVortex) {
    // Phase A (6.33-7.19s): Royal Periwinkle-Indigo (#5246E2) + Crisp 4-Point Sparkles + Slanted "SPEED"!
    ctx.fillStyle = '#5246E2';
    ctx.fillRect(0, 0, W, H);
    // Crisp 4-point star sparkles across periwinkle slabs
    for (let i = 0; i < 24; i++) {
      const sx = (i * 197 + 40) % W;
      const sy = (i * 131 + 30) % H;
      drawFourPointStar(ctx, sx, sy, 6 + (i % 3) * 4, 1.8, 'rgba(255,255,255,0.78)');
    }

    // Slanted Charcoal Banner framed in crisp white
    ctx.save();
    ctx.translate(W * 0.5, H * 0.50);
    ctx.rotate(-0.14);
    ctx.fillStyle = '#FFFFFF';
    ctx.fillRect(-740, -258, 1480, 516);
    ctx.fillStyle = '#121218';
    ctx.fillRect(-740, -242, 1480, 484);

    // Clearly visible crisp white-outlined ghost "SPEED" echoes behind headline!
    ctx.save();
    ctx.font = 'italic 900 116px Impact, sans-serif';
    ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.strokeStyle = 'rgba(255, 255, 255, 0.28)';
    ctx.lineWidth = 2.5;
    for (let ry = -165; ry <= 165; ry += 108) {
      ctx.strokeText('SPEED   SPEED   SPEED', 0, ry);
    }
    ctx.restore();

    // Giant Slanted "SPEED": Sharp Dark-Ink Outline + Controlled Acid-Lime Rim + Crisp White Fill!
    ctx.save();
    ctx.shadowColor = 'rgba(176, 242, 36, 0.72)';
    ctx.shadowBlur = 14;
    drawStrokedText(ctx, 'SPEED', -170, 12, 'italic 900 172px Impact, "Arial Black", sans-serif', '#FFFFFF', '#0B0B10', 14);
    ctx.restore();
    ctx.restore();

    // Slot 4A: Enlarged opt_punk_megaphone.png breaking cleanly ABOVE upper white divider line w/ cyan rim!
    const u = easeOutCubic(clamp((lt - 0.14) / 0.28));
    if (optMegaImg) {
      const th = 710;
      const sc = th / optMegaImg.naturalHeight;
      const dw = optMegaImg.naturalWidth * sc;
      ctx.save();
      ctx.translate(lerp(W + 240, 765, u), 462);
      ctx.shadowColor = 'rgba(186, 248, 255, 0.85)';
      ctx.shadowBlur = 14;
      ctx.drawImage(optMegaImg, -dw * 0.5, -th * 0.5, dw, th);
      ctx.restore();
    }
  } else {
    // Phase B (7.19-7.93s): Organic Rotating Spiral Olive-Lime Vortex + Comic-Graded Muriel + Sharp "THEY APPLAUND"!
    const ltb = lt - 0.86;
    const u = easeOutCubic(clamp(ltb / 0.28));
    ctx.fillStyle = '#584CE6';
    ctx.fillRect(0, 0, W, H);
    for (let i = 0; i < 18; i++) {
      drawFourPointStar(ctx, (i * 223 + 35) % W, (i * 157 + 25) % H, 7 + (i % 2) * 4, 2, 'rgba(255,255,255,0.65)');
    }

    // Tilted Organic Swirling Spiral Olive-Lime Vortex Window!
    ctx.save();
    ctx.translate(W * 0.5, H * 0.50);
    ctx.rotate(-0.08);
    ctx.fillStyle = '#FFFFFF';
    ctx.fillRect(-740, -342, 1480, 684);
    ctx.beginPath(); ctx.rect(-740, -328, 1480, 656); ctx.clip();

    // Rich radial olive-lime base gradient
    const vg = ctx.createRadialGradient(0, 0, 30, 0, 0, 640);
    vg.addColorStop(0.0, '#B2C82C');
    vg.addColorStop(0.55, '#869A1C');
    vg.addColorStop(1.0, '#586810');
    ctx.fillStyle = vg;
    ctx.fillRect(-740, -328, 1480, 656);

    // Curved organic spiral vortex arms + concentric motion rings!
    ctx.save();
    ctx.rotate(ltb * 2.4);
    for (let i = 0; i < 16; i++) {
      const a0 = (i / 16) * Math.PI * 2;
      ctx.beginPath();
      ctx.moveTo(0, 0);
      for (let r = 20; r <= 820; r += 35) {
        const ang = a0 + r * 0.0028;
        ctx.lineTo(Math.cos(ang) * r, Math.sin(ang) * r);
      }
      for (let r = 820; r >= 20; r -= 35) {
        const ang = a0 + 0.19 + r * 0.0028;
        ctx.lineTo(Math.cos(ang) * r, Math.sin(ang) * r);
      }
      ctx.closePath();
      ctx.fillStyle = i % 2 === 0 ? 'rgba(218, 242, 72, 0.34)' : 'rgba(54, 68, 10, 0.26)';
      ctx.fill();
    }
    // Concentric radial motion rings for dynamic depth
    ctx.strokeStyle = 'rgba(232, 248, 110, 0.22)';
    ctx.lineWidth = 4;
    for (let rad = 90; rad <= 680; rad += 82) {
      ctx.beginPath();
      ctx.arc(0, 0, rad + Math.sin(ltb * 8 + rad) * 6, 0, Math.PI * 2);
      ctx.stroke();
    }
    ctx.restore();
    ctx.restore();

    // Sharp Crisp "THEY / APPLAUND" w/ Dark-Indigo Ink Outline + Clean 3D Periwinkle Extrusion!
    const drawCrispVortexWord = (word, tx, ty, sz) => {
      ctx.save();
      ctx.font = `italic 900 ${sz}px "Arial Black", Impact, sans-serif`;
      ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.lineJoin = 'round';
      // 3D solid periwinkle extrusion
      ctx.fillStyle = '#584CE6';
      ctx.strokeStyle = '#1E154E'; ctx.lineWidth = 12;
      ctx.strokeText(word, tx + 7, ty + 8);
      ctx.fillText(word, tx + 7, ty + 8);
      // Main crisp white face + dark ink contour
      ctx.strokeStyle = '#1A1448'; ctx.lineWidth = 10;
      ctx.strokeText(word, tx, ty);
      ctx.fillStyle = '#FFFFFF';
      ctx.fillText(word, tx, ty);
      ctx.restore();
    };
    drawCrispVortexWord('THEY', lerp(W + 180, 690, u), 375, 96);
    drawCrispVortexWord('APPLAUD', lerp(W + 240, 710, u), 495, 102);

    // Slot 4B: Comic-Graded Prof. Muriel Cutout breaking cleanly ABOVE upper white divider line!
    if (murielStickerCanvas) {
      const th = 760;
      const sc = th / murielStickerCanvas.height;
      const dw = murielStickerCanvas.width * sc;
      ctx.save();
      ctx.translate(lerp(-220, 268, u), 505);
      ctx.shadowColor = 'rgba(24, 18, 56, 0.35)'; ctx.shadowBlur = 14;
      ctx.drawImage(murielStickerCanvas, -dw * 0.5, -th * 0.5, dw, th);
      ctx.restore();
    }
  }
}

// =============================================================================
// 13. SHOTS #09-#10: SUNLIT CYBER-ARENA (#09) & EXPLOSIVE COBALT BLAST (#10) CLIMAX
// =============================================================================
export function drawGamingActionHUD(ctx, t, isSecondCut, assets) {
  const { optSlashImg, optKatanaImg } = assets;
  const lt = isSecondCut ? (t - 8.733) : (t - 7.933);

  if (!isSecondCut) {
    // --- SHOT #09 (7.93-8.73s): SUNLIT CYBER-SKY ARENA + RADIAL SPEED LINES + VOLUMETRIC SLASH RIBBONS! ---
    const sky = ctx.createLinearGradient(0, 0, 0, H);
    sky.addColorStop(0.0, '#0F3B78');
    sky.addColorStop(0.42, '#217AD0');
    sky.addColorStop(0.72, '#86E2FF');
    sky.addColorStop(1.0, '#162848');
    ctx.fillStyle = sky;
    ctx.fillRect(0, 0, W, H);

    // Dramatic angled architectural cyber-structures framing left & right edges
    ctx.save();
    ctx.fillStyle = 'rgba(12, 26, 54, 0.72)';
    ctx.beginPath(); ctx.moveTo(0, 120); ctx.lineTo(240, 320); ctx.lineTo(180, H); ctx.lineTo(0, H); ctx.closePath(); ctx.fill();
    ctx.beginPath(); ctx.moveTo(W, 80); ctx.lineTo(830, 310); ctx.lineTo(900, H); ctx.lineTo(W, H); ctx.closePath(); ctx.fill();
    // Glowing neon cyan architectural edge strips
    ctx.strokeStyle = 'rgba(125, 240, 255, 0.65)'; ctx.lineWidth = 4;
    ctx.beginPath(); ctx.moveTo(240, 320); ctx.lineTo(180, H); ctx.moveTo(830, 310); ctx.lineTo(900, H); ctx.stroke();
    ctx.restore();

    // Sunlit horizon impact flare behind opt_slash!
    drawSmoothGlow(ctx, W * 0.5, 430, 480, 125, 232, 255, 0.78);
    drawSmoothGlow(ctx, W * 0.5, 430, 240, 255, 255, 255, 0.82);

    // 64 High-Velocity Radial Anime Speed Lines!
    ctx.save();
    ctx.translate(W * 0.5, 435);
    for (let i = 0; i < 64; i++) {
      const a = (i / 64) * Math.PI * 2 + lt * 0.4;
      const r0 = 165 + ((i * 53) % 140);
      const r1 = 680;
      ctx.strokeStyle = i % 3 === 0 ? 'rgba(255,255,255,0.68)' : 'rgba(134, 244, 255, 0.42)';
      ctx.lineWidth = i % 4 === 0 ? 4 : 2;
      ctx.beginPath();
      ctx.moveTo(Math.cos(a) * r0, Math.sin(a) * r0);
      ctx.lineTo(Math.cos(a) * r1, Math.sin(a) * r1);
      ctx.stroke();
    }
    ctx.restore();

    // Sweeping Volumetric Multi-Layered Cyan -> Acid-Lime -> White Blade Slash Ribbon BEHIND Hero!
    ctx.save();
    ctx.translate(W * 0.5, 455);
    ctx.rotate(-0.22 + lt * 0.45);
    const drawSlashArc = (rad, lw, col, a0, a1) => {
      ctx.strokeStyle = col; ctx.lineWidth = lw; ctx.lineCap = 'round';
      ctx.beginPath(); ctx.arc(0, 0, rad, a0, a1); ctx.stroke();
    };
    drawSlashArc(310, 44, 'rgba(0, 212, 255, 0.48)', -2.6, 0.7);
    drawSlashArc(292, 24, 'rgba(164, 255, 68, 0.72)', -2.4, 0.55);
    drawSlashArc(282, 10, 'rgba(255, 255, 255, 0.95)', -2.2, 0.45);
    ctx.restore();

    // Slot 5: Front Dynamic Action Climax (opt_slash.png) w/ Dutch Tilt + Electric Cyan/Lime Rim!
    const sc = (680 / optSlashImg.naturalHeight) * lerp(0.94, 1.08, clamp(lt / 0.80));
    const dw = optSlashImg.naturalWidth * sc, dh = optSlashImg.naturalHeight * sc;
    ctx.save();
    ctx.translate(W * 0.5, 492);
    ctx.rotate(-0.04 + lt * 0.05);
    ctx.shadowColor = 'rgba(120, 248, 255, 0.92)';
    ctx.shadowBlur = 24;
    ctx.drawImage(optSlashImg, -dw * 0.5, -dh * 0.5, dw, dh);
    ctx.restore();

    // Foreground Sweeping Slash Arc + 42 Flying Energy Sparks / Embers!
    ctx.save();
    ctx.translate(W * 0.5, 470);
    ctx.rotate(0.35 + lt * 0.8);
    ctx.strokeStyle = 'rgba(255, 255, 255, 0.85)'; ctx.lineWidth = 7; ctx.lineCap = 'round';
    ctx.beginPath(); ctx.arc(0, 0, 235, -0.8, 0.9); ctx.stroke();
    ctx.restore();

    for (let i = 0; i < 42; i++) {
      const ang = (i * 2.3999) + lt * 0.6;
      const dist = 120 + ((i * 79 + lt * 480) % 420);
      const px = W * 0.5 + Math.cos(ang) * dist;
      const py = 440 + Math.sin(ang) * dist * 0.85;
      ctx.fillStyle = i % 3 === 0 ? '#D4FF38' : '#FFFFFF';
      ctx.fillRect(px, py, 6 + (i % 3) * 3, 4);
    }
  } else {
    // --- SHOT #10 (8.73-9.77s): BRIGHT COBALT-CYAN SKY + SUNLIT PAVEMENT + EXPLOSIVE ENERGY BLAST + 3D DEBRIS SHARDS! ---
    // (ZERO giant watermark on hero's back!)
    const sky = ctx.createLinearGradient(0, 0, 0, H);
    sky.addColorStop(0.0, '#1452B8');
    sky.addColorStop(0.38, '#38A2FF');
    sky.addColorStop(0.56, '#D6F3FF');
    sky.addColorStop(0.58, '#2C3D58');
    sky.addColorStop(1.0, '#182234');
    ctx.fillStyle = sky;
    ctx.fillRect(0, 0, W, H);

    // Bright sunlit angled stone-tile perspective floor catching cyan bounce light!
    ctx.save();
    ctx.strokeStyle = 'rgba(186, 234, 255, 0.42)';
    ctx.lineWidth = 3;
    for (let i = -8; i <= 8; i++) {
      ctx.beginPath(); ctx.moveTo(W * 0.5 + i * 56, H * 0.54); ctx.lineTo(W * 0.5 + i * 240, H); ctx.stroke();
    }
    for (let y = 490; y < H; y += 52) {
      ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(W, y); ctx.stroke();
    }
    ctx.restore();

    // MASSIVE EXPLOSIVE BLUE-WHITE ENERGY BLAST ERUPTING DIAGONALLY TOWARD UPPER-LEFT!
    const blastX = 305, blastY = 305;
    drawSmoothGlow(ctx, blastX, blastY, 460, 42, 168, 255, 0.88);
    drawSmoothGlow(ctx, blastX, blastY, 240, 255, 255, 255, 0.92);

    // Diagonal beam eruption streaks + shockwave rings!
    ctx.save();
    ctx.translate(blastX, blastY);
    ctx.rotate(-0.62);
    const beamG = ctx.createLinearGradient(-400, 0, 500, 0);
    beamG.addColorStop(0.0, 'rgba(255,255,255,0.92)');
    beamG.addColorStop(0.45, 'rgba(96,210,255,0.68)');
    beamG.addColorStop(1.0, 'rgba(56,189,248,0)');
    ctx.fillStyle = beamG;
    ctx.fillRect(-450, -76, 950, 152);
    ctx.restore();

    ctx.save();
    ctx.translate(blastX, blastY);
    ctx.rotate(lt * 4.5);
    ctx.strokeStyle = 'rgba(224, 246, 255, 0.88)'; ctx.lineWidth = 8;
    for (let r = 0; r < 3; r++) {
      ctx.beginPath();
      ctx.arc(0, 0, 110 + r * 78 + lt * 45, r * 1.3, r * 1.3 + 4.1);
      ctx.stroke();
    }
    ctx.restore();

    // 38 Shattering 3D Dark Obsidian Debris Shards Flying Outward w/ Cyan Rim Highlights!
    for (let i = 0; i < 38; i++) {
      const ang = -2.7 + (i / 38) * 5.6;
      const spd = 160 + (i % 7) * 55;
      const dist = 75 + (lt * spd) + (i * 29) % 240;
      const sx = blastX + Math.cos(ang) * dist;
      const sy = blastY + Math.sin(ang) * dist * 0.88;
      const sz = 12 + (i % 5) * 9;
      ctx.save();
      ctx.translate(sx, sy);
      ctx.rotate(i * 0.7 + lt * (2.5 + (i % 3)));
      ctx.fillStyle = '#0F172A';
      ctx.beginPath();
      ctx.moveTo(-sz, -sz * 0.4);
      ctx.lineTo(sz * 0.9, -sz * 0.7);
      ctx.lineTo(sz * 0.5, sz * 0.8);
      ctx.lineTo(-sz * 0.7, sz * 0.5);
      ctx.closePath();
      ctx.fill();
      ctx.strokeStyle = '#7DD3FC'; ctx.lineWidth = 2.5; ctx.stroke();
      ctx.restore();
    }

    // Slot 6: Rear 3/4 Katana Action Hero (opt_katana_hero.png) framed cleanly center-right!
    const sc = (710 / optKatanaImg.naturalHeight) * lerp(0.95, 1.08, clamp(lt / 0.95));
    const dw = optKatanaImg.naturalWidth * sc, dh = optKatanaImg.naturalHeight * sc;
    ctx.save();
    ctx.translate(W * 0.55, 495);
    ctx.shadowColor = 'rgba(125, 226, 255, 0.95)';
    ctx.shadowBlur = 26;
    ctx.drawImage(optKatanaImg, -dw * 0.5, -dh * 0.5, dw, dh);
    ctx.restore();
  }

  // Top-Left Refined Dark Metallic-Glass Achievement Toast (Shot #09)
  if (!isSecondCut) {
    const tu = easeOutBack(clamp(lt / 0.25));
    ctx.save();
    ctx.translate(lerp(-380, 48, tu), 54);
    ctx.fillStyle = 'rgba(18, 20, 28, 0.90)';
    roundRectPath(ctx, 0, 0, 404, 98, 20); ctx.fill();
    ctx.strokeStyle = 'rgba(255, 255, 255, 0.34)'; ctx.lineWidth = 2.5; ctx.stroke();
    // Sleek dark-metallic silver-cyan trophy badge
    const bgT = ctx.createLinearGradient(22, 20, 82, 80);
    bgT.addColorStop(0.0, '#38BDF8'); bgT.addColorStop(1.0, '#1D4ED8');
    ctx.fillStyle = bgT;
    ctx.beginPath(); ctx.arc(52, 49, 28, 0, Math.PI * 2); ctx.fill();
    ctx.strokeStyle = '#E0F2FE'; ctx.lineWidth = 2.5; ctx.stroke();
    ctx.fillStyle = '#FFFFFF'; ctx.font = '900 30px Arial, sans-serif'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.fillText('★', 52, 51);
    ctx.textAlign = 'left';
    ctx.fillStyle = '#FFFFFF'; ctx.font = '800 24px "Segoe UI", Arial, sans-serif';
    ctx.fillText('Challenge Complete!', 100, 35);
    ctx.fillStyle = '#BAE6FD'; ctx.font = '700 20px Consolas, monospace';
    ctx.fillText('Aura 9999+  •  10X RLNC', 100, 67);
    ctx.restore();
  }

  // Top-Right Track Header ("20 MIN / Lil Uzi Vert")
  ctx.save();
  ctx.textAlign = 'right';
  ctx.fillStyle = '#FFFFFF';
  ctx.shadowColor = 'rgba(0,0,0,0.75)'; ctx.shadowBlur = 10;
  ctx.font = '900 54px Impact, "Arial Black", sans-serif';
  ctx.fillText('20 MIN', W - 52, 98);
  ctx.fillStyle = '#FFFFFF';
  ctx.font = '700 24px "Segoe UI", Arial, sans-serif';
  ctx.fillText('Lil Uzi Vert', W - 52, 136);
  ctx.restore();

  // Bottom Crisp Pure-#FFFFFF Media Player Scrub Bar ("00:00:312 — || — 00:08:41")
  const elapsedMs = Math.floor((t - 7.70) * 1000);
  const secs = Math.floor(elapsedMs / 1000);
  const ms = String(elapsedMs % 1000).padStart(3, '0');
  const tc = `00:0${secs}:${ms}`;
  const prog = clamp((t - 7.93) / 1.85);

  ctx.save();
  ctx.fillStyle = 'rgba(10, 12, 20, 0.68)';
  roundRectPath(ctx, 180, 725, W - 360, 104, 20); ctx.fill();
  ctx.strokeStyle = 'rgba(255,255,255,0.20)'; ctx.lineWidth = 2; ctx.stroke();

  ctx.font = '700 20px Consolas, monospace'; ctx.fillStyle = '#FFFFFF';
  ctx.textAlign = 'left'; ctx.fillText(tc, 212, 758);
  ctx.textAlign = 'right'; ctx.fillText('00:08:41', W - 212, 758);

  // Progress track
  ctx.fillStyle = 'rgba(255,255,255,0.34)';
  roundRectPath(ctx, 345, 748, W - 690, 8, 4); ctx.fill();
  ctx.fillStyle = '#FFFFFF';
  roundRectPath(ctx, 345, 748, (W - 690) * (0.22 + prog * 0.55), 8, 4); ctx.fill();
  ctx.beginPath(); ctx.arc(345 + (W - 690) * (0.22 + prog * 0.55), 752, 10, 0, Math.PI * 2); ctx.fill();

  // Pure #FFFFFF vector transport icons (no dim emoji rendering!)
  const my = 798;
  ctx.fillStyle = '#FFFFFF';
  // Prev
  ctx.fillRect(W * 0.5 - 102, my - 12, 5, 24);
  ctx.beginPath(); ctx.moveTo(W * 0.5 - 94, my); ctx.lineTo(W * 0.5 - 74, my - 12); ctx.lineTo(W * 0.5 - 74, my + 12); ctx.closePath(); ctx.fill();
  // Pause
  ctx.fillRect(W * 0.5 - 12, my - 13, 8, 26);
  ctx.fillRect(W * 0.5 + 4, my - 13, 8, 26);
  // Next
  ctx.fillRect(W * 0.5 + 97, my - 12, 5, 24);
  ctx.beginPath(); ctx.moveTo(W * 0.5 + 94, my); ctx.lineTo(W * 0.5 + 74, my - 12); ctx.lineTo(W * 0.5 + 74, my + 12); ctx.closePath(); ctx.fill();
  ctx.restore();
}

// =============================================================================
// 14. SHOTS #11-#12: FULL-BLEED #000000 FINE PIXEL-SPARKLE VORTEX SEAL + DUAL LOCKUP
// =============================================================================
export function drawPixelatedShurikenOutro(ctx, t, optLogoImg, infWhiteCanvas) {
  const lt = t - 9.767;
  ctx.fillStyle = '#000000';
  ctx.fillRect(0, 0, W, H);

  const isSolo = t >= 11.42;
  // Smooth organic luminous disintegration into pure #000000 cleanly by 11.98s!
  const soloFade = isSolo ? clamp(1.0 - smoothstep(11.42, 11.98, t)) : 1.0;
  const sealAppear = smoothstep(0.24, 0.58, lt);
  const sealSc = isSolo ? lerp(0.95, 0.78, clamp((t - 11.55) / 0.78)) : lerp(0.55, 0.96, easeOutBack(sealAppear));
  const spin = lt * 3.4;

  if (sealAppear > 0.01 && soloFade > 0.01) {
    // Luminous warm-gold & ice-cyan HDR core bloom behind fine pixel vortex!
    drawSmoothGlow(ctx, W * 0.5, H * 0.5, 240 * sealSc, 255, 224, 168, 0.42 * soloFade);
    drawSmoothGlow(ctx, W * 0.5, H * 0.5, 145 * sealSc, 140, 210, 255, 0.32 * soloFade);

    // Fine-grained glowing pixel-sparkle spiral vortex (NO thick sawblade scanlines!)
    const disintegrate = isSolo ? smoothstep(11.55, 12.15, t) : 0.0;
    const armCount = 8;
    const pxStep = 4; // Crisp fine 4px pixel sparkle grains!
    ctx.save();
    for (let arm = 0; arm < armCount; arm++) {
      const baseA = (arm / armCount) * Math.PI * 2 + spin;
      for (let k = 0; k < 28; k++) {
        const u = k / 28;
        const rad = (28 + u * 116 + disintegrate * (45 + (k % 5) * 18)) * sealSc;
        const ang = baseA + u * 1.45;
        const jitterX = Math.sin(arm * 13 + k * 7) * (3 + disintegrate * 16);
        const jitterY = Math.cos(arm * 11 + k * 5) * (3 + disintegrate * 16);
        const rawX = W * 0.5 + Math.cos(ang) * rad + jitterX;
        const rawY = H * 0.5 + Math.sin(ang) * rad + jitterY;
        // Snap to crisp pixel grid!
        const gx = Math.round(rawX / pxStep) * pxStep;
        const gy = Math.round(rawY / pxStep) * pxStep;
        const alpha = (1 - u * 0.75) * soloFade * (0.65 + 0.35 * Math.sin(lt * 16 + k + arm));
        const warm = (k + arm) % 3 !== 0;
        ctx.fillStyle = warm
          ? `rgba(255, 244, 214, ${clamp(alpha).toFixed(3)})`
          : `rgba(186, 232, 255, ${clamp(alpha).toFixed(3)})`;
        const pSz = (k < 10 ? 5 : 3);
        ctx.fillRect(gx, gy, pSz, pSz);
      }
    }

    // Crisp luminous inner pixel-ring & tiny ∞ emblem
    ctx.strokeStyle = `rgba(255, 248, 228, ${(0.72 * soloFade).toFixed(3)})`;
    ctx.lineWidth = 3;
    ctx.beginPath(); ctx.arc(W * 0.5, H * 0.5, 44 * sealSc, 0, Math.PI * 2); ctx.stroke();

    if (infWhiteCanvas) {
      ctx.globalAlpha = 0.92 * soloFade;
      ctx.drawImage(infWhiteCanvas, W * 0.5 - 28 * sealSc, H * 0.5 - 28 * sealSc, 56 * sealSc, 56 * sealSc);
    }
    ctx.restore();
  }

  // Dual Chromed Brand Lockups flanking pixel vortex (9.77-11.55s)
  if (!isSolo) {
    const wordFade = t > 11.10 ? clamp(1 - (t - 11.10) / 0.45) : smoothstep(0.0, 0.25, lt);
    ctx.save();
    ctx.globalAlpha = wordFade;

    // Left Crisp Chrome-Violet Brand Mark: "RLNC / 10X MULTIPATH"
    drawSmoothGlow(ctx, 245, H * 0.5, 165, 192, 132, 252, 0.34 * wordFade);
    const rg = ctx.createLinearGradient(0, H * 0.5 - 42, 0, H * 0.5 + 24);
    rg.addColorStop(0.0, '#FFFFFF');
    rg.addColorStop(0.5, '#E9D5FF');
    rg.addColorStop(1.0, '#C084FC');
    ctx.shadowColor = '#A855F7'; ctx.shadowBlur = 16;
    ctx.fillStyle = rg;
    ctx.font = 'italic 900 74px Impact, "Arial Black", sans-serif';
    ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.fillText('RLNC', 245, H * 0.5 - 8);
    ctx.shadowBlur = 8;
    ctx.fillStyle = '#E9D5FF';
    ctx.font = '700 19px Consolas, monospace';
    ctx.fillText('10X MULTIPATH', 245, H * 0.5 + 42);
    drawFourPointStar(ctx, 315, H * 0.5 - 36, 16, 3.5, '#FFFFFF');

    // Right Official ∞ptimum Wordmark w/ Metallic Specular Glow + 4-Point Star Glint!
    drawSmoothGlow(ctx, 835, H * 0.5, 185, 96, 165, 250, 0.38 * wordFade);
    ctx.shadowColor = '#93C5FD'; ctx.shadowBlur = 20;
    if (optLogoImg) {
      ctx.drawImage(optLogoImg, 685, H * 0.5 - 35, 300, 71);
    }
    drawFourPointStar(ctx, 735, H * 0.5 - 26, 18, 4, '#FFFFFF');
    drawFourPointStar(ctx, 962, H * 0.5 + 20, 12, 2.5, '#BAE6FD');
    ctx.restore();
  }
}
