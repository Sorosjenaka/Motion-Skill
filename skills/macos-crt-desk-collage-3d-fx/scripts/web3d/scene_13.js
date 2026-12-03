import * as THREE from './three.module.js';
import {
  createCuttingMatCanvas,
  createMacWallpaperCanvas,
  createMacDockCanvas,
  createMacPreviewChromeCanvas,
  drawCemeteryScene,
  drawMacNotesWindow,
  drawPunkPosterBase,
} from './ui_textures.js';

const W = 1080, H = 1080;
const canvasEl = document.getElementById('gl');

const renderer = new THREE.WebGLRenderer({
  canvas: canvasEl,
  antialias: true,
  preserveDrawingBuffer: true,
  powerPreference: 'high-performance',
});
renderer.setSize(W, H, false);
renderer.setPixelRatio(1);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.02;

try {
  const gl = renderer.getContext();
  const dbg = gl.getExtension('WEBGL_debug_renderer_info');
  window.__GPU_RENDERER = dbg ? gl.getParameter(dbg.UNMASKED_RENDERER_WEBGL) : gl.getParameter(gl.RENDERER);
} catch (e) {
  window.__GPU_RENDERER = 'unknown';
}

// =============================================================================
// V2 CUSTOM GLSL SHADER: AUTHENTIC BLUE CRT SCANLINE + UV BLOCK GLITCH + RGB SPLIT
// (ZERO SOLID FLAT ORANGE BARS! SEMI-TRANSPARENT SCREEN BLEND OPTION FOR 7.00s!)
// =============================================================================
function createCRTGlitchMaterial(texture, additiveScreen = false) {
  return new THREE.ShaderMaterial({
    transparent: true,
    depthWrite: false,
    blending: additiveScreen ? THREE.AdditiveBlending : THREE.NormalBlending,
    uniforms: {
      uMap: { value: texture },
      uTime: { value: 0.0 },
      uGlitchAmt: { value: 0.0 },
      uBloom: { value: 0.0 },
      uOpacity: { value: 1.0 },
      uScanDensity: { value: 225.0 },
    },
    vertexShader: `
      varying vec2 vUv;
      void main() {
        vUv = uv;
        gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
      }
    `,
    fragmentShader: `
      uniform sampler2D uMap;
      uniform float uTime;
      uniform float uGlitchAmt;
      uniform float uBloom;
      uniform float uOpacity;
      uniform float uScanDensity;
      varying vec2 vUv;

      float hash11(float p) {
        p = fract(p * 0.1031);
        p *= p + 33.33;
        p *= p + p;
        return fract(p);
      }

      void main() {
        vec2 uv = vUv;
        float tStep = floor(uTime * 18.0);
        // Horizontal UV block-shift displacement (authentic AE Pixel Sort / Displacement — keeps face 100% readable!)
        float band = floor(uv.y * 36.0);
        float fineBand = floor(uv.y * 92.0);
        float r1 = hash11(band * 17.3 + tStep * 3.1);
        float r2 = hash11(fineBand * 29.7 + tStep * 5.7);

        float shift = 0.0;
        if (uGlitchAmt > 0.02) {
          float trigger = step(0.66 - uGlitchAmt * 0.28, r1);
          shift += trigger * (r1 - 0.5) * 0.18 * uGlitchAmt;
          float fineTrig = step(0.76 - uGlitchAmt * 0.22, r2);
          shift += fineTrig * (r2 - 0.5) * 0.09 * uGlitchAmt;
        }
        vec2 suv = vec2(clamp(uv.x + shift, 0.001, 0.999), uv.y);

        vec4 tex = texture2D(uMap, suv);
        float alpha = tex.a;
        if (alpha < 0.04) discard;

        // Horizontal RGB chromatic aberration split on glitch peaks
        float rgbOff = 0.004 + 0.020 * uGlitchAmt;
        vec4 tR = texture2D(uMap, vec2(clamp(suv.x + rgbOff, 0.001, 0.999), suv.y));
        vec4 tB = texture2D(uMap, vec2(clamp(suv.x - rgbOff, 0.001, 0.999), suv.y));

        // Soft luminous CRT blue ramp (#182F4E -> #3A78C2 -> #6CC0F5 -> #E0F6FF)
        float lum  = dot(tex.rgb, vec3(0.299, 0.587, 0.114));
        float lumR = dot(tR.rgb,  vec3(0.299, 0.587, 0.114));
        float lumB = dot(tB.rgb,  vec3(0.299, 0.587, 0.114));

        vec3 darkBlue = vec3(0.08, 0.18, 0.34);
        vec3 midBlue  = vec3(0.23, 0.52, 0.82);
        vec3 hiCyan   = vec3(0.74, 0.93, 1.00);
        vec3 col = mix(darkBlue, midBlue, smoothstep(0.06, 0.62, lum));
        col = mix(col, hiCyan, smoothstep(0.58, 0.96, lum));

        // Chromatic fringe from RGB channel shift (authentic red-orange left / cyan right edge fringe, NO flat solid bars!)
        float fringeR = max(0.0, (lumR * tR.a) - (lum * alpha));
        float fringeB = max(0.0, (lumB * tB.a) - (lum * alpha));
        col += vec3(0.95, 0.32, 0.12) * fringeR * (0.45 + 1.35 * uGlitchAmt);
        col += vec3(0.15, 0.82, 1.00) * fringeB * (0.35 + 0.95 * uGlitchAmt);

        // Soft horizontal CRT scanlines
        float scan = 0.68 + 0.32 * sin(uv.y * uScanDensity * 3.14159);
        col *= scan;

        // Delicate 1-2px horizontal crimson-orange micro-tear streaks ONLY on heavy glitch peaks (2.50s & 3.35s)
        if (uGlitchAmt > 0.45) {
          float microTear = step(0.968, hash11(floor(uv.y * 140.0) * 19.1 + tStep * 4.3)) * step(0.18, uv.y) * step(uv.y, 0.62);
          col = mix(col, vec3(0.96, 0.28, 0.14), microTear * 0.85 * uGlitchAmt);
        }

        // Cyan #38D8FF phosphor bloom
        if (uBloom > 0.01) {
          col += vec3(0.22, 0.84, 1.00) * (0.28 + 0.65 * lum) * uBloom;
        }

        gl_FragColor = vec4(col, alpha * uOpacity);
      }
    `,
  });
}

// =============================================================================
// LOAD ALL ANIME ASSETS
// =============================================================================
function loadImg(url) {
  return new Promise((resolve, reject) => {
    const img = new Image();
    img.crossOrigin = 'anonymous';
    img.onload = () => resolve(img);
    img.onerror = reject;
    img.src = url;
  });
}

const texLoader = new THREE.TextureLoader();
function loadTex(url) {
  return new Promise((resolve, reject) => {
    texLoader.load(url, (t) => {
      t.colorSpace = THREE.SRGBColorSpace;
      t.anisotropy = renderer.capabilities.getMaxAnisotropy();
      resolve(t);
    }, undefined, reject);
  });
}

const [
  grinImg, reachImg, skyImg, darkImg,
  grinTex, reachTex, skyTex, darkTex,
] = await Promise.all([
  loadImg('/assets/pose_grin_cutout.png'),
  loadImg('/assets/pose_reach_cutout.png'),
  loadImg('/assets/card_lean_sky.png'),
  loadImg('/assets/card_stand_dark.png'),
  loadTex('/assets/pose_grin_cutout.png'),
  loadTex('/assets/pose_reach_cutout.png'),
  loadTex('/assets/card_lean_sky.png'),
  loadTex('/assets/card_stand_dark.png'),
]);

// Build a dedicated moody dark-room REACHING portrait texture for the top-right 3D cutting-mat print!
// (Matches 13.mp4's forward-reaching hands on dark background!)
const reachDarkCanvas = document.createElement('canvas');
reachDarkCanvas.width = 1024; reachDarkCanvas.height = 1024;
{
  const rctx = reachDarkCanvas.getContext('2d');
  const bg = rctx.createRadialGradient(512, 420, 60, 512, 512, 720);
  bg.addColorStop(0, '#2A2F3A');
  bg.addColorStop(0.6, '#14171D');
  bg.addColorStop(1, '#090A0D');
  rctx.fillStyle = bg;
  rctx.fillRect(0, 0, 1024, 1024);
  rctx.drawImage(reachImg, 40, 20, 944, 984);
}
const reachDarkTex = new THREE.CanvasTexture(reachDarkCanvas);
reachDarkTex.colorSpace = THREE.SRGBColorSpace;
reachDarkTex.anisotropy = renderer.capabilities.getMaxAnisotropy();

// =============================================================================
// SHARED 2D OVERLAY & SUBTLE FILM GRAIN / VIGNETTE LAYER
// =============================================================================
const overlayCanvas = document.createElement('canvas');
overlayCanvas.width = W; overlayCanvas.height = H;
const octx = overlayCanvas.getContext('2d');
const overlayTex = new THREE.CanvasTexture(overlayCanvas);
overlayTex.colorSpace = THREE.SRGBColorSpace;

const orthoScene = new THREE.Scene();
const orthoCam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 10);
const overlayPlane = new THREE.Mesh(
  new THREE.PlaneGeometry(2, 2),
  new THREE.MeshBasicMaterial({ map: overlayTex, transparent: true, depthTest: false })
);
orthoScene.add(overlayPlane);

// =============================================================================
// SCENE A — 3D STAGE FOR ACTS III, IV, V
// =============================================================================
const stageScene = new THREE.Scene();
const stageCam = new THREE.PerspectiveCamera(42, 1.0, 0.1, 100);
stageCam.position.set(0, 0, 10);

const wallTex = new THREE.CanvasTexture(createMacWallpaperCanvas());
wallTex.colorSpace = THREE.SRGBColorSpace;
const wallMesh = new THREE.Mesh(
  new THREE.PlaneGeometry(18, 18),
  new THREE.MeshBasicMaterial({ map: wallTex })
);
wallMesh.position.set(0, 0, -4.5);
stageScene.add(wallMesh);

const solidBgMat = new THREE.MeshBasicMaterial({ color: 0x171718 });
const solidBgMesh = new THREE.Mesh(new THREE.PlaneGeometry(20, 20), solidBgMat);
solidBgMesh.position.set(0, 0, -4.2);
stageScene.add(solidBgMesh);

// --- ACT III GROUP ---
const act3Group = new THREE.Group();
stageScene.add(act3Group);

const act3BgCanvas = document.createElement('canvas');
act3BgCanvas.width = 1024; act3BgCanvas.height = 1024;
const a3ctx = act3BgCanvas.getContext('2d');
const act3BgTex = new THREE.CanvasTexture(act3BgCanvas);
act3BgTex.colorSpace = THREE.SRGBColorSpace;
const act3BgPlane = new THREE.Mesh(
  new THREE.PlaneGeometry(7.2, 7.2),
  new THREE.MeshBasicMaterial({ map: act3BgTex })
);
act3Group.add(act3BgPlane);

const crtGrinMat = createCRTGlitchMaterial(grinTex, false);
const crtGrinPlane = new THREE.Mesh(new THREE.PlaneGeometry(4.85, 4.85), crtGrinMat);
crtGrinPlane.position.set(-0.74, -0.58, 0.14);
act3Group.add(crtGrinPlane);

// Dedicated foreground plane for "CHAINSAW MAN" at z=0.20 so ZERO pixels are ever occluded by Denji's elbow!
const chainsawLabelCanvas = document.createElement('canvas');
chainsawLabelCanvas.width = 1024; chainsawLabelCanvas.height = 1024;
{
  const clctx = chainsawLabelCanvas.getContext('2d');
  clctx.clearRect(0, 0, 1024, 1024);
  clctx.fillStyle = '#D95E3A';
  clctx.font = '900 44px Impact, "Arial Black", sans-serif';
  clctx.textAlign = 'right';
  clctx.fillText('CHAINSAW MAN', 955, 646);
}
const chainsawLabelTex = new THREE.CanvasTexture(chainsawLabelCanvas);
chainsawLabelTex.colorSpace = THREE.SRGBColorSpace;
const chainsawLabelPlane = new THREE.Mesh(
  new THREE.PlaneGeometry(7.2, 7.2),
  new THREE.MeshBasicMaterial({ map: chainsawLabelTex, transparent: true })
);
chainsawLabelPlane.position.set(0, 0, 0.20);
chainsawLabelPlane.visible = false;
act3Group.add(chainsawLabelPlane);

const previewChromeTex = new THREE.CanvasTexture(createMacPreviewChromeCanvas());
previewChromeTex.colorSpace = THREE.SRGBColorSpace;
const previewChromePlane = new THREE.Mesh(
  new THREE.PlaneGeometry(7.45, 7.45),
  new THREE.MeshBasicMaterial({ map: previewChromeTex, transparent: true })
);
previewChromePlane.position.set(0, 0.30, 0.25);
act3Group.add(previewChromePlane);

// --- ACT IV GROUP ---
const act4Group = new THREE.Group();
stageScene.add(act4Group);

const notesCanvas = document.createElement('canvas');
notesCanvas.width = 1024; notesCanvas.height = 1024;
const nctx = notesCanvas.getContext('2d');
const notesTex = new THREE.CanvasTexture(notesCanvas);
notesTex.colorSpace = THREE.SRGBColorSpace;
const notesPlane = new THREE.Mesh(
  new THREE.PlaneGeometry(7.6, 7.6),
  new THREE.MeshBasicMaterial({ map: notesTex, transparent: true })
);
act4Group.add(notesPlane);

// V2 FIX: Wider, cleaner perspective-matched dashed rings strictly contained above the Dock!
function createDashed3DRing(rx, ry, colorHex, segments = 24) {
  const g = new THREE.Group();
  const mat = new THREE.MeshBasicMaterial({ color: colorHex, side: THREE.DoubleSide });
  for (let i = 0; i < segments; i++) {
    const a0 = (i / segments) * Math.PI * 2;
    const a1 = a0 + (Math.PI * 2 / segments) * 0.56;
    const pts = [];
    for (let s = 0; s <= 4; s++) {
      const a = a0 + (a1 - a0) * (s / 4);
      pts.push(new THREE.Vector3(Math.cos(a) * rx, Math.sin(a) * ry, 0));
    }
    const curve = new THREE.CatmullRomCurve3(pts);
    const tube = new THREE.TubeGeometry(curve, 6, 0.044, 6, false);
    g.add(new THREE.Mesh(tube, mat));
  }
  return g;
}
const ringYellow = createDashed3DRing(2.15, 0.78, 0xD8C228, 24);
ringYellow.position.set(1.05, -0.45, 0.35);
ringYellow.rotation.set(0.32, 0.14, 0.22);
act4Group.add(ringYellow);

const ringMagenta = createDashed3DRing(2.35, 0.86, 0xDF28C2, 26);
ringMagenta.position.set(1.05, -0.50, 0.42);
ringMagenta.rotation.set(-0.30, -0.14, -0.26);
act4Group.add(ringMagenta);

// Refined macOS Dock (smaller & raised comfortably inside bottom safe margin — ZERO clipping!)
const dockTex = new THREE.CanvasTexture(createMacDockCanvas());
dockTex.colorSpace = THREE.SRGBColorSpace;
const dockPlane = new THREE.Mesh(
  new THREE.PlaneGeometry(5.55, 0.70),
  new THREE.MeshBasicMaterial({ map: dockTex, transparent: true })
);
dockPlane.position.set(0, -3.12, 1.35);
stageScene.add(dockPlane);

// --- ACT V GROUP: PUNK POSTER + SEMI-TRANSPARENT BLUE CRT (SO "F*CKING NECK" GLOWS RIGHT THROUGH!) ---
const act5Group = new THREE.Group();
stageScene.add(act5Group);

const posterCanvas = document.createElement('canvas');
posterCanvas.width = 1024; posterCanvas.height = 1024;
const pctx = posterCanvas.getContext('2d');
const posterTex = new THREE.CanvasTexture(posterCanvas);
posterTex.colorSpace = THREE.SRGBColorSpace;
const posterPlane = new THREE.Mesh(
  new THREE.PlaneGeometry(7.7, 7.7),
  new THREE.MeshBasicMaterial({ map: posterTex })
);
act5Group.add(posterPlane);

// Semi-transparent blue CRT base + additive luminous cyan screen pass so "F*CKING" & yellow "NECK" shine through Denji's chest!
const crtReachMat = createCRTGlitchMaterial(reachTex, false);
const crtReachPlane = new THREE.Mesh(new THREE.PlaneGeometry(5.85, 5.85), crtReachMat);
crtReachPlane.position.set(0.42, -0.62, 0.18);
act5Group.add(crtReachPlane);

const crtReachGlowMat = createCRTGlitchMaterial(reachTex, true);
const crtReachGlowPlane = new THREE.Mesh(new THREE.PlaneGeometry(5.85, 5.85), crtReachGlowMat);
crtReachGlowPlane.position.set(0.42, -0.62, 0.22);
act5Group.add(crtReachGlowPlane);

const cyanSquares = [];
const sqSpecs = [
  [2.10, 1.80, 1.15, 0.78, 0.42],
  [0.35, -0.35, 0.90, -0.18, 0.30],
  [-1.25, 1.30, 0.72, 0.32, 0.24],
];
for (const [sx, sy, sz, rot, op] of sqSpecs) {
  const m = new THREE.Mesh(
    new THREE.PlaneGeometry(sz, sz),
    new THREE.MeshBasicMaterial({ color: 0x90ECFF, transparent: true, opacity: op, blending: THREE.AdditiveBlending, depthWrite: false })
  );
  m.position.set(sx, sy, 0.45);
  m.rotation.z = rot;
  act5Group.add(m);
  cyanSquares.push(m);
}

// V4 FIX FOR 5.80s SHATTER/CLUSTER: KINETIC MOTION-BLURRED 5-CARD ANIME BURST WITH VARIED CROPS & RADIAL STREAKS OVER GIANT BOLD "UP"!
const burstBgCanvas = document.createElement('canvas');
burstBgCanvas.width = 1024; burstBgCanvas.height = 1024;
{
  const bctx = burstBgCanvas.getContext('2d');
  bctx.fillStyle = '#0B0B0D';
  bctx.fillRect(0, 0, 1024, 1024);
  // Subtle explosive radial speed-streak glow behind the burst cards
  const rg = bctx.createRadialGradient(512, 512, 60, 512, 512, 540);
  rg.addColorStop(0, 'rgba(205, 220, 238, 0.22)');
  rg.addColorStop(1, 'rgba(11, 11, 13, 0.0)');
  bctx.fillStyle = rg;
  bctx.fillRect(0, 0, 1024, 1024);
  // Giant bold white/grey background typography ("UP") with slight radial kinetic blur
  bctx.save();
  bctx.filter = 'blur(2.5px)';
  bctx.fillStyle = '#E4E8EE';
  bctx.font = '900 475px Impact, "Arial Black", sans-serif';
  bctx.textAlign = 'center';
  bctx.textBaseline = 'middle';
  bctx.fillText('UP', 512, 490);
  bctx.restore();
}
const burstBgTex = new THREE.CanvasTexture(burstBgCanvas);
burstBgTex.colorSpace = THREE.SRGBColorSpace;

const shardGroup = new THREE.Group();
stageScene.add(shardGroup);

const burstBackPlane = new THREE.Mesh(
  new THREE.PlaneGeometry(7.8, 7.8),
  new THREE.MeshBasicMaterial({ map: burstBgTex })
);
burstBackPlane.position.set(0, 0, -0.5);
shardGroup.add(burstBackPlane);

// Build 5 dynamic motion-blurred anime burst cards with thin distressed edges + real kinetic streak double-exposure!
function makeFramedAnimeCard(imgSrc, cropX, cropY, cropW, cropH, opts = {}) {
  const { blur = 0, streakX = 0, streakY = 0, tint = null, border = 6, darkBg = '#14161A' } = opts;
  const c = document.createElement('canvas');
  c.width = 512; c.height = 512;
  const ctx = c.getContext('2d');
  ctx.fillStyle = border > 0 ? '#E8E9EC' : darkBg;
  ctx.fillRect(0, 0, 512, 512);
  ctx.save();
  ctx.beginPath();
  ctx.rect(border, border, 512 - border * 2, 512 - border * 2);
  ctx.clip();
  ctx.fillStyle = darkBg;
  ctx.fillRect(border, border, 512 - border * 2, 512 - border * 2);

  if (blur > 0) ctx.filter = `blur(${blur}px)`;
  ctx.drawImage(imgSrc, cropX, cropY, cropW, cropH, border, border, 512 - border * 2, 512 - border * 2);
  // Kinetic directional smear pass for genuine AE radial/directional blur feel!
  if (streakX !== 0 || streakY !== 0) {
    ctx.globalAlpha = 0.36;
    ctx.drawImage(imgSrc, cropX, cropY, cropW, cropH, border + streakX, border + streakY, 512 - border * 2, 512 - border * 2);
    ctx.globalAlpha = 0.22;
    ctx.drawImage(imgSrc, cropX, cropY, cropW, cropH, border - streakX * 0.7, border - streakY * 0.7, 512 - border * 2, 512 - border * 2);
    ctx.globalAlpha = 1.0;
  }
  if (tint) {
    ctx.filter = 'none';
    ctx.fillStyle = tint;
    ctx.fillRect(border, border, 512 - border * 2, 512 - border * 2);
  }
  ctx.restore();
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

const burstCardSpecs = [
  { tex: makeFramedAnimeCard(skyImg, 120, 10, 740, 740,          { blur: 4.5, streakX: -18, streakY: 14, tint: 'rgba(130,190,235,0.16)', border: 5 }), w: 3.45, h: 3.45, x: -1.42, y:  0.98, z: 0.15, rz: -0.28 },
  { tex: makeFramedAnimeCard(darkImg, 80, 20, 860, 840,          { blur: 4.0, streakX:  18, streakY: 12, tint: 'rgba(30,45,68,0.20)',    border: 5 }), w: 3.25, h: 3.25, x:  1.48, y:  0.88, z: 0.25, rz:  0.24 },
  { tex: makeFramedAnimeCard(grinImg, 130, 30, 760, 760,         { blur: 4.2, streakX: -16, streakY: -14, tint: 'rgba(85,175,230,0.22)', border: 4, darkBg: '#161B24' }), w: 3.35, h: 3.35, x: -1.32, y: -1.08, z: 0.35, rz:  0.20 },
  { tex: makeFramedAnimeCard(reachDarkCanvas, 50, 15, 920, 880,  { blur: 3.8, streakX:  16, streakY: -14, tint: 'rgba(65,165,245,0.18)', border: 5 }), w: 3.35, h: 3.35, x:  1.40, y: -0.98, z: 0.45, rz: -0.22 },
  { tex: makeFramedAnimeCard(skyImg, 35, 0, 950, 910,            { blur: 1.2, streakX:   7, streakY:  -5, border: 8 }),                                 w: 4.05, h: 4.05, x:  0.00, y:  0.02, z: 0.65, rz: -0.09 }, // Hero center Denji with subtle speed-zoom!
];
const shards = [];
for (const sp of burstCardSpecs) {
  const m = new THREE.Mesh(
    new THREE.PlaneGeometry(sp.w, sp.h),
    new THREE.MeshBasicMaterial({ map: sp.tex, side: THREE.DoubleSide })
  );
  m.userData = sp;
  shardGroup.add(m);
  shards.push(m);
}

// =============================================================================
// SCENE B — PHOTOREAL 3D PBR TEAL CUTTING MAT DESK + LAPTOP CORNER + GLOSSY PRINTS (ACT VI)
// =============================================================================
const deskScene = new THREE.Scene();
deskScene.background = new THREE.Color(0x0A0E10);
const deskCam = new THREE.PerspectiveCamera(35, 1.0, 0.1, 100);

// Moody dark studio desk lighting (NOT bright flat CGI!)
deskScene.add(new THREE.AmbientLight(0x6E8E92, 0.48));

const keyLight = new THREE.DirectionalLight(0xDCEEFF, 1.45);
keyLight.position.set(-5.0, 8.5, 4.0);
keyLight.castShadow = true;
keyLight.shadow.mapSize.set(2048, 2048);
keyLight.shadow.camera.near = 1;
keyLight.shadow.camera.far = 30;
keyLight.shadow.camera.left = -8;
keyLight.shadow.camera.right = 8;
keyLight.shadow.camera.top = 8;
keyLight.shadow.camera.bottom = -8;
keyLight.shadow.bias = -0.0005;
deskScene.add(keyLight);

// Focused cool studio softbox specular light sweeping diagonally across glossy laminated prints
const sweepLight = new THREE.PointLight(0xB8E8FF, 6.2, 14, 1.8);
sweepLight.position.set(0, 2.8, 0.5);
deskScene.add(sweepLight);

const rimLight = new THREE.DirectionalLight(0x68B8D0, 0.55);
rimLight.position.set(6.0, 4.5, -5.0);
deskScene.add(rimLight);

// Dark walnut/charcoal studio wooden tabletop underneath the cutting mat!
const woodDesk = new THREE.Mesh(
  new THREE.PlaneGeometry(28, 28),
  new THREE.MeshStandardMaterial({ color: 0x161414, roughness: 0.85, metalness: 0.08 })
);
woodDesk.rotation.x = -Math.PI / 2;
woodDesk.position.y = -0.04;
woodDesk.receiveShadow = true;
deskScene.add(woodDesk);

// Moody dark charcoal-teal 3D self-healing cutting mat (#153738)
const matTex = new THREE.CanvasTexture(createCuttingMatCanvas());
matTex.colorSpace = THREE.SRGBColorSpace;
matTex.anisotropy = renderer.capabilities.getMaxAnisotropy();
const cuttingMat = new THREE.Mesh(
  new THREE.BoxGeometry(11.6, 0.04, 10.6),
  new THREE.MeshStandardMaterial({ map: matTex, roughness: 0.78, metalness: 0.04 })
);
cuttingMat.position.set(0.35, -0.02, 0.55);
cuttingMat.receiveShadow = true;
deskScene.add(cuttingMat);

// Top-Left Real 3D Laptop / Keyboard Edge resting on the dark wood desk! (Matches 7.80s Original!)
{
  const laptop = new THREE.Group();
  const aluMat = new THREE.MeshStandardMaterial({ color: 0x2A2D32, roughness: 0.35, metalness: 0.72 });
  const keyMat = new THREE.MeshStandardMaterial({ color: 0x0E1014, roughness: 0.55, metalness: 0.15 });
  const base = new THREE.Mesh(new THREE.BoxGeometry(4.8, 0.14, 3.4), aluMat);
  base.castShadow = true; base.receiveShadow = true;
  laptop.add(base);
  // Rows of crisp laptop keys
  for (let r = 0; r < 5; r++) {
    for (let c = 0; c < 11; c++) {
      const k = new THREE.Mesh(new THREE.BoxGeometry(0.32, 0.03, 0.30), keyMat);
      k.position.set(-1.9 + c * 0.38, 0.08, -0.9 + r * 0.36);
      laptop.add(k);
    }
  }
  laptop.position.set(-5.15, 0.06, -3.55);
  laptop.rotation.y = 0.28;
  deskScene.add(laptop);
}

// Bake crisp high-contrast printed "F*CKING NECK" poster onto Card #1!
const printedPosterCanvas = document.createElement('canvas');
printedPosterCanvas.width = 1024; printedPosterCanvas.height = 1024;
drawPunkPosterBase(printedPosterCanvas.getContext('2d'), 1024, 1024, {
  showNeck: true,
  cardSkyImg: skyImg,
  cardDarkImg: darkImg,
  bloom: 0.45,
  posterPrint: true,
  reachCutoutImg: reachImg,
});
const printedPosterTex = new THREE.CanvasTexture(printedPosterCanvas);
printedPosterTex.colorSpace = THREE.SRGBColorSpace;
printedPosterTex.anisotropy = renderer.capabilities.getMaxAnisotropy();

function createPrintedCard3D(tex, w, h) {
  const grp = new THREE.Group();
  const topMat = new THREE.MeshPhysicalMaterial({
    map: tex,
    roughness: 0.14,
    metalness: 0.04,
    clearcoat: 1.0,
    clearcoatRoughness: 0.07,
    reflectivity: 0.96,
  });
  const edgeMat = new THREE.MeshStandardMaterial({ color: 0xD8D8D4, roughness: 0.65 });
  const cardBody = new THREE.Mesh(
    new THREE.BoxGeometry(w, 0.030, h),
    [edgeMat, edgeMat, topMat, edgeMat, edgeMat, edgeMat]
  );
  cardBody.castShadow = true;
  cardBody.receiveShadow = true;
  grp.add(cardBody);
  return grp;
}

// Card 1 (Top-Left): Printed dark high-contrast "F*CKING NECK" Poster!
const deskCardPoster = createPrintedCard3D(printedPosterTex, 3.55, 3.55);
deskCardPoster.position.set(-2.15, 0.02, -1.65);
deskCardPoster.rotation.y = 0.24;
deskScene.add(deskCardPoster);

// Card 2 (Top-Right): Glossy Dark-Room REACHING Hands Portrait (matches Original's reaching hands on dark bg!)
const deskCardDark = createPrintedCard3D(reachDarkTex, 3.45, 2.75);
deskCardDark.position.set(1.55, 0.055, -0.88);
deskCardDark.rotation.y = -0.15;
deskScene.add(deskCardDark);

// Card 3 (Bottom-Right Hero): Large Glossy Leaning Sky Portrait with diagonal specular reflection sweep!
const deskCardHero = createPrintedCard3D(skyTex, 3.95, 2.95);
deskCardHero.position.set(0.35, 0.095, 1.38);
deskCardHero.rotation.y = 0.18;
deskScene.add(deskCardHero);

// Controlled diagonal glossy studio softbox reflection streak strictly over the hero prints (NO blown-out bottom-right corner!)
const glareCanvas = document.createElement('canvas');
glareCanvas.width = 512; glareCanvas.height = 512;
{
  const gctx = glareCanvas.getContext('2d');
  const grd = gctx.createLinearGradient(0, 0, 512, 512);
  grd.addColorStop(0.0, 'rgba(180,235,255,0)');
  grd.addColorStop(0.41, 'rgba(190,238,255,0)');
  grd.addColorStop(0.50, 'rgba(210,244,255,0.34)');
  grd.addColorStop(0.59, 'rgba(190,238,255,0)');
  grd.addColorStop(1.0, 'rgba(180,235,255,0)');
  gctx.fillStyle = grd;
  gctx.fillRect(0, 0, 512, 512);
}
const glareTex = new THREE.CanvasTexture(glareCanvas);
const glarePlane = new THREE.Mesh(
  new THREE.PlaneGeometry(3.85, 2.85),
  new THREE.MeshBasicMaterial({ map: glareTex, transparent: true, opacity: 0.72, blending: THREE.AdditiveBlending, depthWrite: false })
);
glarePlane.rotation.x = -Math.PI / 2;
glarePlane.rotation.z = 0.18;
glarePlane.position.set(0.35, 0.118, 1.38);
deskScene.add(glarePlane);

// 2 Detailed Matte-Black Studio Markers (barrel + stepped cap + silver ring + clip)
function createStudioMarker() {
  const m = new THREE.Group();
  const bodyMat = new THREE.MeshStandardMaterial({ color: 0x141518, roughness: 0.36, metalness: 0.22 });
  const capMat  = new THREE.MeshStandardMaterial({ color: 0x0B0C0F, roughness: 0.20, metalness: 0.32 });
  const ringMat = new THREE.MeshStandardMaterial({ color: 0x626874, roughness: 0.30, metalness: 0.75 });

  const barrel = new THREE.Mesh(new THREE.CylinderGeometry(0.17, 0.18, 3.1, 24), bodyMat);
  barrel.castShadow = true; barrel.receiveShadow = true;
  m.add(barrel);
  const cap = new THREE.Mesh(new THREE.CylinderGeometry(0.195, 0.195, 1.05, 24), capMat);
  cap.position.y = 1.22; cap.castShadow = true;
  m.add(cap);
  const ring = new THREE.Mesh(new THREE.CylinderGeometry(0.198, 0.198, 0.09, 24), ringMat);
  ring.position.y = 0.68;
  m.add(ring);
  const clip = new THREE.Mesh(new THREE.BoxGeometry(0.05, 0.82, 0.09), capMat);
  clip.position.set(0.21, 1.12, 0);
  m.add(clip);
  m.rotation.z = Math.PI / 2;
  return m;
}
const marker1 = createStudioMarker();
marker1.position.set(-2.55, 0.19, 2.38);
marker1.rotation.y = 0.52;
deskScene.add(marker1);

const marker2 = createStudioMarker();
marker2.position.set(-3.08, 0.19, 1.88);
marker2.rotation.y = 0.62;
deskScene.add(marker2);

// =============================================================================
// ACT III TITLE CANVAS: V4 LARGER BOLD "DENJI" (+18%) + 100% UNOCCLUDED FOREGROUND "CHAINSAW MAN"!
// =============================================================================
function drawDenjiTitleCanvas(t, flashBoost) {
  a3ctx.fillStyle = '#181719';
  a3ctx.fillRect(0, 0, 1024, 1024);

  // Progressive reveal: at 2.25s shows "DE", then snaps to bold full-width "DENJI" by 2.38s!
  const word = (t < 2.38) ? 'DE   ' : 'DENJI';
  a3ctx.save();
  a3ctx.translate(512, 320);
  a3ctx.scale(1.04, 1.90);
  a3ctx.fillStyle = flashBoost > 0.35 ? '#E26842' : '#CE5B3B';
  a3ctx.font = '900 296px Impact, "Arial Black", sans-serif';
  a3ctx.textAlign = 'center';
  a3ctx.textBaseline = 'middle';
  a3ctx.fillText(word, 0, 0);
  a3ctx.restore();
}

// Subtle global cinema vignette + organic optical film grain pass
function applySubtleVignetteAndGrain(strength = 0.32) {
  const vig = octx.createRadialGradient(W * 0.5, H * 0.5, W * 0.28, W * 0.5, H * 0.5, W * 0.74);
  vig.addColorStop(0, 'rgba(0,0,0,0)');
  vig.addColorStop(1, `rgba(8, 8, 12, ${strength})`);
  octx.fillStyle = vig;
  octx.fillRect(0, 0, W, H);
}

function clamp01(v) { return Math.max(0, Math.min(1, v)); }
function easeOutCubic(x) { const u = clamp01(x); return 1 - Math.pow(1 - u, 3); }
function lerp(a, b, t) { return a + (b - a) * t; }

// =============================================================================
// MASTER DETERMINISTIC FRAME RENDERER (`renderAtTime(t)`)
// =============================================================================
window.renderAtTime = function renderAtTime(t) {
  octx.clearRect(0, 0, W, H);
  act3Group.visible = false;
  act4Group.visible = false;
  act5Group.visible = false;
  shardGroup.visible = false;
  dockPlane.visible = false;
  wallMesh.visible = false;
  solidBgMesh.visible = false;

  let activeScene = null;
  let activeCam = stageCam;

  // ---------------------------------------------------------------------------
  // ACT I (0.000s - 1.250s): Charcoal #171718 + 1.45x Larger Italic Typewriter
  // ---------------------------------------------------------------------------
  if (t < 1.25) {
    octx.fillStyle = '#171718';
    octx.fillRect(0, 0, W, H);

    let txt = '';
    let rot = 0;
    if (t < 0.30) {
      // At 0.25s cleanly shows "trying smt ne" (exact match to 13.mp4!)
      const s = 'trying smt new';
      const n = Math.max(4, Math.min(s.length, Math.floor(4 + (t / 0.28) * (s.length - 3))));
      txt = s.slice(0, n);
      rot = lerp(-0.28, 0.0, easeOutCubic(t / 0.22));
    } else if (t < 0.48) {
      txt = 'trying smt new';
    } else if (t < 0.68) {
      const s = 'trying smt new';
      const del = Math.floor(((t - 0.48) / 0.20) * s.length);
      txt = s.slice(0, Math.max(0, s.length - del));
    } else {
      txt = 'Enjoy!';
    }
    octx.save();
    octx.translate(W * 0.5, H * 0.5);
    octx.rotate(rot);
    octx.fillStyle = '#ECECEE';
    octx.font = 'italic 500 46px "Segoe UI", Arial, sans-serif';
    octx.textAlign = 'center';
    octx.textBaseline = 'middle';
    octx.fillText(txt, 0, 0);
    octx.restore();
  }

  // ---------------------------------------------------------------------------
  // ACT II (1.250s - 2.200s): PURE #FFFFFF WHITE FLASH + 4 DISTINCT CARDS + TALL CONDENSED "UP" (ZERO BLANK GREY BOXES!)
  // ---------------------------------------------------------------------------
  else if (t < 2.20) {
    const lt = t - 1.25;
    octx.fillStyle = '#FFFFFF';
    octx.fillRect(0, 0, W, H);

    const tighten = Math.sin(lt * Math.PI) * 12;

    // 4 Visually Distinct Scene Crops (ZERO blank grey placeholders, ZERO recycled identical cards!)
    const cards = [
      // [1] Bottom-left: warm amber motion-blurred close-up crop
      { img: grinImg,  sx: 180, sy: 60, sw: 640, sh: 720, x: 0.205 * W + tighten * 0.5, y: 0.77 * H, w: 158, h: 255, blur: 8, tint: 'rgba(220,160,95,0.28)', bg: '#2C2622', delay: 0.00 },
      // [2] Mid-left: TINY crisp dark-room thumbnail (50% size matching 13.mp4!)
      { img: darkImg,  sx: 180, sy: 40, sw: 660, sh: 760, x: 0.355 * W + tighten * 0.3, y: 0.53 * H, w: 62,  h: 108, blur: 0, tint: null, bg: '#121318', delay: 0.04 },
      // [3] Mid-right: medium crisp dark-doorway reaching portrait
      { img: reachDarkCanvas, sx: 80, sy: 30, sw: 860, sh: 940, x: 0.650 * W - tighten * 0.3, y: 0.44 * H, w: 108, h: 185, blur: 0, tint: null, bg: '#0E1014', delay: 0.07 },
      // [4] Top-right: crisp blue-sky leaning portrait
      { img: skyImg,   sx: 100, sy: 20, sw: 820, sh: 960, x: 0.845 * W - tighten * 0.5, y: 0.16 * H, w: 136, h: 242, blur: 0, tint: null, bg: '#CBE4F5', delay: 0.10 },
    ];
    for (const cd of cards) {
      const cp = easeOutCubic((lt - cd.delay) / 0.18);
      if (cp <= 0.01) continue;
      octx.save();
      const dy = lerp(65, 0, cp) + Math.sin(lt * 4.5 + cd.x) * 3;
      octx.translate(cd.x, cd.y + dy);
      octx.fillStyle = cd.bg;
      octx.fillRect(-cd.w / 2, -cd.h / 2, cd.w, cd.h);
      if (cd.blur > 0) octx.filter = `blur(${cd.blur}px)`;
      octx.drawImage(cd.img, cd.sx, cd.sy, cd.sw, cd.sh, -cd.w / 2, -cd.h / 2, cd.w, cd.h);
      if (cd.tint) {
        octx.filter = 'none';
        octx.fillStyle = cd.tint;
        octx.fillRect(-cd.w / 2, -cd.h / 2, cd.w, cd.h);
      }
      octx.restore();
    }

    // Center-left tall condensed terracotta-orange "UP" (#D95338)
    if (lt >= 0.08) {
      const upE = easeOutCubic((lt - 0.08) / 0.16);
      octx.save();
      octx.translate(0.49 * W, 0.525 * H);
      octx.scale(lerp(0.65, 0.90, upE), lerp(0.85, 1.24, upE));
      octx.shadowColor = 'rgba(0, 0, 0, 0.16)';
      octx.shadowBlur = 14;
      octx.shadowOffsetX = 6;
      octx.shadowOffsetY = 8;
      octx.fillStyle = '#D95338';
      octx.font = '900 116px Impact, "Arial Black", sans-serif';
      octx.textAlign = 'center';
      octx.textBaseline = 'middle';
      octx.fillText('UP', 0, 0);
      octx.restore();

      octx.save();
      octx.fillStyle = '#C94A32';
      octx.font = '600 17px "Segoe UI", Arial, sans-serif';
      octx.textAlign = 'left';
      octx.fillText('Inspired by zenkai', 0.565 * W, 0.578 * H);
      octx.restore();
    }
  }

  // ---------------------------------------------------------------------------
  // ACT III (2.200s - 4.200s): Wide "DENJI" + UV-Displaced Blue CRT + 3D macOS Preview + Detailed Cemetery!
  // ---------------------------------------------------------------------------
  else if (t < 4.20) {
    activeScene = stageScene;
    act3Group.visible = true;
    const inCemetery = (t >= 3.70);
    const inMacWindow = (t >= 3.12);

    wallMesh.visible = inMacWindow;
    solidBgMesh.visible = !inMacWindow;
    solidBgMat.color.setHex(0x181719);
    previewChromePlane.visible = inMacWindow;
    dockPlane.visible = inMacWindow;

    if (!inCemetery) {
      const glitchPeak = (t >= 2.40 && t <= 2.66) ? 0.88
        : (t >= 3.12 && t <= 3.70) ? 0.72
        : (t >= 2.90 && t <= 3.12) ? 0.34
        : 0.12;
      const showChainsaw = (t >= 2.90);
      drawDenjiTitleCanvas(t, glitchPeak);
      act3BgTex.needsUpdate = true;

      // V4 FIX: Shift Denji slightly left (-0.74) & render "CHAINSAW MAN" on z=0.20 foreground plane -> 0% elbow occlusion!
      crtGrinPlane.position.set(-0.74, -0.58, 0.14);
      crtGrinPlane.visible = true;
      chainsawLabelPlane.visible = showChainsaw;
      crtGrinMat.uniforms.uTime.value = t;
      crtGrinMat.uniforms.uGlitchAmt.value = glitchPeak;
      crtGrinMat.uniforms.uBloom.value = 0.22 + glitchPeak * 0.35;
      crtGrinMat.uniforms.uOpacity.value = 0.96;
    } else {
      drawCemeteryScene(a3ctx, 1024, 1024, t - 3.70);
      act3BgTex.needsUpdate = true;
      crtGrinPlane.visible = false;
      chainsawLabelPlane.visible = false;
    }

    if (!inMacWindow) {
      const punch = (t >= 2.70) ? 1.04 : (t >= 2.44 ? 0.94 : 1.00);
      act3Group.position.set(0, 0, 0);
      act3Group.rotation.set(0, 0, 0);
      act3Group.scale.setScalar(punch);
      stageCam.position.set(0, 0, 9.6);
      stageCam.rotation.set(0, 0, 0);
    } else {
      const pull = easeOutCubic((t - 3.12) / 0.22);
      const sc = inCemetery ? lerp(0.95, 1.02, (t - 3.70) / 0.50) : lerp(1.06, 0.88, pull);
      const tiltZ = inCemetery ? lerp(-0.025, 0.035, (t - 3.70) / 0.50) : Math.sin((t - 3.12) * 5.5) * 0.042;
      const tiltY = inCemetery ? 0.05 : -0.05;
      act3Group.position.set(0, 0.18, 0);
      act3Group.rotation.set(0.04, tiltY, tiltZ);
      act3Group.scale.setScalar(sc);
      stageCam.position.set(0, 0, 10.0);
      stageCam.rotation.set(0, 0, 0);
      dockPlane.position.set(0, -3.12, 1.35);
      dockPlane.rotation.set(0, 0, tiltZ * 0.2);
      applySubtleVignetteAndGrain(0.36);
    }
  }

  // ---------------------------------------------------------------------------
  // ACT IV (4.200s - 5.625s): V3 CLEAN MACOS NOTES CHROME (100% VISIBLE TOOLBAR + YELLOW SIDEBAR + ZERO CLIPPING ON "Smoking puffing gas ⚠️"!)
  // ---------------------------------------------------------------------------
  else if (t < 5.625) {
    activeScene = stageScene;
    const lt = t - 4.20;
    wallMesh.visible = true;
    dockPlane.visible = true;
    act4Group.visible = true;

    // Cemetery window stays cleanly visible peeking in top ~15% strip at 4.50s (lt=0.30s) as Notes slides up!
    if (lt < 0.62) {
      act3Group.visible = true;
      crtGrinPlane.visible = false;
      chainsawLabelPlane.visible = false;
      previewChromePlane.visible = true;
      drawCemeteryScene(a3ctx, 1024, 1024, 0.50 + lt);
      act3BgTex.needsUpdate = true;
      act3Group.position.set(0, 2.25 + lt * 2.25, -1.0);
      act3Group.rotation.set(0.04, 0.03, 0.02);
      act3Group.scale.setScalar(0.95);
    }

    drawMacNotesWindow(nctx, 1024, 1024, lt);
    notesTex.needsUpdate = true;

    // V4 FIX: Preserve 4.50s (lt=0.30, full toolbar + yellow sidebar + cemetery top strip) AND 5.35s (lt=1.15, giant UP + rings),
    // while pushing 4.85s (lt=0.65) into a tight unclipped zoom centered on "Smoking puffing gas ⚠️"!
    const slideUp = easeOutCubic(lt / 0.32);
    const zoomIn = easeOutCubic((lt - 0.33) / 0.32);
    const panForUP = easeOutCubic((lt - 0.80) / 0.34);

    const sc = lerp(0.96, 1.32, zoomIn) - panForUP * 0.28;
    const posX = lerp(0.00, -0.34, zoomIn) + panForUP * 0.14;
    const posY = lerp(-1.55, -0.22, slideUp) + lerp(0, -0.96, zoomIn) + panForUP * 1.36;
    const tiltZ = lerp(-0.015, -0.026, zoomIn) + panForUP * 0.040;

    act4Group.position.set(posX, posY, 0.25);
    act4Group.rotation.set(0.03, -0.02 + panForUP * 0.05, tiltZ);
    act4Group.scale.setScalar(sc);

    const ringVis = clamp01((lt - 0.84) / 0.20);
    ringYellow.visible = ringVis > 0.02;
    ringMagenta.visible = ringVis > 0.02;
    ringYellow.scale.setScalar(ringVis);
    ringMagenta.scale.setScalar(ringVis);
    ringYellow.rotation.z = 0.22 + lt * 1.3;
    ringMagenta.rotation.z = -0.26 - lt * 1.15;

    stageCam.position.set(0, 0, 10.0);
    stageCam.rotation.set(0, 0, 0);
    dockPlane.position.set(0, -3.14, 1.55);
    dockPlane.rotation.set(0, 0, tiltZ * 0.2);
    applySubtleVignetteAndGrain(0.28);
  }

  // ---------------------------------------------------------------------------
  // ACT V (5.625s - 7.500s): V3 TIGHT OVERLAPPING 5-CARD DENJI CLUSTER (5.80s) -> PUNK POSTER (6.10-7.50s)!
  // ---------------------------------------------------------------------------
  else if (t < 7.50) {
    activeScene = stageScene;
    solidBgMesh.visible = true;
    const lt = t - 5.625;

    if (t < 6.08) {
      solidBgMat.color.setHex(0x0B0B0D);
      shardGroup.visible = true;
      const p = clamp01(lt / 0.45);
      const pop = easeOutCubic(p);
      burstBackPlane.scale.setScalar(lerp(0.85, 1.08, pop));
      shards.forEach((m, i) => {
        const sp = m.userData;
        const spread = lerp(0.55, 1.08, pop);
        m.position.set(sp.x * spread, sp.y * spread, sp.z + pop * 0.35);
        m.rotation.set(0, 0, sp.rz + (i % 2 === 0 ? 0.08 : -0.08) * pop);
        m.scale.setScalar(lerp(0.75, 1.02, pop));
      });
      if (t >= 5.92) {
        act5Group.visible = true;
        posterPlane.visible = false;
        crtReachPlane.visible = true;
        crtReachGlowPlane.visible = true;
        crtReachMat.uniforms.uTime.value = t;
        crtReachMat.uniforms.uGlitchAmt.value = 0.45;
        crtReachMat.uniforms.uBloom.value = 0.35;
        crtReachMat.uniforms.uOpacity.value = 0.72;
        crtReachGlowMat.uniforms.uTime.value = t;
        crtReachGlowMat.uniforms.uGlitchAmt.value = 0.45;
        crtReachGlowMat.uniforms.uBloom.value = 0.45;
        crtReachGlowMat.uniforms.uOpacity.value = 0.38;
        cyanSquares.forEach(s => s.visible = false);
      }
      stageCam.position.set(0, 0, 9.8);
      stageCam.rotation.set(0, 0, 0);
    } else {
      // V2 FIX: Eliminated the 6.50s pitch-black silhouette bug! By 6.50s the full dark #121316 poster + blue CRT Denji + "F*CKING" + octagon + glowing top-right card are 100% live!
      const showNeck = (t >= 6.62);
      const peakBloom = (t >= 6.85 && t <= 7.25) ? 0.78 : (showNeck ? 0.48 : 0.26);

      solidBgMat.color.setHex(0x121316);
      act5Group.visible = true;
      posterPlane.visible = true;
      crtReachPlane.visible = true;
      crtReachGlowPlane.visible = true;

      drawPunkPosterBase(pctx, 1024, 1024, {
        showNeck,
        cardSkyImg: skyImg,
        cardDarkImg: darkImg,
        bloom: peakBloom,
        posterPrint: false,
      });
      posterTex.needsUpdate = true;

      // V5 QC FIX: Balanced translucent scanline CRT (0.44) + controlled cyan screen glow (0.22) so bright yellow "NECK" stays 100% razor-legible with ZERO whiteout!
      const gAmt = (t < 6.45) ? 0.28 : 0.08;
      crtReachMat.uniforms.uTime.value = t;
      crtReachMat.uniforms.uGlitchAmt.value = gAmt;
      crtReachMat.uniforms.uBloom.value = peakBloom * 0.30;
      crtReachMat.uniforms.uOpacity.value = 0.44;

      crtReachGlowMat.uniforms.uTime.value = t;
      crtReachGlowMat.uniforms.uGlitchAmt.value = gAmt;
      crtReachGlowMat.uniforms.uBloom.value = peakBloom * 0.40;
      crtReachGlowMat.uniforms.uOpacity.value = 0.22;

      const shakeX = Math.sin(t * 36.0) * 0.035;
      const shakeY = Math.cos(t * 31.0) * 0.035;
      const sc = showNeck ? lerp(1.05, 1.00, easeOutCubic((t - 6.62) / 0.25)) : 1.02;
      act5Group.position.set(shakeX, shakeY, 0);
      act5Group.scale.setScalar(sc);

      cyanSquares.forEach((sq, i) => {
        sq.visible = showNeck;
        sq.position.y += Math.sin(t * 5 + i) * 0.002;
      });
      stageCam.position.set(0, 0, 9.8);
      stageCam.rotation.set(0, 0, 0);
      applySubtleVignetteAndGrain(0.32);
    }
  }

  // ---------------------------------------------------------------------------
  // ACT VI PART A (7.500s - 9.040s): MOODY 3D PBR CUTTING MAT + LAPTOP CORNER + GLOSSY REFLECTION SWEEP!
  // ---------------------------------------------------------------------------
  else if (t < 9.04) {
    activeScene = deskScene;
    activeCam = deskCam;
    const lt = t - 7.50;
    const u = clamp01(lt / 1.54);
    const e = easeOutCubic(u);

    const camX = lerp(-0.85, 0.35, e);
    const camY = lerp(7.05, 4.85, e);
    const camZ = lerp(6.25, 4.45, e);
    deskCam.position.set(camX, camY, camZ);
    deskCam.lookAt(lerp(-0.55, 0.18, e), 0.05, lerp(-0.28, 0.55, e));
    deskCam.rotation.z += lerp(-0.22, -0.07, e);

    // Sweeping softbox reflection diagonally across the glossy hero card (zero blown-out corner!)
    sweepLight.position.set(lerp(-2.5, 2.2, u), 2.85, lerp(-1.2, 1.8, u));
    glareTex.offset.set(lerp(-0.42, 0.42, u), lerp(-0.42, 0.42, u));

    let sub = '';
    if (lt < 0.22) sub = '[What]';
    else if (lt < 0.46) sub = '[What the]';
    else if (lt < 0.72) sub = '[What the fuck]';
    else if (lt < 0.96) sub = '[What the fuck was]';
    else sub = '[What the fuck was that?]';

    applySubtleVignetteAndGrain(0.38);

    octx.save();
    octx.font = '600 26px "Segoe UI", Arial, sans-serif';
    octx.textAlign = 'center';
    octx.textBaseline = 'bottom';
    octx.lineWidth = 4;
    octx.strokeStyle = 'rgba(0, 0, 0, 0.80)';
    octx.strokeText(sub, W * 0.5, H - 28);
    octx.fillStyle = '#D2DAD8';
    octx.fillText(sub, W * 0.5, H - 28);
    octx.restore();
  }

  // ---------------------------------------------------------------------------
  // ACT VI PART B (9.040s - 9.875s): Charcoal #171718 Outro ("tyrqvfx" -> "rqvfx")
  // ---------------------------------------------------------------------------
  else {
    const lt = t - 9.04;
    octx.fillStyle = '#171718';
    octx.fillRect(0, 0, W, H);

    if (lt >= 0.12) {
      const trimU = clamp01((lt - 0.62) / 0.18);
      const word = 'tyrqvfx';
      octx.save();
      octx.font = '400 36px "Segoe UI", Arial, sans-serif';
      octx.textAlign = 'center';
      octx.textBaseline = 'middle';
      const tw = octx.measureText(word).width;
      const clipLeft = (W * 0.5 - tw * 0.5) + tw * trimU * 0.42;
      octx.beginPath();
      octx.rect(clipLeft, 0, W - clipLeft, H);
      octx.clip();
      octx.fillStyle = '#DCDCDC';
      octx.fillText(word, W * 0.5, H * 0.5);
      octx.restore();
    }
  }

  renderer.autoClear = true;
  if (activeScene) {
    renderer.render(activeScene, activeCam);
    renderer.autoClear = false;
  } else {
    renderer.clear();
    renderer.autoClear = false;
  }
  overlayTex.needsUpdate = true;
  renderer.render(orthoScene, orthoCam);
};

window.__APP_READY = true;
window.renderAtTime(0.0);
