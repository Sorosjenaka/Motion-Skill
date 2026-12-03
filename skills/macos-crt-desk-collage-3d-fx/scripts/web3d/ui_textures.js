// V2 High-Resolution Procedural Textures for 13.mp4 GPU Clone:
// Dark charcoal-teal 2048x2048 cutting mat, moody dark plum macOS wallpaper,
// crisp 8-icon Dock, upright SF Pro Notes with visible header at 5.35s, distressed punk poster,
// and realistic monochrome anime cemetery still.

export function roundRectPath(ctx, x, y, w, h, r) {
  ctx.beginPath();
  ctx.moveTo(x + r, y);
  ctx.arcTo(x + w, y, x + w, y + h, r);
  ctx.arcTo(x + w, y + h, x, y + h, r);
  ctx.arcTo(x, y + h, x, y, r);
  ctx.arcTo(x, y, x + w, y, r);
  ctx.closePath();
}

// -----------------------------------------------------------------------------
// 1. MOODY DARK CHARCOAL-TEAL 2048x2048 SELF-HEALING CUTTING MAT (#153738)
// -----------------------------------------------------------------------------
export function createCuttingMatCanvas() {
  const S = 2048;
  const c = document.createElement('canvas');
  c.width = S; c.height = S;
  const ctx = c.getContext('2d');

  // Authentic moody dark charcoal-teal cutting mat (#183F40 -> #0F292B)
  const bg = ctx.createRadialGradient(S * 0.48, S * 0.48, 120, S * 0.5, S * 0.5, S * 0.78);
  bg.addColorStop(0, '#1B4648');
  bg.addColorStop(0.55, '#153738');
  bg.addColorStop(1, '#0D2325');
  ctx.fillStyle = bg;
  ctx.fillRect(0, 0, S, S);

  // Fine vinyl grain & faint used blade scratches
  for (let i = 0; i < 4500; i++) {
    const gx = (i * 937) % S;
    const gy = (i * 571) % S;
    ctx.fillStyle = i % 2 === 0 ? 'rgba(255,255,255,0.02)' : 'rgba(0,0,0,0.04)';
    ctx.fillRect(gx, gy, 2, 2);
  }
  ctx.strokeStyle = 'rgba(6, 20, 22, 0.30)';
  ctx.lineWidth = 1.2;
  for (let i = 0; i < 65; i++) {
    const x0 = ((i * 389) % (S - 200)) + 100;
    const y0 = ((i * 613) % (S - 200)) + 100;
    const ang = ((i * 47) % 180) * Math.PI / 180;
    const len = 80 + (i % 5) * 45;
    ctx.beginPath();
    ctx.moveTo(x0, y0);
    ctx.lineTo(x0 + Math.cos(ang) * len, y0 + Math.sin(ang) * len);
    ctx.stroke();
  }

  const pad = 124;
  const gridW = S - pad * 2;
  const cells = 24;
  const step = gridW / cells;

  ctx.strokeStyle = 'rgba(138, 204, 198, 0.78)';
  ctx.lineWidth = 4.5;
  ctx.strokeRect(pad, pad, gridW, gridW);

  for (let i = 0; i <= cells; i++) {
    const p = pad + i * step;
    const major = i % 5 === 0;
    ctx.strokeStyle = major ? 'rgba(148, 212, 206, 0.70)' : 'rgba(120, 184, 178, 0.36)';
    ctx.lineWidth = major ? 2.8 : 1.4;
    ctx.beginPath();
    ctx.moveTo(p, pad); ctx.lineTo(p, S - pad);
    ctx.moveTo(pad, p); ctx.lineTo(S - pad, p);
    ctx.stroke();

    if (i < cells) {
      for (let sub = 1; sub < 5; sub++) {
        const sp = p + (step * sub) / 5;
        const tLen = sub === 2 ? 14 : 8;
        ctx.strokeStyle = 'rgba(145, 208, 202, 0.60)';
        ctx.lineWidth = 1.4;
        ctx.beginPath();
        ctx.moveTo(sp, pad); ctx.lineTo(sp, pad - tLen);
        ctx.moveTo(sp, S - pad); ctx.lineTo(sp, S - pad + tLen);
        ctx.moveTo(pad, sp); ctx.lineTo(pad - tLen, sp);
        ctx.moveTo(S - pad, sp); ctx.lineTo(S - pad + tLen, sp);
        ctx.stroke();
      }
    }

    if (i > 0 && i < cells) {
      ctx.fillStyle = 'rgba(175, 224, 218, 0.80)';
      ctx.font = 'bold 24px "Segoe UI", Arial, sans-serif';
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillText(String(i), p, pad - 32);
      ctx.fillText(String(i), p, S - pad + 32);
      ctx.fillText(String(i), pad - 32, p);
      ctx.fillText(String(i), S - pad + 32, p);
    }
  }

  ctx.save();
  ctx.setLineDash([14, 10]);
  ctx.strokeStyle = 'rgba(138, 204, 198, 0.38)';
  ctx.lineWidth = 2.0;
  ctx.beginPath();
  ctx.moveTo(pad, S - pad); ctx.lineTo(S - pad, pad);
  ctx.moveTo(pad, pad); ctx.lineTo(S - pad, S - pad);
  ctx.stroke();
  ctx.restore();

  return c;
}

// -----------------------------------------------------------------------------
// 2. MOODY DARK PLUM-CHARCOAL MACOS WALLPAPER (#241D2E — NOT NEON PURPLE!)
// -----------------------------------------------------------------------------
export function createMacWallpaperCanvas() {
  const c = document.createElement('canvas');
  c.width = 1024; c.height = 1024;
  const ctx = c.getContext('2d');
  const g = ctx.createLinearGradient(0, 0, 1024, 1024);
  g.addColorStop(0, '#14111A');
  g.addColorStop(0.42, '#241D2E');
  g.addColorStop(0.75, '#2A2034');
  g.addColorStop(1, '#120F17');
  ctx.fillStyle = g;
  ctx.fillRect(0, 0, 1024, 1024);

  const blobs = [
    [240, 260, 340, 'rgba(72, 48, 98, 0.32)'],
    [800, 340, 360, 'rgba(54, 42, 86, 0.28)'],
    [520, 760, 420, 'rgba(78, 44, 92, 0.26)'],
  ];
  for (const [bx, by, br, col] of blobs) {
    const rg = ctx.createRadialGradient(bx, by, 10, bx, by, br);
    rg.addColorStop(0, col);
    rg.addColorStop(1, 'rgba(0,0,0,0)');
    ctx.fillStyle = rg;
    ctx.fillRect(0, 0, 1024, 1024);
  }
  return c;
}

// -----------------------------------------------------------------------------
// 3. MACOS 8-ICON GLASS DOCK (REFINED SCALE & SAFE MARGIN)
// -----------------------------------------------------------------------------
export function createMacDockCanvas() {
  const W = 980, H = 124;
  const c = document.createElement('canvas');
  c.width = W; c.height = H;
  const ctx = c.getContext('2d');
  ctx.clearRect(0, 0, W, H);

  roundRectPath(ctx, 22, 12, W - 44, H - 24, 28);
  ctx.fillStyle = 'rgba(28, 26, 34, 0.80)';
  ctx.fill();
  ctx.strokeStyle = 'rgba(255, 255, 255, 0.18)';
  ctx.lineWidth = 2;
  ctx.stroke();

  const iconSz = 70;
  const startX = 60;
  const gap = 102;
  const cy = H * 0.5;

  function drawIconBox(x, bg1, bg2) {
    const g = ctx.createLinearGradient(x, cy - iconSz / 2, x, cy + iconSz / 2);
    g.addColorStop(0, bg1);
    g.addColorStop(1, bg2);
    roundRectPath(ctx, x, cy - iconSz / 2, iconSz, iconSz, 16);
    ctx.fillStyle = g;
    ctx.fill();
  }

  let x = startX;
  drawIconBox(x, '#44A8FF', '#1C6CE8');
  ctx.save();
  roundRectPath(ctx, x, cy - iconSz / 2, iconSz, iconSz, 16);
  ctx.clip();
  ctx.fillStyle = '#E8F3FF';
  ctx.fillRect(x + iconSz * 0.48, cy - iconSz / 2, iconSz * 0.52, iconSz);
  ctx.fillStyle = '#113058';
  ctx.fillRect(x + 19, cy - 13, 5, 10);
  ctx.fillRect(x + 46, cy - 13, 5, 10);
  ctx.strokeStyle = '#113058';
  ctx.lineWidth = 3.2;
  ctx.beginPath(); ctx.arc(x + iconSz * 0.5, cy + 4, 17, 0.2, Math.PI - 0.2); ctx.stroke();
  ctx.restore();

  x += gap;
  drawIconBox(x, '#F7FAFF', '#D6E4F5');
  ctx.strokeStyle = '#3896FF'; ctx.lineWidth = 5;
  ctx.beginPath(); ctx.arc(x + 35, cy, 17, 0, Math.PI * 1.45); ctx.stroke();
  ctx.fillStyle = '#FF9B26'; ctx.beginPath(); ctx.arc(x + 45, cy - 11, 7, 0, Math.PI * 2); ctx.fill();

  x += gap;
  drawIconBox(x, '#FFFFFF', '#E4E8F0');
  ctx.fillStyle = '#2494FF'; ctx.beginPath(); ctx.arc(x + 35, cy, 27, 0, Math.PI * 2); ctx.fill();
  ctx.fillStyle = '#FF3B30'; ctx.beginPath(); ctx.moveTo(x + 35, cy - 6); ctx.lineTo(x + 53, cy - 18); ctx.lineTo(x + 41, cy); ctx.closePath(); ctx.fill();
  ctx.fillStyle = '#FFFFFF'; ctx.beginPath(); ctx.moveTo(x + 35, cy + 6); ctx.lineTo(x + 17, cy + 18); ctx.lineTo(x + 29, cy); ctx.closePath(); ctx.fill();

  x += gap;
  drawIconBox(x, '#F5F5F7', '#CFD3DC');
  ctx.fillStyle = '#F5C428'; roundRectPath(ctx, x, cy - iconSz / 2, iconSz, 17, 12); ctx.fill();
  ctx.strokeStyle = '#9EA4B0'; ctx.lineWidth = 2.2;
  for (let l = 0; l < 3; l++) {
    ctx.beginPath(); ctx.moveTo(x + 11, cy - 5 + l * 12); ctx.lineTo(x + iconSz - 11, cy - 5 + l * 12); ctx.stroke();
  }

  x += gap;
  drawIconBox(x, '#FF5B75', '#E82042');
  ctx.fillStyle = '#FFFFFF';
  ctx.fillRect(x + 26, cy - 15, 5, 30); ctx.fillRect(x + 45, cy - 19, 5, 30); ctx.fillRect(x + 26, cy - 19, 24, 7);
  ctx.beginPath(); ctx.arc(x + 24, cy + 15, 7, 0, Math.PI * 2); ctx.arc(x + 43, cy + 11, 7, 0, Math.PI * 2); ctx.fill();

  x += gap;
  drawIconBox(x, '#FF6838', '#D62828');
  ctx.fillStyle = '#FFFFFF';
  ctx.beginPath(); ctx.moveTo(x + 26, cy - 15); ctx.lineTo(x + 50, cy); ctx.lineTo(x + 26, cy + 15); ctx.closePath(); ctx.fill();

  x += gap;
  drawIconBox(x, '#00006B', '#000048');
  ctx.strokeStyle = '#9999FF'; ctx.lineWidth = 2.8;
  roundRectPath(ctx, x + 2, cy - iconSz / 2 + 2, iconSz - 4, iconSz - 4, 14); ctx.stroke();
  ctx.fillStyle = '#9A9AFF'; ctx.font = 'bold 34px "Segoe UI", Arial, sans-serif';
  ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
  ctx.fillText('Ae', x + iconSz * 0.5, cy + 2);
  ctx.fillStyle = 'rgba(255,255,255,0.85)';
  ctx.beginPath(); ctx.arc(x + iconSz * 0.5, cy + iconSz / 2 + 7, 3.0, 0, Math.PI * 2); ctx.fill();

  x += gap - 14;
  ctx.strokeStyle = 'rgba(255,255,255,0.24)'; ctx.lineWidth = 2;
  ctx.beginPath(); ctx.moveTo(x, cy - 26); ctx.lineTo(x, cy + 26); ctx.stroke();

  x += 26;
  ctx.fillStyle = '#B4BAC4';
  ctx.beginPath();
  ctx.moveTo(x + 11, cy - 22); ctx.lineTo(x + 55, cy - 22);
  ctx.lineTo(x + 48, cy + 28); ctx.lineTo(x + 18, cy + 28);
  ctx.closePath(); ctx.fill();
  ctx.strokeStyle = '#626872'; ctx.lineWidth = 2.2;
  for (let gx = 22; gx <= 44; gx += 7) {
    ctx.beginPath(); ctx.moveTo(x + gx, cy - 16); ctx.lineTo(x + gx, cy + 22); ctx.stroke();
  }

  return c;
}

// -----------------------------------------------------------------------------
// 4. MACOS PREVIEW/PHOTOS DARK WINDOW FRAME CHROME
// -----------------------------------------------------------------------------
export function createMacPreviewChromeCanvas() {
  const W = 1024, H = 1024;
  const c = document.createElement('canvas');
  c.width = W; c.height = H;
  const ctx = c.getContext('2d');
  ctx.clearRect(0, 0, W, H);

  roundRectPath(ctx, 0, 0, W, H, 24);
  ctx.fillStyle = '#1E1E20';
  ctx.fill();
  ctx.clearRect(12, 86, W - 24, H - 98);

  ctx.strokeStyle = 'rgba(255,255,255,0.14)';
  ctx.lineWidth = 2;
  roundRectPath(ctx, 1, 1, W - 2, H - 2, 24);
  ctx.stroke();
  ctx.beginPath(); ctx.moveTo(0, 86); ctx.lineTo(W, 86); ctx.stroke();

  ['#FF5F57', '#FEBC2E', '#28C840'].forEach((col, i) => {
    ctx.fillStyle = col;
    ctx.beginPath(); ctx.arc(36 + i * 26, 43, 8, 0, Math.PI * 2); ctx.fill();
  });

  ctx.strokeStyle = '#C8C8CC'; ctx.lineWidth = 2.8;
  ctx.beginPath(); ctx.moveTo(150, 33); ctx.lineTo(138, 43); ctx.lineTo(150, 53); ctx.stroke();

  ctx.fillStyle = '#E6E6EA';
  ctx.font = '600 22px "Segoe UI", Arial, sans-serif';
  ctx.textAlign = 'center';
  ctx.fillText('7 April 2026 12.14.21 PM', W * 0.5, 41);
  ctx.fillStyle = '#8E8E96';
  ctx.font = '500 17px "Segoe UI", Arial, sans-serif';
  ctx.fillText('1 of 1', W * 0.5, 65);

  ctx.strokeStyle = '#C8C8CE'; ctx.fillStyle = '#C8C8CE'; ctx.lineWidth = 2.2;
  ctx.beginPath(); ctx.arc(690, 43, 12, 0, Math.PI * 2); ctx.stroke();
  ctx.font = 'bold 16px Georgia, serif'; ctx.fillText('i', 690, 49);
  ctx.strokeRect(732, 36, 20, 18);
  ctx.beginPath(); ctx.moveTo(742, 41); ctx.lineTo(742, 25); ctx.moveTo(736, 31); ctx.lineTo(742, 25); ctx.lineTo(748, 31); ctx.stroke();
  ctx.beginPath();
  ctx.arc(786, 39, 6, Math.PI, 0); ctx.arc(798, 39, 6, Math.PI, 0); ctx.lineTo(792, 53); ctx.closePath(); ctx.stroke();
  ctx.beginPath(); ctx.arc(838, 43, 11, 0, Math.PI * 2); ctx.stroke();
  ctx.beginPath(); ctx.moveTo(834, 48); ctx.lineTo(843, 37); ctx.stroke();
  roundRectPath(ctx, 886, 25, 94, 36, 10);
  ctx.fillStyle = 'rgba(255,255,255,0.12)'; ctx.fill();
  ctx.fillStyle = '#F0F0F4'; ctx.font = '600 19px "Segoe UI", Arial, sans-serif'; ctx.fillText('Edit', 933, 49);

  return c;
}

// -----------------------------------------------------------------------------
// 5. PAINTERLY ATMOSPHERIC MONOCHROME ANIME CEMETERY (CLOUDY SKY + WHITE CROSSES + MISTY DEPTH + SWOOPING CROWS!)
// -----------------------------------------------------------------------------
export function drawCemeteryScene(ctx, W, H, lt) {
  // V4 PAINTERLY ANIME OVERCAST CEMETERY (Chainsaw Man matte-painting aesthetic: stormy clouds, dense organic crosses, subtle haze, natural crow flock!)
  const sky = ctx.createLinearGradient(0, 0, 0, H * 0.70);
  sky.addColorStop(0.00, '#20262E');
  sky.addColorStop(0.28, '#46505B');
  sky.addColorStop(0.62, '#88939F');
  sky.addColorStop(0.88, '#B8C1CA');
  sky.addColorStop(1.00, '#CBD3DB');
  ctx.fillStyle = sky;
  ctx.fillRect(0, 0, W, H);

  // Diagonal pale overcast light shafts breaking through storm clouds
  ctx.save();
  ctx.filter = 'blur(28px)';
  for (let s = 0; s < 4; s++) {
    const sx = W * (0.18 + s * 0.22) + lt * 16;
    const grad = ctx.createLinearGradient(sx, 0, sx - 120, H * 0.68);
    grad.addColorStop(0, 'rgba(225, 232, 240, 0.20)');
    grad.addColorStop(1, 'rgba(225, 232, 240, 0.0)');
    ctx.fillStyle = grad;
    ctx.beginPath();
    ctx.moveTo(sx - 55, 0); ctx.lineTo(sx + 65, 0);
    ctx.lineTo(sx - 60, H * 0.68); ctx.lineTo(sx - 180, H * 0.68);
    ctx.closePath();
    ctx.fill();
  }
  ctx.restore();

  // Multi-octave painterly overcast storm clouds (deep atmospheric layers)
  ctx.save();
  ctx.filter = 'blur(22px)';
  for (let i = 0; i < 36; i++) {
    const cx = ((i * 127 + lt * (22 + (i % 5) * 8)) % (W + 460)) - 230;
    const cy = 28 + (i % 7) * 76 + Math.sin(i * 2.3) * 28;
    const rx = 140 + (i % 4) * 85;
    const ry = 36 + (i % 3) * 28;
    ctx.fillStyle = i % 3 === 0
      ? 'rgba(224, 230, 238, 0.36)'
      : i % 3 === 1
        ? 'rgba(30, 36, 44, 0.38)'
        : 'rgba(66, 76, 88, 0.30)';
    ctx.beginPath(); ctx.ellipse(cx, cy, rx, ry, (i % 2 ? 0.08 : -0.06), 0, Math.PI * 2); ctx.fill();
  }
  ctx.restore();

  // Distant atmospheric ridge + blurred horizon tree-line & tiny silhouette crosses
  ctx.save();
  ctx.filter = 'blur(5px)';
  ctx.fillStyle = '#38404A';
  ctx.beginPath();
  ctx.moveTo(0, H * 0.59);
  for (let x = 0; x <= W; x += 48) {
    const ridge = Math.sin(x * 0.008) * 18 + Math.cos(x * 0.021) * 9 + Math.sin(x * 0.055) * 4;
    ctx.lineTo(x, H * 0.575 + ridge);
  }
  ctx.lineTo(W, H); ctx.lineTo(0, H); ctx.closePath();
  ctx.fill();
  ctx.restore();

  // Dark weathered hillside ground with subtle misty slope gradient
  const gnd = ctx.createLinearGradient(0, H * 0.56, 0, H);
  gnd.addColorStop(0.00, '#4E5761');
  gnd.addColorStop(0.22, '#2B3139');
  gnd.addColorStop(0.60, '#181C21');
  gnd.addColorStop(1.00, '#0C0E12');
  ctx.fillStyle = gnd;
  ctx.fillRect(0, H * 0.57, W, H * 0.43);

  // Subtle central damp stone gravel walkway receding into cemetery mist
  const pathGrad = ctx.createLinearGradient(0, H * 0.57, 0, H);
  pathGrad.addColorStop(0, 'rgba(130, 140, 150, 0.18)');
  pathGrad.addColorStop(0.5, 'rgba(70, 78, 86, 0.22)');
  pathGrad.addColorStop(1, 'rgba(22, 26, 32, 0.08)');
  ctx.fillStyle = pathGrad;
  ctx.beginPath();
  ctx.moveTo(W * 0.46, H * 0.57);
  ctx.lineTo(W * 0.56, H * 0.57);
  ctx.lineTo(W * 0.68, H);
  ctx.lineTo(W * 0.34, H);
  ctx.closePath();
  ctx.fill();

  // 5 Organic Depth-of-Field Rows of Asymmetric Weathered Crosses, Slanted Slabs & Monuments
  const rows = 5;
  for (let r = 0; r < rows; r++) {
    const depth = r / (rows - 1);
    const yBase = H * (0.60 + depth * 0.36);
    const count = 18 - r * 3;
    const scale = 0.24 + depth * 1.05;

    ctx.save();
    if (r === 0) ctx.filter = 'blur(3.2px)';
    else if (r === 1) ctx.filter = 'blur(1.8px)';
    else if (r === 4) ctx.filter = 'blur(2.4px)'; // Foreground shallow DOF!
    ctx.globalAlpha = 0.40 + depth * 0.56;

    for (let j = 0; j < count; j++) {
      const u = (j + 0.5) / count;
      if (r >= 2 && u > 0.38 && u < 0.64) continue; // Keep central walkway open for figures
      const hash = Math.sin(r * 19.7 + j * 11.3) * 43758.5453;
      const rnd = hash - Math.floor(hash);
      const x = (u - 0.5) * W * (0.98 + depth * 0.30) + W * 0.5 + (rnd - 0.5) * 42;
      const tilt = (rnd - 0.5) * 0.12;
      const hVar = 0.78 + ((j * 7 + r * 3) % 5) * 0.11;

      ctx.save();
      ctx.translate(x, yBase + (rnd - 0.5) * 14);
      ctx.rotate(tilt);

      const kind = (j + r * 2) % 3;
      if (kind === 0 || kind === 1) {
        // Weathered narrow stone/timber cemetery cross (authentic slender proportions!)
        const cw = 9.5 * scale, ch = 78 * scale * hVar;
        ctx.fillStyle = r < 2 ? '#8A949E' : (r === 4 ? '#1E2329' : '#ADB6BF');
        ctx.fillRect(-cw * 0.5, -ch, cw, ch);
        ctx.fillRect(-cw * 2.15, -ch * 0.78, cw * 4.3, cw * 0.88);
        // Right-side weathered shadow & base mound
        ctx.fillStyle = 'rgba(14, 18, 24, 0.62)';
        ctx.fillRect(cw * 0.10, -ch, cw * 0.40, ch);
        ctx.fillRect(-cw * 2.15, -ch * 0.78 + cw * 0.55, cw * 4.3, cw * 0.33);
      } else {
        // Chipped rectangular obelisk/headstone monument
        const sw = 26 * scale, sh = 66 * scale * hVar;
        ctx.fillStyle = r < 2 ? '#4C555F' : (r === 4 ? '#161A20' : '#2C333B');
        ctx.beginPath();
        ctx.moveTo(-sw * 0.48, 0);
        ctx.lineTo(-sw * 0.44, -sh * 0.88);
        ctx.lineTo(-sw * 0.10, -sh);
        ctx.lineTo(sw * 0.44, -sh * 0.90);
        ctx.lineTo(sw * 0.48, 0);
        ctx.closePath();
        ctx.fill();
        ctx.fillStyle = 'rgba(195, 206, 218, 0.28)';
        ctx.fillRect(-sw * 0.44, -sh * 0.86, sw * 0.16, sh * 0.84);
      }
      ctx.restore();
    }
    ctx.restore();

    // Inter-row ground fog haze for realistic cemetery depth!
    if (r === 1 || r === 2) {
      const band = ctx.createLinearGradient(0, yBase - 65, 0, yBase + 45);
      band.addColorStop(0, 'rgba(182, 194, 206, 0.0)');
      band.addColorStop(0.5, r === 1 ? 'rgba(176, 188, 200, 0.24)' : 'rgba(164, 176, 188, 0.16)');
      band.addColorStop(1, 'rgba(18, 22, 28, 0.0)');
      ctx.fillStyle = band;
      ctx.fillRect(0, yBase - 65, W, 110);
    }

    // Natural slim anime suited silhouettes (trenchcoat + wind sway + pale atmospheric rim!)
    if (r === 2) {
      const drawAnimeSilhouette = (fx, fy, sc, hasLongHair) => {
        ctx.save();
        ctx.translate(fx, fy);
        ctx.scale(sc, sc);
        ctx.globalAlpha = 0.90;
        const sway = Math.sin(lt * 4.5 + fx) * 3.5;

        // Legs / dark trousers
        ctx.fillStyle = '#0F1318';
        ctx.fillRect(-13, 68, 10, 62);
        ctx.fillRect(3, 68, 10, 62);

        // Slim tailored dark anime overcoat with wind-swept hem
        ctx.fillStyle = '#14181F';
        ctx.beginPath();
        ctx.moveTo(-20, -28);
        ctx.quadraticCurveTo(-24, 16, -28 + sway, 92);
        ctx.lineTo(27 + sway * 0.8, 90);
        ctx.quadraticCurveTo(23, 18, 20, -28);
        ctx.closePath();
        ctx.fill();

        // Pale grey sky rim light along left shoulder
        ctx.strokeStyle = 'rgba(205, 215, 226, 0.35)';
        ctx.lineWidth = 2.0;
        ctx.beginPath();
        ctx.moveTo(-20, -28); ctx.quadraticCurveTo(-24, 12, -26 + sway, 72);
        ctx.stroke();

        // Crisp white shirt collar + thin dark tie
        ctx.fillStyle = '#CFD8E0';
        ctx.beginPath();
        ctx.moveTo(-6, -29); ctx.lineTo(6, -29); ctx.lineTo(0, -4); ctx.closePath();
        ctx.fill();
        ctx.fillStyle = '#0D1015';
        ctx.fillRect(-1.8, -26, 3.6, 26);

        // Neck + slim anime head + tousled hair silhouette (NOT a round chess pawn!)
        ctx.fillStyle = '#171C24';
        ctx.fillRect(-4, -38, 8, 11);
        ctx.beginPath();
        ctx.ellipse(0, -49, 10.5, 13, 0, 0, Math.PI * 2);
        ctx.fill();

        if (hasLongHair) {
          ctx.beginPath();
          ctx.moveTo(-11, -54);
          ctx.quadraticCurveTo(-18 + sway * 0.6, -12, -14 + sway, 24);
          ctx.lineTo(13 + sway * 0.7, 22);
          ctx.quadraticCurveTo(17, -14, 11, -54);
          ctx.closePath();
          ctx.fill();
        } else {
          // Spiky anime hair tufts
          ctx.beginPath();
          ctx.moveTo(-12, -52); ctx.lineTo(-14, -60); ctx.lineTo(-6, -59);
          ctx.lineTo(0, -64); ctx.lineTo(7, -60); ctx.lineTo(14, -56); ctx.lineTo(11, -48);
          ctx.closePath();
          ctx.fill();
        }
        ctx.restore();
      };
      drawAnimeSilhouette(W * 0.455, H * 0.675, 0.96, false);
      drawAnimeSilhouette(W * 0.565, H * 0.682, 0.92, true);
    }
  }

  // Natural erratic flock of dark anime crows (realistic sleek wing silhouettes, small-to-mid scale + slight motion blur!)
  const crows = [
    [0.14, 0.19, 0.58, 1.1, 0.4, 0.8],
    [0.24, 0.14, 0.42, 0.9, 1.3, 1.2],
    [0.34, 0.25, 0.66, 1.2, 2.1, 0.6],
    [0.54, 0.16, 0.48, 0.8, 3.0, 1.0],
    [0.68, 0.22, 0.74, 1.3, 4.2, 0.7],
    [0.79, 0.18, 0.46, 1.0, 2.7, 1.1],
    [0.44, 0.34, 1.08, 1.5, 0.9, 1.8], // Closest fast swooping dark crow with subtle motion blur
    [0.28, 0.39, 0.38, 0.95, 5.1, 1.4],
    [0.62, 0.31, 0.52, 1.15, 3.8, 0.9],
  ];
  for (const [cx0, cy0, sc, spd, ph, blr] of crows) {
    const x = (cx0 + lt * 0.20 * spd) * W;
    const y = (cy0 + lt * 0.08 * spd + Math.sin(lt * 8 + ph) * 0.014) * H;
    const flap = Math.sin(lt * 15 + ph) * 14 * sc;
    ctx.save();
    ctx.filter = `blur(${blr}px)`;
    ctx.translate(x, y);
    ctx.rotate(-0.18 + Math.sin(lt * 5 + ph) * 0.10);
    ctx.fillStyle = sc > 0.9 ? '#0C0F14' : 'rgba(20, 25, 32, 0.85)';
    // Sleek angled crow body + tail feathers
    ctx.beginPath();
    ctx.moveTo(-18 * sc, 2 * sc);
    ctx.quadraticCurveTo(0, -5 * sc, 16 * sc, -1 * sc);
    ctx.quadraticCurveTo(2 * sc, 5 * sc, -18 * sc, 2 * sc);
    ctx.fill();
    // Swept pointed crow wings (curved feather silhouette, NOT bat scallops)
    ctx.beginPath();
    ctx.moveTo(-3 * sc, -1 * sc);
    ctx.quadraticCurveTo(-18 * sc, -22 * sc + flap, -36 * sc, -10 * sc + flap * 1.15);
    ctx.quadraticCurveTo(-16 * sc, -4 * sc + flap * 0.45, 2 * sc, 2 * sc);
    ctx.closePath(); ctx.fill();
    ctx.beginPath();
    ctx.moveTo(3 * sc, -2 * sc);
    ctx.quadraticCurveTo(16 * sc, -24 * sc + flap * 0.9, 34 * sc, -12 * sc + flap * 1.1);
    ctx.quadraticCurveTo(14 * sc, -4 * sc + flap * 0.4, -1 * sc, 2 * sc);
    ctx.closePath(); ctx.fill();
    ctx.restore();
  }

  // Fine organic cinema film grain + subtle dark overcast vignette
  for (let i = 0; i < 4200; i++) {
    ctx.fillStyle = i % 2 === 0 ? 'rgba(255,255,255,0.032)' : 'rgba(0,0,0,0.055)';
    ctx.fillRect((i * 823 + Math.floor(lt * 197)) % W, (i * 547 + Math.floor(lt * 131)) % H, 2, 2);
  }
  const vig = ctx.createRadialGradient(W * 0.5, H * 0.48, W * 0.22, W * 0.5, H * 0.5, W * 0.72);
  vig.addColorStop(0, 'rgba(0,0,0,0)');
  vig.addColorStop(1, 'rgba(8, 10, 14, 0.60)');
  ctx.fillStyle = vig;
  ctx.fillRect(0, 0, W, H);
}

// -----------------------------------------------------------------------------
// 6. MACOS DARK-MODE NOTES WINDOW LIVE CANVAS (V2: UPRIGHT SF PRO + VISIBLE HEADER AT 5.35s!)
// -----------------------------------------------------------------------------
export function drawMacNotesWindow(ctx, W, H, lt) {
  ctx.clearRect(0, 0, W, H);
  roundRectPath(ctx, 0, 0, W, H, 22);
  ctx.fillStyle = '#1B1B1D';
  ctx.fill();

  ctx.save();
  roundRectPath(ctx, 0, 0, W, H, 22);
  ctx.clip();

  // Left sidebar (#242427) — narrower so tight zoom cleanly crops it off-left!
  ctx.fillStyle = '#242427';
  ctx.fillRect(0, 0, 175, H);
  ctx.strokeStyle = 'rgba(255,255,255,0.08)';
  ctx.lineWidth = 2;
  ctx.beginPath(); ctx.moveTo(175, 0); ctx.lineTo(175, H); ctx.stroke();

  // Mustard-gold selected sidebar card (#9E7B22)
  roundRectPath(ctx, 12, 104, 150, 98, 12);
  ctx.fillStyle = '#9E7B22';
  ctx.fill();
  ctx.fillStyle = '#FFFFFF';
  ctx.font = '700 20px "Segoe UI", Arial, sans-serif';
  ctx.textAlign = 'left';
  ctx.fillText('Additional', 22, 140);
  ctx.fillStyle = 'rgba(255,255,255,0.78)';
  ctx.font = '500 16px "Segoe UI", Arial, sans-serif';
  ctx.fillText('14:10  text', 22, 170);

  // Top Notes toolbar (#27272A)
  ctx.fillStyle = '#27272A';
  ctx.fillRect(0, 0, W, 76);
  ctx.strokeStyle = 'rgba(255,255,255,0.10)';
  ctx.beginPath(); ctx.moveTo(0, 76); ctx.lineTo(W, 76); ctx.stroke();

  ctx.strokeStyle = '#BDBDC4'; ctx.fillStyle = '#BDBDC4'; ctx.lineWidth = 2.2;
  ctx.strokeRect(24, 24, 26, 22); ctx.beginPath(); ctx.moveTo(34, 24); ctx.lineTo(34, 46); ctx.stroke();
  ctx.strokeRect(210, 26, 20, 22); ctx.beginPath(); ctx.moveTo(206, 26); ctx.lineTo(234, 26); ctx.stroke();
  ctx.strokeRect(290, 26, 22, 22); ctx.beginPath(); ctx.moveTo(302, 36); ctx.lineTo(318, 22); ctx.stroke();
  ctx.font = '600 24px "Segoe UI", Arial, sans-serif'; ctx.fillText('Aa', 392, 46);
  for (let r = 0; r < 3; r++) {
    ctx.beginPath(); ctx.arc(474, 27 + r * 9, 2.6, 0, Math.PI * 2); ctx.fill();
    ctx.beginPath(); ctx.moveTo(484, 27 + r * 9); ctx.lineTo(506, 27 + r * 9); ctx.stroke();
  }
  ctx.strokeRect(552, 25, 26, 20);
  ctx.beginPath(); ctx.moveTo(565, 25); ctx.lineTo(565, 45); ctx.moveTo(552, 35); ctx.lineTo(578, 35); ctx.stroke();
  ctx.strokeRect(634, 25, 28, 20);
  ctx.strokeRect(722, 29, 18, 16);
  ctx.beginPath(); ctx.moveTo(731, 33); ctx.lineTo(731, 19); ctx.moveTo(725, 25); ctx.lineTo(731, 19); ctx.lineTo(737, 25); ctx.stroke();
  ctx.font = '700 22px "Segoe UI", Arial, sans-serif'; ctx.fillText('>>', 804, 45);

  // V5 QC FIX: Keep "Smoking puffing gas ⚠️" cleanly BELOW toolbar (y=152 vs toolbar bottom y=76) & fade timestamp smoothly -> ZERO overlap!
  const scrollU = Math.max(0, Math.min(1, (lt - 0.80) / 0.30));
  const easeScroll = 1 - Math.pow(1 - scrollU, 3);
  const scrollY = easeScroll * 52;

  // Timestamp "8 September 2026 2.10 PM" fades out cleanly as UP scrolls in (zero collision!)
  const tsAlpha = Math.max(0, 1 - easeScroll * 1.65);
  if (tsAlpha > 0.01) {
    ctx.save();
    ctx.globalAlpha = tsAlpha;
    ctx.fillStyle = '#8A8A92';
    ctx.font = '500 20px "Segoe UI", Arial, sans-serif';
    ctx.textAlign = 'center';
    ctx.fillText('8 September 2026 2.10 PM', 575, 134 - scrollY * 0.55);
    ctx.restore();
  }

  // V2 FIX: Exact timing ("Smoking puffin" at 4.50s -> "Smoking puffing gas ⚠️" at 4.85s) in UPRIGHT bold SF Pro / Segoe UI!
  const fullStr = 'Smoking puffing gas';
  const charCount = lt < 0.38
    ? Math.min(14, Math.max(8, Math.floor(8 + (lt / 0.34) * 6)))
    : Math.min(fullStr.length, Math.floor(14 + ((lt - 0.38) / 0.24) * 6));
  const typed = fullStr.slice(0, charCount);
  const showWarn = lt >= 0.56;

  ctx.textAlign = 'left';
  ctx.font = '700 44px "Segoe UI", Arial, sans-serif'; // UPRIGHT bold, NOT italic!
  const tx = 228, ty = 204 - scrollY;
  if (charCount <= 15) {
    ctx.fillStyle = '#F2F2F5';
    ctx.fillText(typed, tx, ty);
  } else {
    ctx.fillStyle = '#F2F2F5';
    ctx.fillText('Smoking puffing ', tx, ty);
    const w1 = ctx.measureText('Smoking puffing ').width;
    ctx.fillStyle = '#B8B8C2';
    ctx.fillText(typed.slice(16), tx + w1, ty);
    if (showWarn) {
      const w2 = ctx.measureText(typed.slice(16)).width;
      const wx = tx + w1 + w2 + 24, wy = ty - 14;
      // Rounded glossy Apple-style yellow warning triangle ⚠️
      ctx.fillStyle = '#F5C428';
      ctx.beginPath();
      ctx.moveTo(wx, wy - 19);
      ctx.lineTo(wx + 21, wy + 15);
      ctx.lineTo(wx - 21, wy + 15);
      ctx.closePath();
      ctx.lineJoin = 'round';
      ctx.lineWidth = 6;
      ctx.strokeStyle = '#F5C428';
      ctx.stroke();
      ctx.fill();
      ctx.fillStyle = '#18181A';
      ctx.font = '900 22px Arial, sans-serif';
      ctx.textAlign = 'center';
      ctx.fillText('!', wx, wy + 10);
    }
  }

  // Scrolled-in giant muted gold-yellow "UP" (#C8B430) + mini "UP" echo + confetti cleanly contained above Dock!
  if (scrollU > 0.04) {
    ctx.save();
    ctx.globalAlpha = Math.min(1, scrollU * 1.4);

    ctx.save();
    ctx.translate(310, 585 - (1 - easeScroll) * 140);
    ctx.rotate(-0.06);
    ctx.fillStyle = '#C8B430';
    ctx.font = '900 62px Impact, "Arial Black", sans-serif';
    ctx.textAlign = 'center';
    ctx.fillText('UP', 0, 0);
    ctx.restore();

    ctx.save();
    ctx.translate(650, 560 - (1 - easeScroll) * 160);
    ctx.rotate(-0.08);
    ctx.scale(0.88, 1.44);
    ctx.fillStyle = '#C8B430';
    ctx.font = '900 325px Impact, "Arial Black", sans-serif';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText('UP', 0, 0);
    ctx.restore();

    const conf = [
      [430, 325, 24, 44, -0.35, '#DF4A38'],
      [810, 295, 22, 40, 0.42, '#9A78E8'],
      [885, 520, 20, 36, -0.55, '#E2D052'],
      [465, 745, 20, 34, 0.28, '#D826B8'],
    ];
    for (const [cx, cy, cw, ch, rot, col] of conf) {
      ctx.save();
      ctx.translate(cx, cy + Math.sin(lt * 6 + cx) * 7);
      ctx.rotate(rot + lt * 0.5);
      ctx.fillStyle = col;
      ctx.fillRect(-cw / 2, -ch / 2, cw, ch);
      ctx.restore();
    }
    ctx.restore();
  }

  ctx.restore();
  ctx.strokeStyle = 'rgba(255,255,255,0.14)';
  ctx.lineWidth = 2;
  roundRectPath(ctx, 1, 1, W - 2, H - 2, 22);
  ctx.stroke();
}

// -----------------------------------------------------------------------------
// 7. PUNK-ZINE "F*CKING NECK" POSTER COLLAGE (V2: DISTRESSED DVD OCTAGON + WARM GOLDEN TOP-RIGHT CARD + HIGH-CONTRAST PRINT!)
// -----------------------------------------------------------------------------
export function drawPunkPosterBase(ctx, W, H, opts) {
  const { showNeck = true, cardSkyImg = null, cardDarkImg = null, bloom = 0.0, posterPrint = false, reachCutoutImg = null } = opts;
  ctx.clearRect(0, 0, W, H);

  // Rich charcoal-obsidian poster surface (#121316)
  ctx.fillStyle = '#121316';
  ctx.fillRect(0, 0, W, H);

  for (let i = 0; i < 2800; i++) {
    const gx = (i * 751) % W;
    const gy = (i * 499) % H;
    ctx.fillStyle = i % 3 === 0 ? 'rgba(255,255,255,0.035)' : 'rgba(0,0,0,0.09)';
    ctx.fillRect(gx, gy, 3, 3);
  }

  // Top-right warm glowing GOLDEN anime card (distinct warm amber-crimson color grade, NOT recycled plain blue sky!)
  if (cardDarkImg || cardSkyImg) {
    const src = cardDarkImg || cardSkyImg;
    ctx.save();
    ctx.translate(W * 0.85, H * 0.14);
    ctx.rotate(0.24);
    ctx.shadowColor = 'rgba(255, 175, 40, 0.55)';
    ctx.shadowBlur = 24;
    ctx.fillStyle = '#FFF4D8';
    ctx.fillRect(-108, -108, 216, 216);
    ctx.shadowBlur = 0;
    ctx.drawImage(src, -98, -98, 196, 196);
    const wg = ctx.createLinearGradient(-98, -98, 98, 98);
    wg.addColorStop(0, 'rgba(255, 200, 50, 0.42)');
    wg.addColorStop(1, 'rgba(220, 65, 20, 0.35)');
    ctx.fillStyle = wg;
    ctx.fillRect(-98, -98, 196, 196);
    ctx.restore();
  }

  // Subtle blurred collage accent card upper-left-mid
  if (cardSkyImg) {
    ctx.save();
    ctx.translate(W * 0.31, H * 0.34);
    ctx.rotate(-0.22);
    ctx.globalAlpha = 0.52;
    ctx.filter = 'blur(4px)';
    ctx.fillStyle = '#E4E4E8';
    ctx.fillRect(-82, -62, 164, 124);
    ctx.drawImage(cardSkyImg, -74, -54, 148, 108);
    ctx.restore();
  }

  // Bottom-left DISTRESSED HALFTONE RED OCTAGON STICKER ("DVD / NEVER STOP DREAMING")!
  ctx.save();
  ctx.translate(W * 0.16, H * 0.81);
  ctx.rotate(-0.14);
  const drawOct = (rad) => {
    ctx.beginPath();
    for (let i = 0; i < 8; i++) {
      const a = (i * Math.PI) / 4 + Math.PI / 8;
      const px = Math.cos(a) * rad, py = Math.sin(a) * rad;
      if (i === 0) ctx.moveTo(px, py); else ctx.lineTo(px, py);
    }
    ctx.closePath();
  };
  drawOct(174);
  ctx.fillStyle = '#DCDAD4';
  ctx.fill();
  drawOct(158);
  ctx.fillStyle = '#A81A18';
  ctx.fill();
  drawOct(145);
  ctx.strokeStyle = '#E6E2D8';
  ctx.lineWidth = 6;
  ctx.stroke();

  // Distressed halftone grunge dots across sticker
  ctx.fillStyle = 'rgba(18, 12, 12, 0.24)';
  for (let d = 0; d < 180; d++) {
    const dx = ((d * 67) % 280) - 140;
    const dy = ((d * 91) % 280) - 140;
    ctx.fillRect(dx, dy, 4, 4);
  }
  ctx.fillStyle = '#F2EFE8';
  ctx.textAlign = 'center';
  ctx.font = 'italic 900 18px "Segoe UI", Arial, sans-serif';
  ctx.fillText('DVD', -55, -86);
  ctx.font = '900 32px Impact, "Arial Black", sans-serif';
  ctx.fillText('NEVER', 0, -52);
  ctx.font = '900 84px Impact, "Arial Black", sans-serif';
  ctx.fillText('STOP', 0, 24);
  ctx.font = '900 32px Impact, "Arial Black", sans-serif';
  ctx.fillText('DREAMING', 0, 74);
  // Signature mini black/white 8-ball decal perched on stop-sign right edge!
  ctx.fillStyle = '#121214';
  ctx.beginPath(); ctx.arc(112, -16, 36, 0, Math.PI * 2); ctx.fill();
  ctx.strokeStyle = '#EFEFEF'; ctx.lineWidth = 4; ctx.stroke();
  ctx.fillStyle = '#FFFFFF';
  ctx.beginPath(); ctx.arc(112, -16, 15, 0, Math.PI * 2); ctx.fill();
  ctx.fillStyle = '#121214';
  ctx.font = '900 20px Arial, sans-serif';
  ctx.fillText('8', 112, -9);
  ctx.restore();

  // Top Editorial Metadata Strip with clean 44px top safe padding (ZERO edge clipping!)
  ctx.save();
  ctx.textBaseline = 'top';
  ctx.textAlign = 'left';
  ctx.fillStyle = '#E2F2EE';
  ctx.font = '900 26px Impact, "Arial Black", sans-serif';
  ctx.fillText('EDITED BY', 34, 44);
  ctx.fillStyle = '#E5C538';
  ctx.font = '900 23px Impact, "Arial Black", sans-serif';
  ctx.fillText('TYRQVFX', 34, 73);

  ctx.textAlign = 'center';
  ctx.fillStyle = '#FFFFFF';
  ctx.font = '900 32px Impact, "Arial Black", sans-serif';
  ctx.fillText('2026', W * 0.50, 44);

  ctx.textAlign = 'right';
  ctx.fillStyle = '#B8E6D8';
  ctx.font = '900 26px Impact, "Arial Black", sans-serif';
  ctx.fillText('ASAP', W - 34, 44);
  ctx.fillStyle = '#E5C538';
  ctx.font = '900 26px Impact, "Arial Black", sans-serif';
  ctx.fillText('ROCKY', W - 34, 73);
  ctx.restore();

  // Giant 2-Line Distressed Headline: "F*CKING" (pure white) + "NECK" (saturated chrome-yellow #FFE418 with crisp dark outline for 100% readability!)
  ctx.save();
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.font = '900 198px Impact, "Arial Black", sans-serif';
  ctx.fillStyle = '#F6F6F6';
  if (bloom > 0.05) {
    ctx.shadowColor = '#38D8FF';
    ctx.shadowBlur = 22 * bloom;
  }
  ctx.fillText('F*CKING', W * 0.50, H * 0.49);

  if (showNeck) {
    ctx.font = '900 218px Impact, "Arial Black", sans-serif';
    ctx.lineJoin = 'round';
    ctx.lineWidth = 10;
    ctx.strokeStyle = 'rgba(12, 14, 18, 0.85)';
    ctx.shadowColor = 'rgba(0, 0, 0, 0.72)';
    ctx.shadowBlur = 12;
    ctx.strokeText('NECK', W * 0.49, H * 0.685);
    ctx.fillStyle = '#FFE418';
    ctx.shadowColor = 'rgba(255, 224, 24, 0.40)';
    ctx.shadowBlur = 10;
    ctx.fillText('NECK', W * 0.49, H * 0.685);
  }
  ctx.restore();

  // Bake semi-transparent Screen-blended Blue CRT Denji onto the physical printed poster for Act VI (preserving dark poster contrast & legible "F*CKING NECK"!)
  if (posterPrint && reachCutoutImg) {
    const tmp = document.createElement('canvas');
    tmp.width = W; tmp.height = H;
    const tctx = tmp.getContext('2d');
    tctx.drawImage(reachCutoutImg, W * 0.14, H * 0.10, W * 0.82, H * 0.88);
    const id = tctx.getImageData(0, 0, W, H);
    const d = id.data;
    for (let y = 0; y < H; y++) {
      const scan = (y % 4 < 2) ? 1.0 : 0.48;
      for (let x = 0; x < W; x++) {
        const idx = (y * W + x) * 4;
        if (d[idx + 3] < 10) continue;
        const lum = (0.299 * d[idx] + 0.587 * d[idx + 1] + 0.114 * d[idx + 2]) / 255;
        d[idx]     = Math.min(255, (18 + lum * 95) * scan);
        d[idx + 1] = Math.min(255, (82 + lum * 135) * scan);
        d[idx + 2] = Math.min(255, (148 + lum * 125) * scan);
        d[idx + 3] = Math.round(d[idx + 3] * 0.78); // Semi-transparent so "F*CKING NECK" glows clearly through!
      }
    }
    tctx.putImageData(id, 0, 0);
    ctx.save();
    ctx.globalCompositeOperation = 'screen';
    ctx.drawImage(tmp, 0, 0);
    ctx.restore();

    // Subtle translucent diamond highlight top-right
    ctx.save();
    ctx.fillStyle = 'rgba(175, 240, 255, 0.35)';
    ctx.translate(W * 0.76, H * 0.25); ctx.rotate(0.78); ctx.fillRect(-68, -68, 136, 136);
    ctx.restore();
  }
}
