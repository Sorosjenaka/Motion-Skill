// =============================================================================
// OPTIMUM Y2K POP-ARCADE 9:16 GPU MASTER ENGINE V2 (1080x1920 @ 30fps, 22.10s)
// Dual-forensically synced to 18.mp4 ("two" - bbno$ by KAEEL4K, 128.023 BPM)
// V2 Studio Upgrades:
// - Fixed 9:16 camera framing (fov 56, pulled-back z): 0% clipping on ALL 3D consoles & props!
// - Glitter-textured beveled 3D diamond tunnel + 3D orbiting Lego/Switch/Stars at 1.15s!
// - Fixed alpha-transparent rtScene compositing so glowing '+' bokeh stars shine on #21 (16.50 & 19.80s)
//   with ZERO rectangular box artifact behind ∞ptimum!
// - Wide GPU multi-tap Gaussian HDR Bloom/Halation pass for luminous Y2K neon cosmos!
// - Clean top-left 3D clapperboard + blurred foreground Parental Advisory on curved purple grid (#09/#19)
// =============================================================================

import * as THREE from './three.module.js';
import { AUDIO } from './music-data.js';
import {
  W, H, clamp, lerp, smoothstep, easeOutCubic, easeInOutCubic, easeOutBack,
  roundRectPath, drawSmoothGlow, drawPixelText, drawArrowCursor, drawPixelHandCursor,
  createHalftonePortraitCanvas, drawRisographWorld, drawWebcoreOSWorld,
  drawRibbonKineticWorld, drawComicSunburstHeroWorld, drawPixelStarfieldBg,
  drawPastelRainbowArch, drawNyanInfinityComet, drawHeroPose,
} from './pixel_kit.js';

function getAudioImpulses(t) {
  let kickEnergy = 0;
  for (let i = 0; i < AUDIO.onsets.kick.length; i++) {
    const [ot, str] = AUDIO.onsets.kick[i];
    const dt = t - (ot + 0.06);
    if (dt >= 0 && dt < 0.35) {
      kickEnergy = Math.max(kickEnergy, str * Math.pow(0.5, dt / 0.067));
    }
  }
  let snareFlash = 0;
  for (let i = 0; i < AUDIO.onsets.snare.length; i++) {
    const [ot, str] = AUDIO.onsets.snare[i];
    const dt = t - (ot + 0.033);
    if (dt >= 0 && dt < 0.25) {
      snareFlash = Math.max(snareFlash, str * Math.pow(0.5, dt / 0.033));
    }
  }
  return { kickEnergy, snareFlash };
}

function loadImage(url) {
  return new Promise((resolve, reject) => {
    const img = new Image();
    img.crossOrigin = 'anonymous';
    img.onload = () => resolve(img);
    img.onerror = (e) => reject(new Error(`Failed to load ${url}: ${e}`));
    img.src = url;
  });
}

function buildOfficialInfinityCanvas(wordmarkImg) {
  const sw = Math.round(wordmarkImg.naturalWidth * 0.235);
  const sh = wordmarkImg.naturalHeight;
  const c = document.createElement('canvas');
  c.width = 512; c.height = 512;
  const ctx = c.getContext('2d');
  const scale = Math.min(430 / sw, 430 / sh);
  const dw = sw * scale, dh = sh * scale;
  ctx.drawImage(wordmarkImg, 0, 0, sw, sh, (512 - dw) * 0.5, (512 - dh) * 0.5, dw, dh);
  return c;
}

function buildNeonInfinityCanvas(infWhite) {
  const c = document.createElement('canvas');
  c.width = 512; c.height = 512;
  const ctx = c.getContext('2d');
  ctx.drawImage(infWhite, 0, 0);
  ctx.globalCompositeOperation = 'source-in';
  const g = ctx.createLinearGradient(60, 100, 450, 410);
  g.addColorStop(0.0, '#38F4FF');
  g.addColorStop(0.5, '#FFFFFF');
  g.addColorStop(1.0, '#FF32D8');
  ctx.fillStyle = g;
  ctx.fillRect(0, 0, 512, 512);
  ctx.globalCompositeOperation = 'source-over';
  return c;
}

function addCelOutline(mesh, thickness = 1.045) {
  const out = new THREE.Mesh(
    mesh.geometry,
    new THREE.MeshBasicMaterial({ color: '#111116', side: THREE.BackSide })
  );
  out.scale.setScalar(thickness);
  mesh.add(out);
  return out;
}

// Procedural speckled metallic glitter texture for holographic 3D diamond tunnel!
function createGlitterTexture(baseHex) {
  const c = document.createElement('canvas');
  c.width = 256; c.height = 256;
  const ctx = c.getContext('2d');
  ctx.fillStyle = baseHex;
  ctx.fillRect(0, 0, 256, 256);
  // Subtle metallic bevel gradient
  const g = ctx.createLinearGradient(0, 0, 256, 256);
  g.addColorStop(0, 'rgba(255,255,255,0.34)');
  g.addColorStop(0.5, 'rgba(255,255,255,0.0)');
  g.addColorStop(1, 'rgba(0,0,0,0.28)');
  ctx.fillStyle = g;
  ctx.fillRect(0, 0, 256, 256);
  // Speckled Y2K holographic glitter flakes!
  for (let i = 0; i < 620; i++) {
    ctx.fillStyle = i % 3 === 0 ? 'rgba(255,255,255,0.75)' : (i % 3 === 1 ? 'rgba(0,0,0,0.26)' : 'rgba(255,245,170,0.55)');
    const sx = (i * 73) % 256, sy = (i * 137) % 256;
    const sz = i % 7 === 0 ? 4 : 2;
    ctx.fillRect(sx, sy, sz, sz);
  }
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.wrapS = THREE.RepeatWrapping;
  tex.wrapT = THREE.RepeatWrapping;
  return tex;
}

// =============================================================================
// 3D PROP BUILDER 1: GLOSSY CEL-SHADED RETRO HANDHELD CONSOLE (#01-#03, #13, #21)
// =============================================================================
function buildRetroHandheld(optLogoImg) {
  const root = new THREE.Group();

  const bodyMat = new THREE.MeshStandardMaterial({
    color: '#EE1D23',
    roughness: 0.24,
    metalness: 0.22,
  });
  const body = new THREE.Mesh(new THREE.BoxGeometry(3.2, 1.85, 0.78), bodyMat);
  addCelOutline(body, 1.036);
  root.add(body);

  // Subtle top glossy highlight bevel strip for crisp 3D toy sheen
  const topRim = new THREE.Mesh(
    new THREE.BoxGeometry(3.12, 0.08, 0.72),
    new THREE.MeshBasicMaterial({ color: '#FFFFFF', transparent: true, opacity: 0.22 })
  );
  topRim.position.set(0, 0.90, 0.02);
  root.add(topRim);

  // Glowing crimson seam band (visible in indigo outro mode!)
  const seam = new THREE.Mesh(
    new THREE.BoxGeometry(0.06, 1.89, 0.81),
    new THREE.MeshBasicMaterial({ color: '#FF2A4E' })
  );
  seam.position.set(0.68, 0, 0);
  root.add(seam);

  // Dark glossy recessed LCD bezel
  const bezel = new THREE.Mesh(
    new THREE.BoxGeometry(1.94, 1.08, 0.09),
    new THREE.MeshStandardMaterial({ color: '#11141C', roughness: 0.18, metalness: 0.55 })
  );
  bezel.position.set(-0.46, 0.22, 0.37);
  root.add(bezel);

  // Live Dynamic CanvasTexture LCD Screen with diagonal glass reflection + smooth mipmaps (0% subpixel breakup!)
  const lcdCanvas = document.createElement('canvas');
  lcdCanvas.width = 512; lcdCanvas.height = 256;
  const lcdCtx = lcdCanvas.getContext('2d');
  const lcdTex = new THREE.CanvasTexture(lcdCanvas);
  lcdTex.colorSpace = THREE.SRGBColorSpace;
  lcdTex.generateMipmaps = true;
  lcdTex.minFilter = THREE.LinearMipmapLinearFilter;
  lcdTex.magFilter = THREE.LinearFilter;
  lcdTex.anisotropy = 8;
  const lcdMesh = new THREE.Mesh(
    new THREE.PlaneGeometry(1.78, 0.92),
    new THREE.MeshBasicMaterial({ map: lcdTex })
  );
  lcdMesh.position.set(-0.46, 0.22, 0.422);
  root.add(lcdMesh);

  let lastLcdKey = '';
  function setLcd(mode, text) {
    const key = `${mode}|${text}`;
    if (key === lastLcdKey) return;
    lastLcdKey = key;
    lcdCtx.fillStyle = mode === 'logo' || mode === 'kaomoji' ? '#0C1222' : '#13261E';
    lcdCtx.fillRect(0, 0, 512, 256);
    lcdCtx.fillStyle = 'rgba(255,255,255,0.045)';
    for (let y = 0; y < 256; y += 6) lcdCtx.fillRect(0, y, 512, 2);

    if (mode === 'logo' && optLogoImg) {
      lcdCtx.save();
      drawSmoothGlow(lcdCtx, 256, 128, 220, 56, 244, 255, 0.36);
      lcdCtx.shadowColor = '#38F4FF';
      lcdCtx.shadowBlur = 22;
      lcdCtx.drawImage(optLogoImg, 46, 78, 420, 99);
      lcdCtx.restore();
    } else if (mode === 'kaomoji') {
      // Bold thick-stroked crisp pixel-art kaomoji (> ᴗ <) + glowing heart (100% legible even when console shrinks!)
      drawSmoothGlow(lcdCtx, 256, 128, 200, 244, 114, 182, 0.34);
      lcdCtx.save();
      lcdCtx.strokeStyle = '#FFFFFF';
      lcdCtx.lineWidth = 18;
      lcdCtx.lineCap = 'round';
      lcdCtx.lineJoin = 'round';
      lcdCtx.shadowColor = '#F472B6';
      lcdCtx.shadowBlur = 20;
      // Left happy eye '>'
      lcdCtx.beginPath(); lcdCtx.moveTo(112, 92); lcdCtx.lineTo(164, 128); lcdCtx.lineTo(112, 164); lcdCtx.stroke();
      // Right happy eye '<'
      lcdCtx.beginPath(); lcdCtx.moveTo(324, 92); lcdCtx.lineTo(272, 128); lcdCtx.lineTo(324, 164); lcdCtx.stroke();
      // Cute smile arc
      lcdCtx.beginPath(); lcdCtx.arc(218, 134, 28, 0.15 * Math.PI, 0.85 * Math.PI); lcdCtx.stroke();
      // Bright pink heart on right
      lcdCtx.fillStyle = '#FF42B8';
      lcdCtx.shadowColor = '#FF42B8';
      lcdCtx.beginPath();
      lcdCtx.arc(388, 112, 22, 0, Math.PI * 2);
      lcdCtx.arc(424, 112, 22, 0, Math.PI * 2);
      lcdCtx.moveTo(368, 122); lcdCtx.lineTo(406, 168); lcdCtx.lineTo(444, 122);
      lcdCtx.fill();
      lcdCtx.restore();
    } else {
      // Crisp 7x7 pixel font (unmistakable TWO, ONE, TO THE, RIGHT!)
      drawPixelText(lcdCtx, text, 256, 128, 9, {
        fill: '#86FFB8',
        outline: '#07140E',
        outlinePx: 3,
        glowColor: '#4ADE80',
        glowBlur: 18,
      });
    }

    // Crisp diagonal glass sheen reflection across LCD screen!
    lcdCtx.save();
    lcdCtx.fillStyle = 'rgba(255, 255, 255, 0.14)';
    lcdCtx.beginPath();
    lcdCtx.moveTo(0, 0); lcdCtx.lineTo(190, 0); lcdCtx.lineTo(50, 256); lcdCtx.lineTo(0, 256);
    lcdCtx.closePath(); lcdCtx.fill();
    lcdCtx.restore();
    lcdTex.needsUpdate = true;
  }

  // Two glossy tactile round buttons below LCD
  const btn1 = new THREE.Mesh(
    new THREE.CylinderGeometry(0.16, 0.17, 0.15, 24),
    new THREE.MeshStandardMaterial({ color: '#F97316', emissive: '#F97316', emissiveIntensity: 0.18, roughness: 0.22 })
  );
  btn1.rotation.x = Math.PI * 0.5;
  btn1.position.set(-1.12, -0.56, 0.41);
  addCelOutline(btn1, 1.09);
  root.add(btn1);

  const btn2 = new THREE.Mesh(
    new THREE.CylinderGeometry(0.16, 0.17, 0.15, 24),
    new THREE.MeshStandardMaterial({ color: '#22C55E', emissive: '#22C55E', emissiveIntensity: 0.18, roughness: 0.22 })
  );
  btn2.rotation.x = Math.PI * 0.5;
  btn2.position.set(-0.66, -0.56, 0.41);
  addCelOutline(btn2, 1.09);
  root.add(btn2);

  // 3x2 Glowing Rainbow Keypad
  const keyCols = ['#EF4444', '#FACC15', '#38BDF8', '#22C55E', '#A855F7', '#F472B6'];
  const keyBase = new THREE.Mesh(
    new THREE.BoxGeometry(0.68, 0.88, 0.08),
    new THREE.MeshStandardMaterial({ color: '#11141C', roughness: 0.35 })
  );
  keyBase.position.set(1.12, -0.18, 0.37);
  root.add(keyBase);

  for (let r = 0; r < 3; r++) {
    for (let c = 0; c < 2; c++) {
      const km = new THREE.Mesh(
        new THREE.BoxGeometry(0.24, 0.22, 0.12),
        new THREE.MeshStandardMaterial({
          color: keyCols[r * 2 + c],
          emissive: keyCols[r * 2 + c],
          emissiveIntensity: 0.32,
          roughness: 0.22,
        })
      );
      km.position.set(0.98 + c * 0.28, 0.08 - r * 0.26, 0.43);
      root.add(km);
    }
  }

  for (let s = 0; s < 3; s++) {
    const slat = new THREE.Mesh(
      new THREE.BoxGeometry(0.56, 0.055, 0.04),
      new THREE.MeshBasicMaterial({ color: '#18181B' })
    );
    slat.position.set(1.12, 0.68 - s * 0.12, 0.39);
    root.add(slat);
  }

  // Back-side recessed battery compartment with 2 Mint #A7F3D0 AA Batteries
  const bay = new THREE.Mesh(
    new THREE.BoxGeometry(1.48, 0.96, 0.06),
    new THREE.MeshStandardMaterial({ color: '#1F2430', roughness: 0.7 })
  );
  bay.position.set(0, 0, -0.395);
  root.add(bay);
  const battMat = new THREE.MeshStandardMaterial({ color: '#A7F3D0', roughness: 0.28, metalness: 0.25 });
  const battCapMat = new THREE.MeshStandardMaterial({ color: '#E2E8F0', roughness: 0.18, metalness: 0.88 });
  [-0.22, 0.22].forEach((by) => {
    const bCyl = new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.16, 1.12, 20), battMat);
    bCyl.rotation.z = Math.PI * 0.5;
    bCyl.position.set(0, by, -0.42);
    root.add(bCyl);
    const cap = new THREE.Mesh(new THREE.CylinderGeometry(0.08, 0.08, 0.08, 16), battCapMat);
    cap.rotation.z = Math.PI * 0.5;
    cap.position.set(0.60, by, -0.42);
    root.add(cap);
  });

  function setTheme(indigo) {
    bodyMat.color.set(indigo ? '#2E2B7A' : '#EE1D23');
    seam.visible = indigo;
  }

  return { root, setLcd, setTheme };
}

// =============================================================================
// 3D PROP BUILDER 2: BLUE 2-KEYCAP SWITCH, LIME LEGO BRICK & 3D FLOATING STARS
// =============================================================================
function buildTwoKeySwitch() {
  const g = new THREE.Group();
  const base = new THREE.Mesh(
    new THREE.BoxGeometry(1.75, 0.58, 0.92),
    new THREE.MeshStandardMaterial({ color: '#2563EB', roughness: 0.26, metalness: 0.18 })
  );
  addCelOutline(base, 1.05);
  g.add(base);

  const k1 = new THREE.Mesh(
    new THREE.BoxGeometry(0.68, 0.44, 0.68),
    new THREE.MeshStandardMaterial({ color: '#E5E7EB', roughness: 0.26 })
  );
  k1.position.set(-0.42, 0.42, 0);
  addCelOutline(k1, 1.06);
  const k2 = new THREE.Mesh(
    new THREE.BoxGeometry(0.68, 0.44, 0.68),
    new THREE.MeshStandardMaterial({ color: '#FF2EF5', emissive: '#FF2EF5', emissiveIntensity: 0.28, roughness: 0.22 })
  );
  k2.position.set(0.42, 0.42, 0);
  addCelOutline(k2, 1.06);
  g.add(k1, k2);
  return g;
}

function buildLimeLegoBrick() {
  const g = new THREE.Group();
  const mat = new THREE.MeshStandardMaterial({ color: '#22EE22', emissive: '#109910', emissiveIntensity: 0.15, roughness: 0.22, metalness: 0.12 });
  const body = new THREE.Mesh(new THREE.BoxGeometry(1.55, 0.54, 0.80), mat);
  addCelOutline(body, 1.05);
  g.add(body);
  for (let x = 0; x < 4; x++) {
    for (let z = 0; z < 2; z++) {
      const stud = new THREE.Mesh(new THREE.CylinderGeometry(0.13, 0.13, 0.16, 16), mat);
      stud.position.set(-0.54 + x * 0.36, 0.35, -0.19 + z * 0.38);
      g.add(stud);
    }
  }
  return g;
}

function build3DStar(colorHex) {
  const g = new THREE.Group();
  const mat = new THREE.MeshStandardMaterial({
    color: colorHex,
    emissive: colorHex,
    emissiveIntensity: 0.30,
    roughness: 0.25,
  });
  const m1 = new THREE.Mesh(new THREE.OctahedronGeometry(0.46, 0), mat);
  m1.scale.set(1.0, 1.0, 0.38);
  addCelOutline(m1, 1.08);
  g.add(m1);
  return g;
}

// =============================================================================
// 3D PROP BUILDER 3: HIGH-CONTRAST CURVED 3D PURPLE BARREL-GRID CYLINDER (#09 & #19)
// =============================================================================
function buildPurpleBarrelScene() {
  const sc = new THREE.Scene();
  sc.background = new THREE.Color('#4A1696');
  sc.add(new THREE.AmbientLight('#F3E8FF', 1.65));
  const pl = new THREE.PointLight('#FFFFFF', 32, 26);
  pl.position.set(0, 2.5, 4);
  sc.add(pl);

  const c = document.createElement('canvas');
  c.width = 1024; c.height = 1024;
  const ctx = c.getContext('2d');
  const bg = ctx.createLinearGradient(0, 0, 0, 1024);
  bg.addColorStop(0, '#4C1D95');
  bg.addColorStop(0.5, '#7C3AED');
  bg.addColorStop(1, '#4C1D95');
  ctx.fillStyle = bg;
  ctx.fillRect(0, 0, 1024, 1024);
  // High-contrast crisp lilac/white grid lines so barrel curvature POPs!
  ctx.strokeStyle = 'rgba(235, 215, 255, 0.72)';
  ctx.lineWidth = 7;
  for (let x = 0; x <= 1024; x += 128) { ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, 1024); ctx.stroke(); }
  for (let y = 0; y <= 1024; y += 128) { ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(1024, y); ctx.stroke(); }

  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.wrapS = THREE.RepeatWrapping;
  tex.wrapT = THREE.RepeatWrapping;
  tex.repeat.set(3, 2);

  const cyl = new THREE.Mesh(
    new THREE.CylinderGeometry(7.8, 7.8, 18, 48, 1, true),
    new THREE.MeshStandardMaterial({ map: tex, side: THREE.BackSide, roughness: 0.55 })
  );
  sc.add(cyl);

  // Cleanly framed Tilted 3D Cinema Clapperboard positioned TOP-LEFT (zero top-center clipping!)
  const clap = new THREE.Group();
  const clapCanvas = document.createElement('canvas');
  clapCanvas.width = 512; clapCanvas.height = 384;
  const cc = clapCanvas.getContext('2d');
  cc.fillStyle = '#18181B'; cc.fillRect(0, 0, 512, 384);
  cc.fillStyle = '#F4F4F5';
  for (let i = -1; i < 6; i++) {
    cc.beginPath();
    cc.moveTo(i * 96, 0); cc.lineTo(i * 96 + 48, 0);
    cc.lineTo(i * 96 + 18, 76); cc.lineTo(i * 96 - 30, 76);
    cc.closePath(); cc.fill();
  }
  cc.strokeStyle = '#FFFFFF'; cc.lineWidth = 5;
  cc.strokeRect(20, 96, 472, 266);
  cc.fillStyle = '#FFFFFF'; cc.font = '900 34px Consolas, monospace';
  cc.fillText('PROD: OPTIMUM RLNC', 44, 155);
  cc.fillText('SCENE: 10X   TAKE: 01', 44, 225);
  cc.fillText('SPEED: 128 BPM', 44, 295);
  const clapTex = new THREE.CanvasTexture(clapCanvas);
  clapTex.colorSpace = THREE.SRGBColorSpace;
  const clapMesh = new THREE.Mesh(
    new THREE.BoxGeometry(2.1, 1.58, 0.14),
    new THREE.MeshStandardMaterial({ map: clapTex, roughness: 0.42 })
  );
  addCelOutline(clapMesh, 1.04);
  clap.add(clapMesh);
  clap.position.set(-1.35, 2.35, -4.6);
  clap.rotation.set(0.18, 0.34, -0.26);
  sc.add(clap);

  return { sc, cyl, clap };
}

// =============================================================================
// MAIN BOOTSTRAP
// =============================================================================
async function init() {
  const canvas = document.getElementById('gl');
  const renderer = new THREE.WebGLRenderer({
    canvas,
    antialias: true,
    alpha: true, // CRITICAL: enables true transparent rtScene compositing over glowing '+' bokeh starfield!
    preserveDrawingBuffer: true,
    powerPreference: 'high-performance',
  });
  renderer.setSize(W, H, false);
  renderer.setPixelRatio(1);
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.08;

  const gl = renderer.getContext();
  const dbg = gl.getExtension('WEBGL_debug_renderer_info');
  window.__GPU_RENDERER = dbg ? gl.getParameter(dbg.UNMASKED_RENDERER_WEBGL) : gl.getParameter(gl.RENDERER);

  const [
    optLogoImg,
    optLeapImg,
    optShadesImg,
    optKatanaImg,
    optSlashImg,
    optMegaImg,
    optMugshotImg,
    kentDavidCutout,
    kentPodiumCutout,
    murielCutout,
    davidBwImg,
    murielCleanImg,
    kentPodiumCleanImg,
  ] = await Promise.all([
    loadImage('../assets/optimum_official_wordmark_7200.png'),
    loadImage('../assets/opt_leap_kick.png'),
    loadImage('../assets/opt_punk_shades.png'),
    loadImage('../assets/opt_katana_hero.png'),
    loadImage('../assets/opt_slash.png'),
    loadImage('../assets/opt_punk_megaphone.png'),
    loadImage('../assets/opt_punk_mugshot.png'),
    loadImage('../assets/kent_david_bangkok_cutout.png'),
    loadImage('../assets/kent_podium_cutout.png'),
    loadImage('../assets/muriel_mit_cutout.png'),
    loadImage('../assets/david_studio_bw.jpg'),
    loadImage('../assets/muriel_mit_clean.jpg'),
    loadImage('../assets/kent_podium_clean.jpg'),
  ]);

  const infinityWhiteCanvas = buildOfficialInfinityCanvas(optLogoImg);
  const infinityNeonCanvas = buildNeonInfinityCanvas(infinityWhiteCanvas);
  const davidHalftone = createHalftonePortraitCanvas(davidBwImg, 440, 440, 0.18);
  const murielHalftone = createHalftonePortraitCanvas(murielCleanImg, 440, 440, 0.18);
  const assets = {
    optLogoImg, infinityWhiteCanvas, infinityNeonCanvas,
    optLeapImg, optShadesImg, optKatanaImg, optSlashImg, optMegaImg, optMugshotImg,
    kentDavidCutout, kentPodiumCutout, murielCutout,
    davidBwImg, murielCleanImg, kentPodiumCleanImg,
  };

  // ===========================================================================
  // RENDER TARGETS & MULTI-TAP GPU BLOOM POST-PROCESS SHADER
  // ===========================================================================
  const rtScene = new THREE.WebGLRenderTarget(W, H, {
    minFilter: THREE.LinearFilter,
    magFilter: THREE.LinearFilter,
    format: THREE.RGBAFormat,
  });

  const hudCanvas = document.createElement('canvas');
  hudCanvas.width = W; hudCanvas.height = H;
  const hudCtx = hudCanvas.getContext('2d');
  const hudTex = new THREE.CanvasTexture(hudCanvas);
  hudTex.colorSpace = THREE.SRGBColorSpace;
  hudTex.minFilter = THREE.LinearFilter;
  hudTex.magFilter = THREE.LinearFilter;

  const postScene = new THREE.Scene();
  const postCam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);

  const postUniforms = {
    t3d: { value: rtScene.texture },
    tHud: { value: hudTex },
    uMode: { value: 0.0 },
    uTime: { value: 0.0 },
    uShake: { value: new THREE.Vector2(0, 0) },
    uZoom: { value: 1.0 },
    uFlash: { value: 0.0 },
    uCA: { value: 0.0014 },
    uRadialBlur: { value: 0.0 },
    uBarrel: { value: 0.0 },
    uMagGlitch: { value: 0.0 },
    uComicFlash: { value: 0.0 },
    uBgBlur: { value: 0.0 },
    uDesat3d: { value: 0.0 },
    u3dAlphaScale: { value: 1.0 },
    uBloom: { value: 0.45 },
  };

  const postMat = new THREE.ShaderMaterial({
    uniforms: postUniforms,
    vertexShader: `
      varying vec2 vUv;
      void main() {
        vUv = uv;
        gl_Position = vec4(position.xy, 0.0, 1.0);
      }
    `,
    fragmentShader: `
      precision highp float;
      varying vec2 vUv;
      uniform sampler2D t3d;
      uniform sampler2D tHud;
      uniform float uMode;
      uniform float uTime;
      uniform vec2 uShake;
      uniform float uZoom;
      uniform float uFlash;
      uniform float uCA;
      uniform float uRadialBlur;
      uniform float uBarrel;
      uniform float uMagGlitch;
      uniform float uComicFlash;
      uniform float uBgBlur;
      uniform float uDesat3d;
      uniform float u3dAlphaScale;
      uniform float uBloom;

      float hash(vec2 p) {
        return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453123);
      }

      vec4 sample3dRGBA(vec2 uv) {
        vec2 cUv = clamp(uv, vec2(0.001), vec2(0.999));
        vec4 c = texture2D(t3d, cUv);
        if (uBgBlur > 0.01) {
          vec4 acc = c * 0.20;
          float r = uBgBlur * 0.022;
          for (int i = 0; i < 8; i++) {
            float ang = float(i) * 0.785398;
            vec2 off = vec2(cos(ang), sin(ang) * 0.5625) * r;
            acc += texture2D(t3d, clamp(cUv + off, vec2(0.001), vec2(0.999))) * 0.10;
          }
          c = acc;
        }
        if (uDesat3d > 0.01) {
          float g = dot(c.rgb, vec3(0.299, 0.587, 0.114));
          c.rgb = mix(c.rgb, vec3(g), uDesat3d);
        }
        return c;
      }

      vec3 sampleComposite(vec2 uv) {
        vec2 cUv = clamp(uv, vec2(0.001), vec2(0.999));
        vec4 cHud = texture2D(tHud, cUv);
        if (uMode > 0.5 && uMode < 1.5) {
          return cHud.rgb;
        }
        vec4 s3 = sample3dRGBA(cUv);
        if (uMode > 1.5) {
          // Mode 2: Transparent 3D foreground console blended smoothly over glowing starfield HUD!
          float a = clamp(s3.a * u3dAlphaScale, 0.0, 1.0);
          return mix(cHud.rgb, s3.rgb, a);
        }
        return mix(s3.rgb, cHud.rgb, cHud.a);
      }

      void main() {
        vec2 uv = (vUv - 0.5) / uZoom + 0.5 + uShake;

        if (uBarrel > 0.001) {
          vec2 p = uv * 2.0 - 1.0;
          float r2 = dot(p, p);
          p *= (1.0 + uBarrel * r2);
          uv = p * 0.5 + 0.5;
        }

        if (uMagGlitch > 0.01) {
          float row = floor(uv.y * 52.0);
          float rnd = hash(vec2(row, floor(uTime * 30.0)));
          uv.x = mix(uv.x, fract(uv.x * 0.25 + rnd), uMagGlitch * 0.72);
        }

        vec3 col = vec3(0.0);
        if (uRadialBlur > 0.005) {
          vec2 dir = (uv - 0.5) * uRadialBlur * 0.18;
          for (int i = 0; i < 9; i++) {
            float fi = (float(i) / 8.0 - 0.5);
            vec2 suv = uv + dir * fi;
            col.r += sampleComposite(suv + vec2(uCA, 0.0)).r;
            col.g += sampleComposite(suv).g;
            col.b += sampleComposite(suv - vec2(uCA, 0.0)).b;
          }
          col /= 9.0;
        } else if (uCA > 0.0005) {
          col.r = sampleComposite(uv + vec2(uCA, 0.0)).r;
          col.g = sampleComposite(uv).g;
          col.b = sampleComposite(uv - vec2(uCA, 0.0)).b;
        } else {
          col = sampleComposite(uv);
        }

        // Wide 2-ring GPU Gaussian HDR Bloom / Halation Pass (matches 18.mp4 glow 0.45-0.74!)
        if (uBloom > 0.01) {
          vec3 hi = vec3(0.0);
          for (int i = 0; i < 8; i++) {
            float ang = float(i) * 0.785398;
            vec2 off1 = vec2(cos(ang), sin(ang) * 0.5625) * 0.009;
            vec2 off2 = vec2(cos(ang + 0.39), sin(ang + 0.39) * 0.5625) * 0.022;
            hi += max(sampleComposite(uv + off1) - vec3(0.58), vec3(0.0)) * 0.65;
            hi += max(sampleComposite(uv + off2) - vec3(0.62), vec3(0.0)) * 0.35;
          }
          col += (hi / 8.0) * uBloom;
        }

        if (uMagGlitch > 0.01) {
          float lum = dot(col, vec3(0.299, 0.587, 0.114));
          vec3 mag = mix(vec3(0.18, 0.0, 0.28), vec3(1.0, 0.08, 0.94), smoothstep(0.1, 0.85, lum));
          col = mix(col, mag, uMagGlitch * 0.86);
        }

        if (uComicFlash > 0.5) {
          float l = dot(col, vec3(0.299, 0.587, 0.114));
          vec2 cell = fract(vUv * vec2(54.0, 96.0)) - 0.5;
          float dotMask = step(length(cell), l * 0.68);
          col = mix(vec3(0.165, 0.067, 0.78), vec3(1.0, 1.0, 1.0), dotMask);
        }

        col = col * (1.0 + uFlash * 0.85) + vec3(uFlash * 0.26);
        gl_FragColor = vec4(clamp(col, 0.0, 1.0), 1.0);
      }
    `,
  });
  postScene.add(new THREE.Mesh(new THREE.PlaneGeometry(2, 2), postMat));

  // ===========================================================================
  // SCENE A: GLITTER 3D DIAMOND TUNNEL + HANDHELD CONSOLE + ORBITING 3D TOYS
  // ===========================================================================
  const sceneMain = new THREE.Scene();
  sceneMain.background = new THREE.Color('#EFECE8');
  // Wider 56° FOV + pulled-back Z => generous horizontal margin on 9:16 (ZERO console clipping!)
  const camMain = new THREE.PerspectiveCamera(56, W / H, 0.1, 90);
  camMain.position.set(0, 0, 10.6);

  sceneMain.add(new THREE.AmbientLight('#FFFFFF', 1.38));
  const keyLight = new THREE.DirectionalLight('#FFFFFF', 2.2);
  keyLight.position.set(5, 7, 8);
  sceneMain.add(keyLight);
  const rimLight = new THREE.DirectionalLight('#38F4FF', 1.3);
  rimLight.position.set(-5, -3, 5);
  sceneMain.add(rimLight);
  const magentaFill = new THREE.PointLight('#FF3CE6', 14, 18);
  magentaFill.position.set(3.5, -2.5, 4.5);
  sceneMain.add(magentaFill);

  // 14 Nested Glitter-Textured Beveled Concentric Diamond Tunnel Frames!
  const tunnelGroup = new THREE.Group();
  sceneMain.add(tunnelGroup);
  const ringPalette = ['#22B8CF', '#D900C5', '#FACC15', '#F97316', '#A5B4FC', '#BEF264', '#EC4899'];
  const glitterMats = ringPalette.map((col) => {
    const tex = createGlitterTexture(col);
    return new THREE.MeshStandardMaterial({
      map: tex,
      emissive: col,
      emissiveIntensity: 0.16,
      roughness: 0.26,
      metalness: 0.28,
    });
  });

  const diamondRings = [];
  for (let i = 0; i < 14; i++) {
    const sz = 1.60 + i * 0.52;
    const thick = 0.26;
    const ring = new THREE.Group();
    const mat = glitterMats[i % glitterMats.length];
    const top = new THREE.Mesh(new THREE.BoxGeometry(sz * 2 + thick, thick, 0.38), mat);
    top.position.y = sz;
    const bot = top.clone(); bot.position.y = -sz;
    const lft = new THREE.Mesh(new THREE.BoxGeometry(thick, sz * 2, 0.38), mat);
    lft.position.x = -sz;
    const rgt = lft.clone(); rgt.position.x = sz;
    ring.add(top, bot, lft, rgt);
    ring.position.z = -i * 1.05;
    tunnelGroup.add(ring);
    diamondRings.push(ring);
  }

  const handheld = buildRetroHandheld(optLogoImg);
  sceneMain.add(handheld.root);

  const keySwitch = buildTwoKeySwitch();
  sceneMain.add(keySwitch);
  const legoBrick = buildLimeLegoBrick();
  sceneMain.add(legoBrick);
  const starYellow = build3DStar('#FACC15');
  const starPink = build3DStar('#F472B6');
  sceneMain.add(starYellow, starPink);

  // Scene B: High-Contrast Curved 3D Purple Barrel-Grid Cylinder (#09 & #19)
  const barrel = buildPurpleBarrelScene();
  const camBarrel = new THREE.PerspectiveCamera(58, W / H, 0.1, 40);
  camBarrel.position.set(0, 0, 0.2);

  // Helper: Crisp 4-point white sparkle flare for Shot #01
  function drawSparkle4(ctx, x, y, r) {
    drawSmoothGlow(ctx, x, y, r * 1.4, 255, 255, 255, 0.65);
    ctx.save();
    ctx.translate(x, y);
    ctx.fillStyle = '#FFFFFF';
    ctx.beginPath();
    for (let i = 0; i < 8; i++) {
      const ang = i * Math.PI * 0.25;
      const rr = i % 2 === 0 ? r : r * 0.16;
      const px = Math.cos(ang) * rr, py = Math.sin(ang) * rr;
      if (i === 0) ctx.moveTo(px, py); else ctx.lineTo(px, py);
    }
    ctx.closePath(); ctx.fill();
    ctx.restore();
  }

  // ===========================================================================
  // MASTER FRAME RENDERER: window.renderAtTime(t)
  // ===========================================================================
  window.renderAtTime = function renderAtTime(t) {
    const imp = getAudioImpulses(t);

    postUniforms.uTime.value = t;
    postUniforms.uMode.value = 0.0;
    postUniforms.uShake.value.set(0, 0);
    postUniforms.uZoom.value = 1.0 + imp.kickEnergy * 0.028;
    postUniforms.uFlash.value = imp.snareFlash * 0.14;
    postUniforms.uCA.value = 0.0014 + imp.kickEnergy * 0.0028;
    postUniforms.uRadialBlur.value = 0.0;
    postUniforms.uBarrel.value = 0.0;
    postUniforms.uMagGlitch.value = 0.0;
    postUniforms.uComicFlash.value = 0.0;
    postUniforms.uBgBlur.value = 0.0;
    postUniforms.uDesat3d.value = 0.0;
    postUniforms.u3dAlphaScale.value = 1.0;
    postUniforms.uBloom.value = 0.45;

    hudCtx.clearRect(0, 0, W, H);

    // =========================================================================
    // SHOT #01 (0.00 - 1.433s): GLITTER DIAMOND TUNNEL + 3D RED HANDHELD + 3D TOYS
    // =========================================================================
    if (t < 1.433) {
      sceneMain.background = new THREE.Color('#EFEBE8');
      tunnelGroup.visible = true;
      handheld.root.visible = true;
      handheld.setTheme(false);
      const showToys = t >= 0.85;
      keySwitch.visible = showToys;
      legoBrick.visible = showToys;
      starYellow.visible = showToys;
      starPink.visible = showToys;

      const lcdWord = t < 0.42 ? 'ONE' : (t < 0.86 ? 'TO THE' : (t < 1.24 ? 'TWO' : 'TO THE'));
      handheld.setLcd('red', lcdWord);

      // Tunnel rotates smoothly from 45° diamond (0..0.90s) to 0° square explosion (0.90..1.43s)
      // Keep tunnel ALWAYS visible around camera (z moves cleanly from -1.8 -> +2.4, NEVER passes behind camera!)
      const tunU = easeInOutCubic(clamp(t / 1.433));
      const tunRot = t < 0.90 ? (Math.PI * 0.25 + t * 0.30) : lerp(Math.PI * 0.25 + 0.27, 0.06, easeOutCubic((t - 0.90) / 0.45));
      tunnelGroup.rotation.z = tunRot;
      tunnelGroup.position.z = lerp(-1.8, 2.2, tunU);
      diamondRings.forEach((r, idx) => {
        r.rotation.z = Math.sin(t * 2.4 + idx * 0.32) * 0.07;
      });

      // Properly scaled 3D Red Handheld (scale 0.68 at z=1.6, camera z=10.6 -> 100% INSIDE frame with generous margin!)
      const flipAngle = t < 0.44 ? lerp(-0.32, 0.20, t / 0.44) : lerp(0.20, Math.PI * 2 + 0.24, easeInOutCubic(clamp((t - 0.44) / 0.68)));
      handheld.root.position.set(Math.sin(t * 3.0) * 0.22, Math.cos(t * 2.5) * 0.16, 1.6);
      handheld.root.rotation.set(-0.18 + Math.sin(t * 3.6) * 0.12, flipAngle, -0.18 + Math.cos(t * 2.8) * 0.10);
      handheld.root.scale.setScalar((t < 0.20 ? easeOutBack(t / 0.20) : 1.0) * (0.68 + imp.kickEnergy * 0.06));

      if (showToys) {
        const ou = easeOutBack(clamp((t - 0.85) / 0.45));
        keySwitch.position.set(lerp(-0.4, -1.65, ou), lerp(0.4, 2.55, ou), 2.2);
        keySwitch.rotation.set(0.45 + t * 1.8, t * 2.2, 0.25);
        keySwitch.scale.setScalar(0.76);

        legoBrick.position.set(lerp(0.4, 1.60, ou), lerp(-0.4, -2.45, ou), 2.1);
        legoBrick.rotation.set(0.50 - t * 1.6, t * 2.0, -0.35);
        legoBrick.scale.setScalar(0.84);

        starYellow.position.set(1.65, 2.15, 2.4);
        starYellow.rotation.set(t * 3, t * 2.5, 0.4);
        starPink.position.set(-1.55, -2.20, 2.4);
        starPink.rotation.set(-t * 2.8, t * 3.1, -0.3);
      }

      camMain.position.set(0, 0, lerp(11.4, 9.8, tunU));
      camMain.lookAt(0, 0, 0);

      // Clean HUD Layer ON TOP of 3D tunnel: Pastel glow + Magenta Diamond Reticles + Sparkle Flares + Cursor!
      const drawReticle = (rx, ry, sc) => {
        hudCtx.save();
        hudCtx.translate(rx, ry);
        hudCtx.rotate(Math.PI * 0.25);
        hudCtx.fillStyle = 'rgba(255, 255, 255, 0.88)';
        hudCtx.fillRect(-48 * sc, -48 * sc, 96 * sc, 96 * sc);
        hudCtx.strokeStyle = '#C000C8';
        hudCtx.lineWidth = 10;
        hudCtx.strokeRect(-44 * sc, -44 * sc, 88 * sc, 88 * sc);
        hudCtx.lineWidth = 6;
        hudCtx.strokeRect(-22 * sc, -22 * sc, 44 * sc, 44 * sc);
        hudCtx.restore();
      };
      const retSc = 1.0 + Math.sin(t * 8) * 0.06;
      drawReticle(W * 0.5, 165, retSc);
      drawReticle(W * 0.5, H - 165, retSc);

      // Twinkling 4-point white glitter sparkles!
      drawSparkle4(hudCtx, 230, 520, 42);
      drawSparkle4(hudCtx, 860, 620, 34);
      drawSparkle4(hudCtx, 820, 1340, 46);
      drawSparkle4(hudCtx, 240, 1460, 32);

      drawArrowCursor(hudCtx, lerp(165, 235, tunU), lerp(1320, 1185, tunU), 1.48, -0.15);

      postUniforms.uBloom.value = 0.62;
      hudTex.needsUpdate = true;
      renderer.setClearColor(0xEFEBE8, 1);
      renderer.setRenderTarget(rtScene);
      renderer.render(sceneMain, camMain);
      renderer.setRenderTarget(null);
      renderer.render(postScene, postCam);
      return;
    }

    // =========================================================================
    // SHOT #02 (1.433 - 2.033s): 3D PERSPECTIVE FLYTHROUGH ("COME!") + FLYING PROPS
    // =========================================================================
    if (t < 2.033) {
      const lt = t - 1.433;
      const u = easeOutCubic(clamp(lt / 0.60));
      sceneMain.background = new THREE.Color('#EAE8EE');
      tunnelGroup.visible = false;
      handheld.root.visible = true;
      handheld.setTheme(false);
      handheld.setLcd('red', 'TO THE');
      handheld.root.position.set(lerp(0.2, 1.55, u), lerp(0.1, 2.25, u), lerp(1.6, -4.8, u));
      handheld.root.rotation.set(u * 2.2, u * 3.8, -0.3 + u * 1.4);
      handheld.root.scale.setScalar(lerp(0.68, 0.36, u));

      keySwitch.visible = true;
      keySwitch.position.set(lerp(-1.6, -2.2, u), lerp(2.4, -2.5, u), lerp(1.8, -3.5, u));
      keySwitch.rotation.set(u * 3.5, u * 2.8, 0.4);
      keySwitch.scale.setScalar(lerp(0.76, 0.42, u));

      legoBrick.visible = true;
      legoBrick.position.set(lerp(1.5, 2.1, u), lerp(-2.3, -1.9, u), lerp(1.8, -3.2, u));
      legoBrick.rotation.set(-u * 2.4, u * 3.2, -0.5);
      legoBrick.scale.setScalar(lerp(0.84, 0.44, u));
      starYellow.visible = false;
      starPink.visible = false;

      camMain.position.set(0, 0, lerp(9.8, 12.6, u));
      camMain.lookAt(0, 0, 0);

      // Well-spaced tumbling metallic-colored 3D extruded "COME!" with perspective depth & radial blur!
      const lets = [
        { ch: 'C', col: '#6366F1', x: 175, y: 840, rot: -0.22 },
        { ch: 'O', col: '#D946EF', x: 355, y: 950, rot: 0.14 },
        { ch: 'M', col: '#FACC15', x: 540, y: 870, rot: -0.10 },
        { ch: 'E', col: '#22D3EE', x: 725, y: 960, rot: 0.18 },
        { ch: '!', col: '#EC4899', x: 890, y: 880, rot: 0.24 },
      ];
      lets.forEach((l, idx) => {
        hudCtx.save();
        hudCtx.translate(lerp(W * 0.5, l.x, u), lerp(H * 0.5, l.y, u) + Math.sin(u * 8 + idx) * 26);
        hudCtx.rotate(l.rot * (1.4 - u * 0.5));
        const sc = lerp(1.65, 0.96, u);
        hudCtx.scale(sc, sc);
        drawPixelText(hudCtx, l.ch, 0, 0, 19, {
          fill: l.col,
          outline: '#111111',
          outlinePx: 8,
          extrudeX: 16,
          extrudeY: 20,
          extrudeSteps: 8,
          glowColor: l.col,
          glowBlur: 18,
        });
        hudCtx.restore();
      });

      postUniforms.uRadialBlur.value = 1.05 * Math.sin(u * Math.PI) + 0.35;
      postUniforms.uCA.value = 0.015;
      postUniforms.uBloom.value = 0.55;

      hudTex.needsUpdate = true;
      renderer.setClearColor(0xEAE8EE, 1);
      renderer.setRenderTarget(rtScene);
      renderer.render(sceneMain, camMain);
      renderer.setRenderTarget(null);
      renderer.render(postScene, postCam);
      return;
    }

    // =========================================================================
    // SHOTS #03 (2.033-2.500s) & #13 (9.567-10.033s): 3-PROP STACK (0% CLIPPING!)
    // =========================================================================
    if ((t >= 2.033 && t < 2.500) || (t >= 9.567 && t < 10.033)) {
      const lt = t < 5.0 ? (t - 2.033) : (t - 9.567);
      const u = easeOutBack(clamp(lt / 0.24));
      sceneMain.background = new THREE.Color('#F4ECEC');
      tunnelGroup.visible = false;
      legoBrick.visible = false;
      starYellow.visible = false;
      starPink.visible = false;
      keySwitch.visible = true;
      handheld.root.visible = true;
      handheld.setTheme(false);
      handheld.setLcd('red', 'RIGHT');

      // Clean studio-proportioned 3-prop vertical stack — 100% INSIDE 9:16 margins!
      keySwitch.position.set(0, lerp(3.4, 2.75, u), 0.6);
      keySwitch.rotation.set(0.45, -0.38 + lt * 0.9, 0.08);
      keySwitch.scale.setScalar(0.86);

      handheld.root.position.set(0, lerp(-3.6, -2.55, u), 0.6);
      handheld.root.rotation.set(-0.20, 0.28 - lt * 0.8, -0.08);
      handheld.root.scale.setScalar(0.66);

      camMain.position.set(0, 0, 10.6);
      camMain.lookAt(0, 0, 0);

      // Middle beveled metallic "LEFT" arrow plate + Red Figma/AE Bounding Box!
      hudCtx.save();
      hudCtx.translate(W * 0.5, H * 0.50);
      hudCtx.rotate(-0.04);
      hudCtx.shadowColor = 'rgba(0,0,0,0.22)'; hudCtx.shadowBlur = 22; hudCtx.shadowOffsetY = 10;
      const mg = hudCtx.createLinearGradient(0, -120, 0, 120);
      mg.addColorStop(0, '#F3F4F6');
      mg.addColorStop(0.5, '#D1D5DB');
      mg.addColorStop(1, '#9CA3AF');
      hudCtx.fillStyle = mg;
      hudCtx.beginPath();
      hudCtx.moveTo(-280, 0); hudCtx.lineTo(-135, -125); hudCtx.lineTo(-135, -66);
      hudCtx.lineTo(280, -66); hudCtx.lineTo(280, 66); hudCtx.lineTo(-135, 66);
      hudCtx.lineTo(-135, 125); hudCtx.closePath();
      hudCtx.fill();
      hudCtx.shadowBlur = 0;
      hudCtx.strokeStyle = '#111111'; hudCtx.lineWidth = 8; hudCtx.stroke();
      drawPixelText(hudCtx, 'LEFT', 42, 4, 15, { fill: '#FACC15', outline: '#111111', outlinePx: 6 });

      hudCtx.strokeStyle = '#EF4444'; hudCtx.lineWidth = 5;
      hudCtx.strokeRect(-308, -144, 616, 288);
      [[-308,-144],[308,-144],[-308,144],[308,144],[0,-144],[0,144]].forEach(([bx,by]) => {
        hudCtx.fillStyle = '#EF4444'; hudCtx.fillRect(bx - 10, by - 10, 20, 20);
      });
      hudCtx.restore();

      if (lt > 0.30) {
        const wu = easeInOutCubic(clamp((lt - 0.30) / 0.165));
        const pw = lerp(120, W + 400, wu);
        hudCtx.fillStyle = '#E600E6';
        roundRectPath(hudCtx, -200, H * 0.5 - lerp(220, H * 0.65, wu), pw, lerp(440, H * 1.3, wu), 220);
        hudCtx.fill();
      }

      hudTex.needsUpdate = true;
      renderer.setClearColor(0xF4ECEC, 1);
      renderer.setRenderTarget(rtScene);
      renderer.render(sceneMain, camMain);
      renderer.setRenderTarget(null);
      renderer.render(postScene, postCam);
      return;
    }

    // =========================================================================
    // SHOTS #04 (2.500-2.967s) & #14 (10.033-10.500s): LUMINOUS POP-RISOGRAPH
    // =========================================================================
    if ((t >= 2.500 && t < 2.967) || (t >= 10.033 && t < 10.500)) {
      const isSecond = t > 8.0;
      const lt = isSecond ? (t - 10.033) : (t - 2.500);
      drawRisographWorld(hudCtx, lt, isSecond ? '10x' : 'right', isSecond);
      postUniforms.uMode.value = 1.0;
      postUniforms.uBloom.value = 0.55;
      hudTex.needsUpdate = true;
      renderer.setRenderTarget(null);
      renderer.render(postScene, postCam);
      return;
    }

    // =========================================================================
    // SHOTS #05 (2.967-3.300s) & #15 (10.500-10.833s): 2.5D MS-PAINT COLLAGE
    // =========================================================================
    if ((t >= 2.967 && t < 3.300) || (t >= 10.500 && t < 10.833)) {
      const isSecond = t > 8.0;
      const lt = isSecond ? (t - 10.500) : (t - 2.967);
      drawWebcoreOSWorld(
        hudCtx,
        lt,
        isSecond ? murielHalftone : davidHalftone,
        isSecond ? 'RLNC - OPTIMUM' : 'TWO - OPTIMUM',
        isSecond ? 'PROF. MURIEL' : 'DAVID (BBW)'
      );
      postUniforms.uMode.value = 1.0;
      postUniforms.uBloom.value = 0.45;
      hudTex.needsUpdate = true;
      renderer.setRenderTarget(null);
      renderer.render(postScene, postCam);
      return;
    }

    // =========================================================================
    // SHOTS #06-#07 (3.300-5.733s) & #16-#17 (10.833-13.267s): DIAGONAL RIBBONS
    // =========================================================================
    if ((t >= 3.300 && t < 5.733) || (t >= 10.833 && t < 13.267)) {
      const cycle = t < 8.0 ? 1 : 2;
      const isSlam = (t >= 5.200 && t < 5.733) || (t >= 12.733 && t < 13.267);
      const lt = isSlam
        ? (cycle === 1 ? t - 5.200 : t - 12.733)
        : (cycle === 1 ? t - 3.300 : t - 10.833);
      drawRibbonKineticWorld(hudCtx, lt, isSlam, cycle);
      postUniforms.uMode.value = 1.0;
      postUniforms.uShake.value.set(
        Math.sin(t * 95) * imp.kickEnergy * 0.008,
        Math.cos(t * 82) * imp.kickEnergy * 0.008
      );
      hudTex.needsUpdate = true;
      renderer.setRenderTarget(null);
      renderer.render(postScene, postCam);
      return;
    }

    // =========================================================================
    // SHOTS #08 (5.733-6.300s) & #18 (13.267-13.833s): COMIC SUNBURST HERO POSTER
    // =========================================================================
    if ((t >= 5.733 && t < 6.300) || (t >= 13.267 && t < 13.833)) {
      const cycle = t < 8.0 ? 1 : 2;
      const lt = cycle === 1 ? (t - 5.733) : (t - 13.267);
      drawComicSunburstHeroWorld(
        hudCtx,
        lt,
        cycle === 1 ? kentDavidCutout : murielCutout,
        cycle === 1 ? davidBwImg : kentPodiumCleanImg,
        assets,
        cycle
      );
      postUniforms.uMode.value = 1.0;
      postUniforms.uFlash.value = lt < 0.08 ? 0.50 : imp.snareFlash * 0.20;
      hudTex.needsUpdate = true;
      renderer.setRenderTarget(null);
      renderer.render(postScene, postCam);
      return;
    }

    // =========================================================================
    // SHOTS #09 (6.300-6.800s) & #19 (13.833-14.333s): CURVED 3D PURPLE GRID
    // =========================================================================
    if ((t >= 6.300 && t < 6.800) || (t >= 13.833 && t < 14.333)) {
      const lt = t < 8.0 ? (t - 6.300) : (t - 13.833);
      barrel.cyl.rotation.y = lt * 1.18;
      barrel.clap.rotation.z = -0.18 + Math.sin(lt * 10) * 0.06;
      barrel.clap.scale.setScalar(0.72);
      barrel.clap.position.set(lerp(-0.10, 0.25, clamp(lt / 0.45)), 1.88, -5.4);

      const u = easeOutBack(clamp(lt / 0.22));
      hudCtx.save();
      hudCtx.translate(W * 0.5, H * 0.52);
      hudCtx.scale(lerp(0.86, 1.04, u), lerp(0.86, 1.04, u));
      drawPixelText(hudCtx, 'LEFT', 0, -145, 22, {
        fill: '#FFFFFF', outline: '#1E1B4B', outlinePx: 10, extrudeX: 18, extrudeY: 24, extrudeSteps: 9, extrudeColor: '#1E0848',
        glowColor: '#C4B5FD', glowBlur: 18,
      });
      drawPixelText(hudCtx, 'RIGHT', 0, 125, 22, {
        fill: '#FFFFFF', outline: '#1E1B4B', outlinePx: 10, extrudeX: 18, extrudeY: 24, extrudeSteps: 9, extrudeColor: '#1E0848',
        glowColor: '#C4B5FD', glowBlur: 18,
      });

      // Generous wide speech bubble (360px wide w/ px=7 -> 100% padding around both '10X!' & 'RLNC!'!)
      hudCtx.save();
      hudCtx.translate(-45, -310);
      hudCtx.rotate(-0.12);
      hudCtx.fillStyle = '#FFFFFF';
      roundRectPath(hudCtx, -180, -56, 360, 112, 22);
      hudCtx.fill();
      hudCtx.strokeStyle = '#111111'; hudCtx.lineWidth = 8; hudCtx.stroke();
      drawPixelText(hudCtx, t < 8.0 ? '10X!' : 'RLNC!', 0, 4, 7, { fill: '#111111', outline: null, outlinePx: 0 });
      hudCtx.restore();
      hudCtx.restore();

      // Bold, softly foreground-DoF-blurred "PARENTAL ADVISORY" badge bottom-right (exact 18.mp4!)
      hudCtx.save();
      hudCtx.filter = 'blur(4px)';
      hudCtx.translate(825, 1650);
      hudCtx.rotate(-0.24);
      hudCtx.shadowColor = 'rgba(0,0,0,0.45)'; hudCtx.shadowBlur = 24;
      hudCtx.fillStyle = '#FFFFFF';
      hudCtx.fillRect(-230, -135, 460, 270);
      hudCtx.shadowBlur = 0;
      hudCtx.strokeStyle = '#111111'; hudCtx.lineWidth = 12; hudCtx.strokeRect(-230, -135, 460, 270);
      hudCtx.fillStyle = '#111111'; hudCtx.fillRect(-214, -118, 428, 66);
      hudCtx.fillStyle = '#FFFFFF'; hudCtx.font = '900 38px Impact, sans-serif'; hudCtx.textAlign = 'center';
      hudCtx.fillText('PARENTAL', 0, -72);
      hudCtx.fillStyle = '#111111'; hudCtx.font = '900 66px Impact, sans-serif';
      hudCtx.fillText('ADVISORY', 0, 26);
      hudCtx.font = '900 30px Consolas, monospace';
      hudCtx.fillText('EXTREME 10X SPEED', 0, 92);
      hudCtx.restore();

      // White pixel hand cursor cleanly below-right of 'RIGHT' (zero overlap on 'H'!)
      drawPixelHandCursor(hudCtx, lerp(850, 775, clamp(lt / 0.35)), lerp(1360, 1235, clamp(lt / 0.35)), 1.55, -0.15);

      postUniforms.uBarrel.value = 0.34;
      postUniforms.uBloom.value = 0.52;
      hudTex.needsUpdate = true;
      renderer.setClearColor(0x4A1696, 1);
      renderer.setRenderTarget(rtScene);
      renderer.render(barrel.sc, camBarrel);
      renderer.setRenderTarget(null);
      renderer.render(postScene, postCam);
      return;
    }

    // =========================================================================
    // SHOTS #10-#12 (6.800-9.567s) & #20 (14.333-15.000s): LUMINOUS COSMIC STARFIELD
    // =========================================================================
    if ((t >= 6.800 && t < 9.567) || (t >= 14.333 && t < 15.000)) {
      drawPixelStarfieldBg(hudCtx, t, 0.0, 0.0);

      if (t < 7.567 || t >= 14.333) {
        const isSecond = t >= 14.333;
        const lt = isSecond ? (t - 14.333) : (t - 6.800);
        drawPastelRainbowArch(hudCtx, W * 0.5, 1020, 445, lt);

        // Pose #1 (opt_leap_kick) in #10, Pose #6 (opt_punk_mugshot) in #20
        drawHeroPose(hudCtx, isSecond ? optMugshotImg : optLeapImg, W * 0.5, 365 + Math.sin(lt * 14) * 20, 490, {
          rot: Math.sin(lt * 8) * 0.08,
          glowColor: 'rgba(244, 114, 182, 0.92)',
          glowBlur: 44,
        });

        drawNyanInfinityComet(hudCtx, lerp(110, 880, clamp(lt / 0.72)), 1565 + Math.sin(lt * 12) * 32, infinityNeonCanvas, lt);

        // Pose #2 (opt_punk_shades) in #10, Pose #3 (opt_katana_hero) in #20
        drawHeroPose(hudCtx, isSecond ? optKatanaImg : optShadesImg, 810, 1345 + Math.cos(lt * 12) * 18, 420, {
          rot: -0.07,
          glowColor: 'rgba(56, 244, 255, 0.92)',
          glowBlur: 38,
        });

        // Clean official wordmark nicely spaced INSIDE the dark arch pocket BELOW rainbow stripes!
        hudCtx.save();
        hudCtx.shadowColor = '#38F4FF';
        hudCtx.shadowBlur = 24;
        hudCtx.drawImage(optLogoImg, W * 0.5 - 170, 815, 340, 80);
        hudCtx.restore();

        // Bright electric neon high-contrast GO! / LEFT (cyan/gold/lime — ZERO dark blue on black!)
        const showGo = lt > 0.34;
        drawSmoothGlow(hudCtx, W * 0.5, 1045, 340, 56, 244, 255, 0.36);
        drawPixelText(hudCtx, showGo ? 'GO!' : 'LEFT', W * 0.5, 1045, showGo ? 26 : 21, {
          colors: showGo ? ['#38F8FF', '#FACC15', '#4ADE80'] : ['#E879F9', '#38F8FF', '#FACC15', '#4ADE80'],
          outline: '#111111',
          outlinePx: 9,
          extrudeX: 12,
          extrudeY: 14,
          extrudeSteps: 6,
          glowColor: '#38F8FF',
          glowBlur: 32,
        });

        if (!isSecond && t >= 7.44) postUniforms.uMagGlitch.value = smoothstep(7.44, 7.56, t);
        if (isSecond && t >= 14.94) postUniforms.uComicFlash.value = 1.0;
      } else if (t < 8.233) {
        const lt = t - 7.567;
        drawHeroPose(hudCtx, optKatanaImg, W * 0.5, 420 + Math.sin(lt * 10) * 18, 550, {
          scale: 0.96 + imp.kickEnergy * 0.12,
          glowColor: 'rgba(56, 244, 255, 0.95)',
          glowBlur: 44,
        });
        drawNyanInfinityComet(hudCtx, lerp(80, 960, clamp(lt / 0.66)), 1560, infinityNeonCanvas, lt);

        drawSmoothGlow(hudCtx, W * 0.5, 985, 360, 255, 255, 255, 0.25);
        drawPixelText(hudCtx, 'GOT A', W * 0.5, 805, 11, { fill: '#FFFFFF', outline: '#111111', outlinePx: 5, glowColor: '#38F4FF', glowBlur: 18 });
        drawPixelText(hudCtx, 'BIG', W * 0.5, 985, 28, {
          fill: '#FFFFFF', outline: '#111111', outlinePx: 10, extrudeX: 14, extrudeY: 16, extrudeSteps: 6, glowColor: '#FFFFFF', glowBlur: 34,
        });
        drawPixelText(hudCtx, '10X!', W * 0.5, 1185, 18, {
          fill: '#FACC15', outline: '#111111', outlinePx: 7, glowColor: '#FACC15', glowBlur: 26,
        });
        if (lt < 0.10) postUniforms.uMagGlitch.value = 1.0 - lt / 0.10;
      } else {
        const lt = t - 8.233;
        const isPro = lt >= 0.56;
        if (!isPro) {
          drawPixelText(hudCtx, 'ZERO LAG', W * 0.5, 760, 12, { fill: '#FFFFFF', outline: '#111111', outlinePx: 5, glowColor: '#38F4FF', glowBlur: 18 });
          drawPixelText(hudCtx, 'RLNC', W * 0.5, 945, 26, {
            fill: '#FFFFFF', outline: '#111111', outlinePx: 10, extrudeX: 14, extrudeY: 16, extrudeSteps: 6, glowColor: '#38F4FF', glowBlur: 32,
          });
          drawPixelText(hudCtx, 'WHIP', W * 0.5, 1135, 16, { fill: '#FACC15', outline: '#111111', outlinePx: 7, glowColor: '#FACC15', glowBlur: 24 });
          drawHeroPose(hudCtx, optSlashImg, 690, 1495 + Math.sin(lt * 16) * 24, 540, {
            rot: 0.08,
            glowColor: 'rgba(244, 114, 182, 0.95)',
            glowBlur: 44,
          });
        } else {
          const pu = easeOutBack(clamp((lt - 0.56) / 0.25));
          const sc = lerp(0.86, 1.12, clamp((lt - 0.56) / 0.75));
          drawSmoothGlow(hudCtx, W * 0.5, 910, 420, 250, 204, 21, 0.28);
          hudCtx.save();
          hudCtx.translate(W * 0.5, 910);
          hudCtx.scale(sc, sc);
          // Crisp 7x7 "LIKE A" + "PRO" with intense radiant bloom!
          drawPixelText(hudCtx, 'LIKE A', 0, -145, 12, {
            fill: '#FFFFFF', outline: '#111111', outlinePx: 5, glowColor: '#FEF08A', glowBlur: 22,
          });
          drawPixelText(hudCtx, 'PRO', 0, 35, 30, {
            fill: '#FFFFFF', outline: '#111111', outlinePx: 11, extrudeX: 16, extrudeY: 18, extrudeSteps: 7, glowColor: '#FFFFFF', glowBlur: 38,
          });
          hudCtx.restore();

          // Radiant golden glowing arrow cursor cleanly outside bottom-right of "PRO" (0% overlap on 'O'!)
          drawArrowCursor(hudCtx, lerp(960, 848, pu), lerp(1185, 1082, pu), 1.48, -0.35, '#FACC15', '#FFFFFF', 0, 'rgba(250,204,21,0.95)');

          drawHeroPose(hudCtx, optMegaImg, W * 0.5, 1525 + Math.sin(lt * 14) * 18, 560, {
            scale: 1.0 + imp.kickEnergy * 0.10,
            glowColor: 'rgba(250, 204, 21, 0.95)',
            glowBlur: 46,
          });
        }
      }

      postUniforms.uMode.value = 1.0;
      postUniforms.uBloom.value = 0.85;
      hudTex.needsUpdate = true;
      renderer.setRenderTarget(null);
      renderer.render(postScene, postCam);
      return;
    }

    // =========================================================================
    // SHOT #21 (15.000 - 22.100s): 3D INDIGO HANDHELD (0% CLIP!) + SILVER BOKEH OUTRO!
    // =========================================================================
    const lt = t - 15.000;
    const isEndCard = t >= 18.40;
    const desat = smoothstep(18.25, 19.65, t);
    const bokeh = smoothstep(18.25, 19.85, t);

    // Draw Cosmic '+' Starfield onto hudCanvas (multicolor -> dreamy silver-white bokeh!)
    drawPixelStarfieldBg(hudCtx, t, desat, bokeh);

    // Render 3D Indigo Handheld with TRUE ALPHA=0 background so ALL 74 '+' stars shine behind it!
    sceneMain.background = null;
    tunnelGroup.visible = false;
    keySwitch.visible = false;
    legoBrick.visible = false;
    starYellow.visible = false;
    starPink.visible = false;
    handheld.root.visible = true;
    handheld.setTheme(true);
    handheld.setLcd(t < 17.25 ? 'logo' : 'kaomoji', t < 17.25 ? 'OPTIMUM' : 'ヽ(。>ᴗ<)ﾉ♡');

    // Properly scaled & pulled-back 3D Indigo Handheld (scale 0.72 -> 0.48 at z=0.8 -> -2.0, camera z=10.2 -> 0% CLIPPING!)
    const pull = easeInOutCubic(clamp(lt / 4.2));
    handheld.root.position.set(0, lerp(0.12, 0.04, pull), lerp(0.8, -2.0, pull));
    handheld.root.rotation.set(
      lerp(-0.16, 0.14, pull) + Math.sin(lt * 1.4) * 0.08,
      lerp(-0.36, 0.24, pull) + Math.sin(lt * 1.1) * 0.14,
      lerp(-0.12, 0.05, pull)
    );
    handheld.root.scale.setScalar(lerp(0.76, 0.50, pull));

    camMain.position.set(0, 0, 10.2);
    camMain.lookAt(0, 0, 0);

    renderer.setClearColor(0x000000, 0);
    renderer.setRenderTarget(rtScene);
    renderer.clear(true, true, true);
    renderer.render(sceneMain, camMain);
    renderer.setRenderTarget(null);

    // Composite 3D Indigo Console (with smooth soft opacity fade to subtle silhouette after 18.4s — ZERO boxy artifact!)
    postUniforms.uMode.value = 2.0;
    postUniforms.uBgBlur.value = bokeh * 2.2;
    postUniforms.uDesat3d.value = desat;
    postUniforms.u3dAlphaScale.value = lerp(1.0, 0.26, bokeh);
    postUniforms.uBloom.value = 0.78;
    if (lt < 0.26) postUniforms.uMagGlitch.value = 1.0 - lt / 0.26;

    hudTex.needsUpdate = true;
    renderer.render(postScene, postCam);

    // Crisp unblurred End-Card Typography Layer (18.35 - 22.10s)
    if (isEndCard) {
      const ea = smoothstep(18.35, 19.05, t);
      hudCtx.clearRect(0, 0, W, H);
      hudCtx.save();
      hudCtx.globalAlpha = ea;

      // Smooth soft radial silver aura behind white logo (NO square box!)
      drawSmoothGlow(hudCtx, W * 0.5, H * 0.50, 440, 255, 255, 255, 0.12 * ea);

      hudCtx.fillStyle = 'rgba(235, 240, 250, 0.90)';
      hudCtx.font = 'italic 600 34px "Segoe UI", Arial, sans-serif';
      hudCtx.textAlign = 'center';
      hudCtx.fillText('multipath memory layer by', W * 0.5, H * 0.435);

      hudCtx.save();
      hudCtx.shadowColor = 'rgba(255, 255, 255, 0.78)';
      hudCtx.shadowBlur = 28;
      hudCtx.drawImage(optLogoImg, W * 0.5 - 355, H * 0.465, 710, 168);
      hudCtx.restore();

      hudCtx.fillStyle = 'rgba(225, 232, 242, 0.85)';
      hudCtx.font = '600 28px "Segoe UI", Arial, sans-serif';
      hudCtx.fillText('"two" - bbno$  •  128 BPM', W * 0.5, H * 0.725);
      hudCtx.fillText('Optimum RLNC Visual / Motion Study', W * 0.5, H * 0.752);
      hudCtx.fillStyle = 'rgba(185, 195, 212, 0.78)';
      hudCtx.font = '700 24px Consolas, monospace';
      hudCtx.fillText('BANGKOK TO GLOBAL', W * 0.5, H * 0.779);

      hudCtx.drawImage(infinityWhiteCanvas, W * 0.5 - 30, H * 0.798, 60, 60);
      hudCtx.restore();

      hudTex.needsUpdate = true;
      crispQuad.visible = true;
      renderer.autoClear = false;
      renderer.render(crispScene, postCam);
      renderer.autoClear = true;
      crispQuad.visible = false;
    }
  };

  const crispScene = new THREE.Scene();
  const crispQuad = new THREE.Mesh(
    new THREE.PlaneGeometry(2, 2),
    new THREE.MeshBasicMaterial({ map: hudTex, transparent: true, depthTest: false, depthWrite: false })
  );
  crispQuad.visible = false;
  crispScene.add(crispQuad);

  window.renderAtTime(0.0);
  window.__APP_READY = true;
}

init().catch((err) => {
  console.error(err);
  window.__APP_ERROR = String(err);
});
