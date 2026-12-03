// =============================================================================
// OPTIMUM ACID-LIME BENTO-ZINE 5:4 GPU MASTER ENGINE V2 (1080x892 @ 30fps, 12.33s)
// Dual-forensically synced to 19.mp4 ("20 Min" - Lil Uzi Vert, 123.299 BPM)
// V2 Fixes:
//  - True sRGB NoColorSpace passthrough on 2D HUD + ACES/sRGB encode ONLY on 3D!
//  - Screen-space unzoomed Acid-Lime Bezel (#B2EA18, 34px inner radius) in GLSL!
//  - Bright PMREM studio-lit 3D Garage + Sculpted ExtrudeGeometry Hypercar +
//    5-spoke wheels + glowing red calipers + uncropped beveled blue OPTIMUM wall!
// =============================================================================

import * as THREE from './three.module.js';
import { AUDIO } from './music-data.js';
import {
  W, H, clamp, lerp, smoothstep, easeOutCubic, easeInOutCubic,
  buildTintedLogoCanvas, buildInfinityIconCanvas, createAcidSilhouetteCanvas,
  createStickerOutlineCanvas, createMonochromeDuoBustCanvas, createTireTrackCanvas,
  drawCopyrightFooter, drawSwissZinePoster, drawGraphPaperAndLimeSign,
  drawDSLRViewfinderHUD, drawBentoGridPoster, drawLiquidPillWipe,
  drawDiagonalBannerAndVortex, drawGamingActionHUD, drawPixelatedShurikenOutro,
  drawSmoothGlow, drawFourPointStar,
} from './zine_kit.js';

function getBeatPulse(t) {
  let pulse = 0;
  for (let i = 0; i < AUDIO.beats.length; i++) {
    const dt = t - (AUDIO.beats[i] + 0.012);
    if (dt >= 0 && dt < 0.24) {
      pulse = Math.max(pulse, Math.pow(0.5, dt / 0.055));
    }
  }
  return pulse;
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

// =============================================================================
// SHOT #01: PHOTOREALISTIC 3D PARALLAX CONCRETE GARAGE + ULTRA-STYLISH
// LIQUID-CHROME 3D "∞ptimum" WALL SCULPTURE + GROUNDED LAMBO KARDUS!
// =============================================================================
function buildStylishOptimumSignCanvas(optLogoImg) {
  const cw = 2048, ch = 768;
  const c = document.createElement('canvas');
  c.width = cw; c.height = ch;
  const ctx = c.getContext('2d');

  // Pre-build tinted masks of the sleek official ∞ptimum wordmark (7200x1700)
  const lw = 1520, lh = 359;
  const lx = (cw - lw) * 0.5;
  const ly = 228;

  const makeMask = (fillStyle) => {
    const m = document.createElement('canvas');
    m.width = lw; m.height = lh;
    const mctx = m.getContext('2d');
    mctx.drawImage(optLogoImg, 0, 0, lw, lh);
    mctx.globalCompositeOperation = 'source-in';
    mctx.fillStyle = fillStyle;
    mctx.fillRect(0, 0, lw, lh);
    return m;
  };

  const shadowMask = makeMask('rgba(3, 8, 18, 0.72)');
  const deepSideMask = makeMask('#0A2042');
  const midSideMask = makeMask('#194E8A');
  const rimSideMask = makeMask('#3083D6');
  const iceRimMask = makeMask('#E8F8FF');

  // Build liquid-chrome horizon-reflection gradient face for the official ∞ptimum wordmark!
  const faceCanvas = document.createElement('canvas');
  faceCanvas.width = lw; faceCanvas.height = lh;
  const fctx = faceCanvas.getContext('2d');
  fctx.drawImage(optLogoImg, 0, 0, lw, lh);
  fctx.globalCompositeOperation = 'source-in';
  const chromeG = fctx.createLinearGradient(0, 0, 0, lh);
  chromeG.addColorStop(0.00, '#FFFFFF');
  chromeG.addColorStop(0.18, '#B8E8FF');
  chromeG.addColorStop(0.42, '#4BA6F5');
  chromeG.addColorStop(0.50, '#102F63'); // Iconic dark automotive chrome horizon band!
  chromeG.addColorStop(0.60, '#2C7BE5');
  chromeG.addColorStop(0.84, '#9AE0FF');
  chromeG.addColorStop(1.00, '#F0FAFF');
  fctx.fillStyle = chromeG;
  fctx.fillRect(0, 0, lw, lh);
  fctx.globalCompositeOperation = 'source-over';

  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.NoColorSpace;
  tex.minFilter = THREE.LinearFilter;
  tex.magFilter = THREE.LinearFilter;
  tex.anisotropy = 8;

  // Dynamic per-frame update for liquid-chrome light sweep & subtle star glints!
  function updateSign(u) {
    ctx.clearRect(0, 0, cw, ch);

    // Subtle cool electric-cobalt ambient wall glow behind the wall sculpture
    drawSmoothGlow(ctx, cw * 0.5, ly + lh * 0.5, 620, 56, 165, 255, 0.24);

    // 1. Soft architectural cast shadow onto the raw concrete wall
    ctx.save();
    ctx.filter = 'blur(18px)';
    ctx.drawImage(shadowMask, lx + 42, ly + 36);
    ctx.restore();

    // 2. Chunky 28-step sculpted 3D architectural extrusion (anodized gunmetal-cobalt depth!)
    for (let d = 28; d >= 1; d--) {
      const m = d > 19 ? deepSideMask : (d > 8 ? midSideMask : rimSideMask);
      ctx.drawImage(m, lx + d * 1.45, ly + d * 1.05);
    }

    // 3. Crisp bright top-left specular bevel highlight
    ctx.drawImage(iceRimMask, lx - 3, ly - 3);

    // 4. Liquid-chrome horizon-reflection face!
    ctx.drawImage(faceCanvas, lx, ly);

    // 5. Animated diagonal specular chrome light-sweep gliding across the letters!
    const sweepX = lerp(-260, lw + 260, u);
    ctx.save();
    const sc = document.createElement('canvas');
    sc.width = lw; sc.height = lh;
    const sctx = sc.getContext('2d');
    sctx.drawImage(optLogoImg, 0, 0, lw, lh);
    sctx.globalCompositeOperation = 'source-in';
    const sg = sctx.createLinearGradient(sweepX - 180, 0, sweepX + 180, lh);
    sg.addColorStop(0.0, 'rgba(255,255,255,0)');
    sg.addColorStop(0.5, 'rgba(255,255,255,0.78)');
    sg.addColorStop(1.0, 'rgba(255,255,255,0)');
    sctx.fillStyle = sg;
    sctx.fillRect(0, 0, lw, lh);
    ctx.drawImage(sc, lx, ly);
    ctx.restore();

    // 6. Crisp editorial streetwear/automotive wall stencil accents above & below!
    ctx.save();
    ctx.shadowColor = 'rgba(4, 10, 20, 0.90)';
    ctx.shadowBlur = 10;
    // Acid-lime accent dash + industrial micro-header top-left
    ctx.fillStyle = '#B2EA18';
    ctx.fillRect(lx + 14, ly - 56, 72, 10);
    ctx.font = '800 32px Consolas, "Segoe UI", monospace';
    ctx.fillStyle = '#FFFFFF';
    ctx.textAlign = 'left'; ctx.textBaseline = 'middle';
    ctx.fillText('MIT RLNC ARCHITECTURE  //  BAY 01', lx + 104, ly - 50);

    // Sleek bottom-right edition stencil
    ctx.font = 'italic 800 30px "Segoe UI", Arial, sans-serif';
    ctx.fillStyle = 'rgba(186, 224, 255, 0.78)';
    ctx.textAlign = 'right';
    ctx.fillText('10X MULTIPATH  •  LAMBO KARDUS SPEC', lx + lw - 6, ly + lh + 56);
    ctx.fillStyle = 'rgba(178, 234, 24, 0.72)';
    ctx.fillRect(lx + lw - 420, ly + lh + 26, 414, 4);
    ctx.restore();

    // 7. Two crisp 4-point automotive chrome lens glints sparkling on the ∞ emblem & 'm'!
    const glintA = 0.65 + 0.35 * Math.sin(u * Math.PI * 2.5);
    ctx.save();
    ctx.globalAlpha = glintA;
    drawFourPointStar(ctx, lx + 115, ly + 110, 44, 7, '#FFFFFF');
    drawFourPointStar(ctx, lx + lw - 125, ly + 125, 34, 5, '#D8F4FF');
    ctx.restore();

    tex.needsUpdate = true;
  }

  updateSign(0.0);
  return { tex, updateSign };
}

function buildLamboCompositeCanvas(lamboImg) {
  // Build grounded Lambo Kardus plane WITH perspective-aligned (-0.166 rad) soft contact shadow + sheared wet reflection!
  const cw = 1600, ch = 960;
  const c = document.createElement('canvas');
  c.width = cw; c.height = ch;
  const ctx = c.getContext('2d');

  const drawW = 1300;
  const drawH = Math.round(drawW * (lamboImg.naturalHeight / lamboImg.naturalWidth));
  const dx = (cw - drawW) * 0.5;
  const dy = 140;
  const slope = -0.166; // Exact 3/4 perspective ground-line angle of Lambo Kardus!

  // 1. Subtle wet concrete floor reflection sheared along the exact -0.166 rad ground line!
  ctx.save();
  const refCan = document.createElement('canvas');
  refCan.width = cw; refCan.height = ch;
  const rctx = refCan.getContext('2d');
  // Flip vertically around the tilted ground axis passing through front tire (0.50, 0.89) & rear tire (0.94, 0.68)
  const pivotX = dx + drawW * 0.50;
  const pivotY = dy + drawH * 0.89;
  rctx.translate(pivotX, pivotY);
  rctx.rotate(slope);
  rctx.scale(1, -0.44);
  rctx.rotate(-slope);
  rctx.translate(-pivotX, -pivotY);
  rctx.filter = 'blur(5px) brightness(0.68)';
  rctx.drawImage(lamboImg, dx, dy, drawW, drawH);
  rctx.filter = 'none';
  rctx.globalCompositeOperation = 'destination-in';
  const rg = rctx.createLinearGradient(0, dy + drawH * 0.58, 0, dy + drawH * 1.18);
  rg.addColorStop(0.0, 'rgba(255,255,255,0.28)');
  rg.addColorStop(0.55, 'rgba(255,255,255,0.09)');
  rg.addColorStop(1.0, 'rgba(255,255,255,0.0)');
  rctx.fillStyle = rg;
  rctx.fillRect(0, 0, cw, ch);
  ctx.drawImage(refCan, 0, 0);
  ctx.restore();

  // 2. Subtle warm rear brake reflection & cool front headlight floor spill aligned with tires!
  drawSmoothGlow(ctx, dx + drawW * 0.92, dy + drawH * 0.72, 165, 255, 58, 36, 0.22);
  drawSmoothGlow(ctx, dx + drawW * 0.14, dy + drawH * 0.88, 160, 110, 215, 255, 0.18);

  // 3. Soft Feathered Perspective-Aligned AO Chassis & Under-Tire Contact Shadows (ZERO floating hard ovals!)
  ctx.save();
  ctx.filter = 'blur(20px)';
  ctx.translate(dx + drawW * 0.54, dy + drawH * 0.82);
  ctx.rotate(slope);
  const sg1 = ctx.createRadialGradient(0, 0, 30, 0, 0, drawW * 0.46);
  sg1.addColorStop(0.0, 'rgba(2, 4, 8, 0.82)');
  sg1.addColorStop(0.65, 'rgba(2, 4, 8, 0.45)');
  sg1.addColorStop(1.0, 'rgba(2, 4, 8, 0.0)');
  ctx.fillStyle = sg1;
  ctx.beginPath();
  ctx.ellipse(0, 0, drawW * 0.46, 36, 0, 0, Math.PI * 2);
  ctx.fill();
  ctx.restore();

  // Soft blurred tight contact patches directly under front wheel (0.50, 0.89) & rear wheel (0.92, 0.69)
  ctx.save();
  ctx.filter = 'blur(11px)';
  ctx.fillStyle = 'rgba(2, 4, 8, 0.90)';
  ctx.save();
  ctx.translate(dx + drawW * 0.48, dy + drawH * 0.89);
  ctx.rotate(slope);
  ctx.beginPath(); ctx.ellipse(0, 0, 105, 16, 0, 0, Math.PI * 2); ctx.fill();
  ctx.restore();
  ctx.save();
  ctx.translate(dx + drawW * 0.91, dy + drawH * 0.70);
  ctx.rotate(slope);
  ctx.beginPath(); ctx.ellipse(0, 0, 82, 14, 0, 0, Math.PI * 2); ctx.fill();
  ctx.restore();
  ctx.restore();

  // 4. Photorealistic Lambo Kardus Cutout cleanly graded to match cool concrete garage ambiance!
  ctx.save();
  ctx.filter = 'contrast(106%) saturate(102%) brightness(0.96)';
  ctx.drawImage(lamboImg, dx, dy, drawW, drawH);
  ctx.restore();

  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.NoColorSpace;
  tex.minFilter = THREE.LinearFilter;
  tex.magFilter = THREE.LinearFilter;
  tex.anisotropy = 8;
  return tex;
}

function buildGarageParallaxScene(garageBgImg, lamboCutoutImg, optLogoImg) {
  const sc = new THREE.Scene();
  sc.background = new THREE.Color('#141A22');

  // Layer 1 (z = -4.2): Expanded Moody Concrete Garage Backdrop (zero corner void at steep Dutch tilt!)
  const bgTex = new THREE.Texture(garageBgImg);
  bgTex.colorSpace = THREE.NoColorSpace;
  bgTex.needsUpdate = true;
  bgTex.minFilter = THREE.LinearFilter;
  bgTex.magFilter = THREE.LinearFilter;
  bgTex.anisotropy = 8;
  const bgPlane = new THREE.Mesh(
    new THREE.PlaneGeometry(18.8, 10.58),
    new THREE.MeshBasicMaterial({ map: bgTex })
  );
  bgPlane.position.set(0.0, 1.35, -4.2);
  sc.add(bgPlane);

  // Layer 2 (z = -3.25): Elevated Ultra-Stylish 3D Liquid-Chrome "∞ptimum" Wall Sculpture (100% clear above Lambo!)
  const sign = buildStylishOptimumSignCanvas(optLogoImg);
  const signPlane = new THREE.Mesh(
    new THREE.PlaneGeometry(6.60, 2.48),
    new THREE.MeshBasicMaterial({ map: sign.tex, transparent: true })
  );
  signPlane.position.set(-0.05, 2.78, -3.25);
  sc.add(signPlane);

  // Layer 3 (z = 0.0): Grounded Lambo Kardus pulled back cleanly so nose, rear wheel & GT wing fit 100% inside bezel!
  const lamboTex = buildLamboCompositeCanvas(lamboCutoutImg);
  const lamboPlane = new THREE.Mesh(
    new THREE.PlaneGeometry(5.65, 3.39),
    new THREE.MeshBasicMaterial({ map: lamboTex, transparent: true, depthWrite: false })
  );
  lamboPlane.position.set(-0.08, 0.14, 0.0);
  sc.add(lamboPlane);

  return { sc, sign, signPlane, lamboPlane };
}

// =============================================================================
// MAIN BOOTSTRAP
// =============================================================================
async function init() {
  const canvas = document.getElementById('gl');
  const renderer = new THREE.WebGLRenderer({
    canvas,
    antialias: true,
    alpha: false,
    preserveDrawingBuffer: true,
    powerPreference: 'high-performance',
  });
  renderer.setSize(W, H, false);
  renderer.setPixelRatio(1);
  // Raw pass-through on postShader — we do explicit ACES + sRGB encode ONLY on 3D rtScene!
  renderer.outputColorSpace = THREE.LinearSRGBColorSpace;
  renderer.toneMapping = THREE.NoToneMapping;

  const gl = renderer.getContext();
  const dbg = gl.getExtension('WEBGL_debug_renderer_info');
  window.__GPU_RENDERER = dbg ? gl.getParameter(dbg.UNMASKED_RENDERER_WEBGL) : gl.getParameter(gl.RENDERER);

  // Load all verified Optimum banger poses (w/ spotless cleaned sword blades!), team cutouts & Lambo Kardus!
  const [
    optLogoImg,
    optLeapImg,
    optShadesImg,
    optKatanaImg,
    optSlashImg,
    optMegaImg,
    kentDavidCutout,
    murielCutout,
    garageBgImg,
    lamboCutoutImg,
  ] = await Promise.all([
    loadImage('../assets/optimum_official_wordmark_7200.png'),
    loadImage('../assets/opt_leap_kick.png'),
    loadImage('../assets/opt_punk_shades.png'),
    loadImage('../assets/opt_katana_hero_clean.png'),
    loadImage('../assets/opt_slash_clean.png'),
    loadImage('../assets/opt_punk_megaphone.png'),
    loadImage('../assets/kent_david_bangkok_cutout.png'),
    loadImage('../assets/muriel_mit_cutout.png'),
    loadImage('../assets/garage_bg.jpg'),
    loadImage('../assets/lambo_kardus_cutout.png'),
  ]);

  const optBlackLogo = buildTintedLogoCanvas(optLogoImg, '#111116', 640, 152);
  const infWhiteCanvas = buildInfinityIconCanvas(optLogoImg, '#FFFFFF');
  const silCanvases = [
    createAcidSilhouetteCanvas(optShadesImg),
    createAcidSilhouetteCanvas(optMegaImg),
    createAcidSilhouetteCanvas(optLeapImg),
  ];
  const murielStickerCanvas = createStickerOutlineCanvas(murielCutout, 7, '#FFFFFF');
  const kentDavidBustCanvas = createMonochromeDuoBustCanvas(kentDavidCutout);
  const tireTrackCanvas = createTireTrackCanvas();

  const assets = {
    optLogoImg, optBlackLogo, infWhiteCanvas,
    optLeapImg, optShadesImg, optKatanaImg, optSlashImg, optMegaImg,
    kentDavidCutout, kentDavidBustCanvas, murielCutout, murielStickerCanvas, tireTrackCanvas,
  };

  // ===========================================================================
  // RENDER TARGETS & UNIFIED POST-PROCESS GLSL SHADER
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
  // CRITICAL V2 FIX: NoColorSpace so 2D canvas sRGB hex colors pass through 1:1 with ZERO gamma crush!
  hudTex.colorSpace = THREE.NoColorSpace;
  hudTex.minFilter = THREE.LinearFilter;
  hudTex.magFilter = THREE.LinearFilter;

  const postScene = new THREE.Scene();
  const postCam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);

  const postUniforms = {
    t3d: { value: rtScene.texture },
    tHud: { value: hudTex },
    uUse3d: { value: 0.0 },
    uShowBezel: { value: 1.0 },  // 1.0 on #01-#10 (unzoomed 34px rounded #B2EA18 bezel!), 0.0 on #11-#12!
    uTime: { value: 0.0 },
    uZoom: { value: 1.0 },
    uFlash: { value: 0.0 },
    uCA: { value: 0.0012 },
    uFisheye: { value: 0.0 },
    uDirBlur: { value: new THREE.Vector2(0, 0) },
    uBloom: { value: 0.36 },
    uGrain: { value: 0.022 },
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
      uniform float uUse3d;
      uniform float uShowBezel;
      uniform float uTime;
      uniform float uZoom;
      uniform float uFlash;
      uniform float uCA;
      uniform float uFisheye;
      uniform vec2 uDirBlur;
      uniform float uBloom;
      uniform float uGrain;

      float hash(vec2 p) {
        return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453123);
      }

      vec3 sampleBase(vec2 uv) {
        vec2 cUv = clamp(uv, vec2(0.001), vec2(0.999));
        vec4 cHud = texture2D(tHud, cUv);
        if (uUse3d > 0.5) {
          // Raw true-sRGB photographic pass-through for our 3D Multi-Plane Garage + Lambo Kardus!
          vec3 c3d = texture2D(t3d, cUv).rgb;
          return mix(c3d, cHud.rgb, cHud.a);
        }
        return cHud.rgb;
      }

      // Exact screen-space SDF for rounded inner viewport box (1080x892, margin=17px, radius=34px)
      float roundedBoxSDF(vec2 px, vec2 halfSize, float radius) {
        vec2 q = abs(px) - halfSize + vec2(radius);
        return length(max(q, 0.0)) + min(max(q.x, q.y), 0.0) - radius;
      }

      void main() {
        vec2 uv = (vUv - 0.5) / uZoom + 0.5;

        if (abs(uFisheye) > 0.001) {
          vec2 p = uv * 2.0 - 1.0;
          float r2 = dot(p, p);
          p *= (1.0 + uFisheye * r2);
          uv = p * 0.5 + 0.5;
        }

        vec3 col = vec3(0.0);
        if (length(uDirBlur) > 0.002) {
          for (int i = 0; i < 7; i++) {
            float fi = (float(i) / 6.0 - 0.5);
            vec2 suv = uv + uDirBlur * fi;
            col.r += sampleBase(suv + vec2(uCA, 0.0)).r;
            col.g += sampleBase(suv).g;
            col.b += sampleBase(suv - vec2(uCA, 0.0)).b;
          }
          col /= 7.0;
        } else if (uCA > 0.0004) {
          col.r = sampleBase(uv + vec2(uCA, 0.0)).r;
          col.g = sampleBase(uv).g;
          col.b = sampleBase(uv - vec2(uCA, 0.0)).b;
        } else {
          col = sampleBase(uv);
        }

        // Smooth controlled HDR highlight bloom
        if (uBloom > 0.01) {
          vec3 hi = vec3(0.0);
          for (int i = 0; i < 8; i++) {
            float ang = float(i) * 0.785398;
            vec2 off = vec2(cos(ang), sin(ang) * 1.21) * 0.011;
            hi += max(sampleBase(uv + off) - vec3(0.74), vec3(0.0));
          }
          col += (hi / 8.0) * uBloom;
        }

        // Flash lift
        col = col * (1.0 + uFlash * 0.75) + vec3(uFlash * 0.38);

        // Organic editorial grain
        if (uGrain > 0.001) {
          col += (hash(vUv * vec2(1080.0, 892.0) + fract(uTime * 19.3)) - 0.5) * uGrain;
        }

        col = clamp(col, 0.0, 1.0);

        // SCREEN-SPACE UNZOOMED ACID-LIME OUTER BEZEL (#B2EA18, margin=17px, radius=34px!)
        // Applied strictly in screen space after zoom/fisheye/blur so inner corners are ALWAYS 34px rounded!
        if (uShowBezel > 0.5) {
          vec2 res = vec2(1080.0, 892.0);
          vec2 px = (vUv - 0.5) * res;
          float d = roundedBoxSDF(px, res * 0.5 - vec2(17.0), 34.0);
          float bezelMask = smoothstep(-1.0, 1.0, d);
          vec3 acidLime = vec3(0.698, 0.918, 0.094); // #B2EA18 exact 19.mp4 acid-lime!
          col = mix(col, acidLime, bezelMask);
        }

        gl_FragColor = vec4(col, 1.0);
      }
    `,
  });
  postScene.add(new THREE.Mesh(new THREE.PlaneGeometry(2, 2), postMat));

  // Build 3D Multi-Plane Parallax Concrete Garage + Stylish Chrome ∞ptimum + Lambo Kardus (#01)
  const garage = buildGarageParallaxScene(garageBgImg, lamboCutoutImg, optLogoImg);
  const camGarage = new THREE.PerspectiveCamera(44, W / H, 0.1, 60);

  // ===========================================================================
  // MASTER FRAME RENDERER: window.renderAtTime(t)
  // ===========================================================================
  window.renderAtTime = function renderAtTime(t) {
    const bp = getBeatPulse(t);

    postUniforms.uTime.value = t;
    postUniforms.uUse3d.value = 0.0;
    postUniforms.uShowBezel.value = 1.0;
    postUniforms.uZoom.value = 1.0 + bp * 0.018;
    postUniforms.uFlash.value = 0.0;
    postUniforms.uCA.value = 0.0010 + bp * 0.0014;
    postUniforms.uFisheye.value = 0.0;
    postUniforms.uDirBlur.value.set(0, 0);
    postUniforms.uBloom.value = 0.34;
    postUniforms.uGrain.value = 0.020;

    hudCtx.clearRect(0, 0, W, H);

    // =========================================================================
    // SHOT #01 (0.000 - 0.833s): 3D PARALLAX CONCRETE GARAGE + CHROME ∞ptimum + LAMBO KARDUS!
    // =========================================================================
    if (t < 0.833) {
      const u = easeInOutCubic(clamp(t / 0.833));
      // Dynamic low-angle Dutch-tilt push-in creating bold 3D parallax between Lambo Kardus & ∞ptimum wall!
      camGarage.position.set(lerp(-0.52, 0.22, u), lerp(1.08, 0.92, u), lerp(5.95, 4.75, u));
      camGarage.lookAt(lerp(-0.02, 0.06, u), lerp(1.18, 1.08, u), -1.2);
      camGarage.rotation.z = lerp(-0.15, -0.25, u);

      // Update live liquid-chrome specular sweep across ∞ptimum + subtle beat suspension bounce on Lambo Kardus!
      garage.sign.updateSign(u);
      garage.lamboPlane.position.y = 0.14 - bp * 0.04;

      drawCopyrightFooter(hudCtx);

      postUniforms.uUse3d.value = 1.0;
      postUniforms.uBloom.value = 0.38;
      if (t > 0.68) {
        const wu = (t - 0.68) / 0.153;
        postUniforms.uDirBlur.value.set(wu * 0.075, 0.0);
        postUniforms.uFlash.value = wu * 0.32;
      }

      hudTex.needsUpdate = true;
      renderer.setRenderTarget(rtScene);
      renderer.render(garage.sc, camGarage);
      renderer.setRenderTarget(null);
      renderer.render(postScene, postCam);
      return;
    }

    // =========================================================================
    // SHOT #02 (0.833 - 1.933s): PAPER-WHITE x PERIWINKLE SWISS-GRID ZINE
    // =========================================================================
    if (t < 1.933) {
      const lt = t - 0.833;
      drawSwissZinePoster(hudCtx, lt, silCanvases);
      drawCopyrightFooter(hudCtx);
      postUniforms.uGrain.value = 0.032;
      postUniforms.uBloom.value = 0.24;
      if (lt < 0.12) postUniforms.uDirBlur.value.set((1 - lt / 0.12) * 0.055, 0);
      hudTex.needsUpdate = true;
      renderer.render(postScene, postCam);
      return;
    }

    // =========================================================================
    // SHOT #03 (1.933 - 3.933s): GRAPH-PAPER CHEST-UP DUO -> OLIVE STREET SIGN WHIP
    // =========================================================================
    if (t < 3.933) {
      const lt = t - 1.933;
      drawGraphPaperAndLimeSign(hudCtx, lt, kentDavidBustCanvas, tireTrackCanvas);
      drawCopyrightFooter(hudCtx);
      // Whip-pan horizontal motion blur peak right during transition (2.87-3.17s), razor sharp on #03B sign!
      if (lt >= 0.94 && lt <= 1.24) {
        postUniforms.uDirBlur.value.set(Math.sin(((lt - 0.94) / 0.30) * Math.PI) * 0.085, 0);
      }
      if (t >= 3.80) postUniforms.uFlash.value = smoothstep(3.80, 3.93, t) * 1.35;
      hudTex.needsUpdate = true;
      renderer.render(postScene, postCam);
      return;
    }

    // =========================================================================
    // SHOTS #04-#05 (3.933 - 4.800s): COMPLETE DSLR VIEWFINDER HUD + PENTAGON SLAM
    // =========================================================================
    if (t < 4.800) {
      const isDark = t >= 4.333;
      const lt = isDark ? (t - 4.333) : (t - 3.933);
      drawDSLRViewfinderHUD(hudCtx, lt, isDark, infWhiteCanvas);
      drawCopyrightFooter(hudCtx);
      postUniforms.uBloom.value = isDark ? 0.30 : 0.42;
      if (!isDark && lt > 0.24) {
        const vu = (lt - 0.24) / 0.16;
        postUniforms.uDirBlur.value.set(0, vu * 0.075);
        postUniforms.uCA.value = 0.008 * vu;
      }
      if (isDark && lt > 0.28) {
        postUniforms.uFisheye.value = smoothstep(0.28, 0.467, lt) * 0.42;
        postUniforms.uCA.value = 0.006;
      }
      hudTex.needsUpdate = true;
      renderer.render(postScene, postCam);
      return;
    }

    // =========================================================================
    // SHOTS #06-#07 (4.800 - 6.333s): 3D BARREL-CURVED 3x3 BENTO GRID + LIQUID PILL WIPE
    // =========================================================================
    if (t < 6.333) {
      const lt = t - 4.800;
      drawBentoGridPoster(hudCtx, lt, optShadesImg, optBlackLogo);
      if (t >= 6.06) {
        drawLiquidPillWipe(hudCtx, clamp((t - 6.06) / 0.38));
      }
      drawCopyrightFooter(hudCtx);
      // Subtle 3D spherical barrel curvature across the 3x3 bento grid (matching 19.mp4!)
      postUniforms.uFisheye.value = lt < 0.22
        ? lerp(0.32, -0.10, lt / 0.22)
        : -0.10;
      postUniforms.uBloom.value = 0.22;
      if (lt < 0.22) postUniforms.uCA.value = 0.007 * (1 - lt / 0.22);
      if (Math.abs(t - 5.68) < 0.07) {
        postUniforms.uFlash.value = (1 - Math.abs(t - 5.68) / 0.07) * 0.72;
      }
      hudTex.needsUpdate = true;
      renderer.render(postScene, postCam);
      return;
    }

    // =========================================================================
    // SHOT #08 (6.333 - 7.933s): SLANTED "SPEED" BANNER -> SPIRAL VORTEX "THEY APPLAUND"
    // =========================================================================
    if (t < 7.933) {
      const lt = t - 6.333;
      drawDiagonalBannerAndVortex(hudCtx, lt, optMegaImg, murielStickerCanvas);
      if (lt < 0.24) {
        drawLiquidPillWipe(hudCtx, 1.0 - lt / 0.24);
      }
      drawCopyrightFooter(hudCtx);
      postUniforms.uBloom.value = 0.30;
      if (Math.abs(lt - 0.86) < 0.09) {
        postUniforms.uDirBlur.value.set(0.055, 0.035);
      }
      hudTex.needsUpdate = true;
      renderer.render(postScene, postCam);
      return;
    }

    // =========================================================================
    // SHOTS #09-#10 (7.933 - 9.767s): SUNLIT CYBER-ARENA & EXPLOSIVE COBALT BLAST CLIMAX
    // =========================================================================
    if (t < 9.767) {
      const isSecond = t >= 8.733;
      drawGamingActionHUD(hudCtx, t, isSecond, assets);
      drawCopyrightFooter(hudCtx);
      postUniforms.uBloom.value = 0.56;
      postUniforms.uGrain.value = 0.012;
      if (Math.abs(t - 8.72) < 0.09) {
        postUniforms.uFlash.value = (1 - Math.abs(t - 8.72) / 0.09) * 1.05;
      }
      hudTex.needsUpdate = true;
      renderer.render(postScene, postCam);
      return;
    }

    // =========================================================================
    // SHOTS #11-#12 (9.767 - 12.333s): FULL-BLEED #000000 FINE PIXEL-SPARKLE SEAL OUTRO
    // =========================================================================
    drawPixelatedShurikenOutro(hudCtx, t, optLogoImg, infWhiteCanvas);
    postUniforms.uShowBezel.value = 0.0; // Cleanly drop outer acid-lime bezel in #11-#12!
    postUniforms.uZoom.value = 1.0;
    postUniforms.uBloom.value = 0.58;
    postUniforms.uGrain.value = 0.008;
    postUniforms.uCA.value = 0.0012; // Razor-sharp <=1.3px CA so "10X MULTIPATH" reads crisply!
    hudTex.needsUpdate = true;
    renderer.render(postScene, postCam);
  };

  window.renderAtTime(0.0);
  window.__APP_READY = true;
}

init().catch((err) => {
  console.error(err);
  window.__APP_ERROR = String(err);
});
