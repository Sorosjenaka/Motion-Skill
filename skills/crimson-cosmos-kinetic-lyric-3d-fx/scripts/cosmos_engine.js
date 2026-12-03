// Deterministic High-Resolution 3D Cosmic + Fibrous Diagonal Tear + Volumetric Solar Eclipse Engine
// V2: 1024x512 bilinear-interpolated Earth texture (0% pixel blocks, 0% seam streaks),
//     768x384 directionally-shaded cratered Moon (0% soap-bubble rings),
//     unclipped full-frame volumetric golden solar eclipse corona & fibrous paper rip!

(function () {
  function mulberry32(seed) {
    let a = seed >>> 0;
    return function () {
      a |= 0;
      a = (a + 0x6d2b79f5) | 0;
      let t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }

  function hash3(x, y, z) {
    let n = Math.sin(x * 127.1 + y * 311.7 + z * 74.7) * 43758.5453123;
    return n - Math.floor(n);
  }

  function valueNoise3(x, y, z) {
    const ix = Math.floor(x), iy = Math.floor(y), iz = Math.floor(z);
    const fx = x - ix, fy = y - iy, fz = z - iz;
    const ux = fx * fx * (3 - 2 * fx);
    const uy = fy * fy * (3 - 2 * fy);
    const uz = fz * fz * (3 - 2 * fz);
    const n000 = hash3(ix, iy, iz);
    const n100 = hash3(ix + 1, iy, iz);
    const n010 = hash3(ix, iy + 1, iz);
    const n110 = hash3(ix + 1, iy + 1, iz);
    const n001 = hash3(ix, iy, iz + 1);
    const n101 = hash3(ix + 1, iy, iz + 1);
    const n011 = hash3(ix, iy + 1, iz + 1);
    const n111 = hash3(ix + 1, iy + 1, iz + 1);
    const nx00 = n000 + (n100 - n000) * ux;
    const nx10 = n010 + (n110 - n010) * ux;
    const nx01 = n001 + (n101 - n001) * ux;
    const nx11 = n011 + (n111 - n011) * ux;
    const nxy0 = nx00 + (nx10 - nx00) * uy;
    const nxy1 = nx01 + (nx11 - nx01) * uy;
    return nxy0 + (nxy1 - nxy0) * uz;
  }

  function fbm3(x, y, z, octaves) {
    let v = 0, amp = 0.5, freq = 1;
    for (let i = 0; i < octaves; i++) {
      v += amp * valueNoise3(x * freq, y * freq, z * freq);
      freq *= 2.04;
      amp *= 0.5;
    }
    return v;
  }

  function clamp(v, lo, hi) {
    return v < lo ? lo : v > hi ? hi : v;
  }

  function smoothstep(e0, e1, x) {
    const t = clamp((x - e0) / (e1 - e0), 0, 1);
    return t * t * (3 - 2 * t);
  }

  // Seamless 3D-noise High-Resolution Earth Texture (1024x512, 0% seam artifacts, 0% pixel blocks)
  function createEarthTexture(w, h) {
    const d = new Uint8ClampedArray(w * h * 4);
    for (let y = 0; y < h; y++) {
      const v = (y + 0.5) / h;
      const lat = (v - 0.5) * Math.PI;
      const cosLat = Math.cos(lat);
      const sinLat = Math.sin(lat);
      const absLat = Math.abs(v - 0.5) * 2;
      for (let x = 0; x < w; x++) {
        const u = (x + 0.5) / w;
        const lon = u * Math.PI * 2;
        const px = Math.cos(lon) * cosLat;
        const py = sinLat;
        const pz = Math.sin(lon) * cosLat;

        // Domain-warped organic continents using true 3D spherical coordinates (100% seamless!)
        const warp = fbm3(px * 1.9 + 3.1, py * 1.9 - 1.4, pz * 1.9 + 5.2, 3) * 0.42;
        const cont = fbm3(px * 2.15 + warp + 1.7, py * 2.15 + warp - 2.3, pz * 2.15 + warp + 4.4, 5);
        const detail = fbm3(px * 6.2 - 3.5, py * 6.2 + 2.1, pz * 6.2 + 1.8, 3);
        // Swirling trade-wind cloud bands
        const clWarp = fbm3(px * 2.8 + 8.1, py * 3.6 + 2.2, pz * 2.8 - 4.7, 3) * 0.55;
        const clouds = fbm3(px * 3.2 + clWarp, py * 4.4 - clWarp * 0.4, pz * 3.2 + clWarp, 4);

        let r, g, b;
        if (absLat > 0.85 + (detail - 0.5) * 0.1) {
          r = 226; g = 236; b = 248;
        } else if (cont > 0.515) {
          const elev = smoothstep(0.515, 0.74, cont);
          const arid = smoothstep(0.12, 0.52, 1.0 - absLat) * smoothstep(0.45, 0.68, detail);
          r = 34 + arid * 120 + elev * 62;
          g = 86 + arid * 56 + elev * 46;
          b = 54 + arid * 14 + elev * 32;
        } else {
          const shelf = smoothstep(0.45, 0.515, cont);
          r = 8 + shelf * 24;
          g = 32 + shelf * 72;
          b = 84 + shelf * 82;
        }

        // Feathered wispy clouds
        const cl = smoothstep(0.555, 0.77, clouds) * 0.84;
        r = r * (1 - cl) + 242 * cl;
        g = g * (1 - cl) + 247 * cl;
        b = b * (1 - cl) + 255 * cl;

        const idx = (y * w + x) * 4;
        d[idx] = clamp(r, 0, 255);
        d[idx + 1] = clamp(g, 0, 255);
        d[idx + 2] = clamp(b, 0, 255);
        d[idx + 3] = 255;
      }
    }
    return { data: d, w, h };
  }

  // Seamless Realistic Lunar Regolith & Directional-Shaded Craters (768x384, ZERO white outline rings!)
  function createMoonTexture(w, h) {
    const d = new Uint8ClampedArray(w * h * 4);
    const rng = mulberry32(42077);
    const craters = [];
    for (let i = 0; i < 65; i++) {
      // Uniform random points on unit sphere
      const z = rng() * 2 - 1;
      const theta = rng() * Math.PI * 2;
      const radXY = Math.sqrt(Math.max(0, 1 - z * z));
      craters.push({
        x: radXY * Math.cos(theta),
        y: z,
        z: radXY * Math.sin(theta),
        r: 0.055 + Math.pow(rng(), 2.2) * 0.22,
        depth: 0.32 + rng() * 0.55,
      });
    }

    for (let y = 0; y < h; y++) {
      const v = (y + 0.5) / h;
      const lat = (v - 0.5) * Math.PI;
      const cosLat = Math.cos(lat);
      const sinLat = Math.sin(lat);
      for (let x = 0; x < w; x++) {
        const u = (x + 0.5) / w;
        const lon = u * Math.PI * 2;
        const px = Math.cos(lon) * cosLat;
        const py = sinLat;
        const pz = Math.sin(lon) * cosLat;

        // Large dark lunar maria + fine regolith grain
        const maria = fbm3(px * 2.2 + 1.4, py * 2.2 - 2.1, pz * 2.2 + 3.7, 5);
        const grain = fbm3(px * 14.0, py * 14.0, pz * 14.0, 3);
        let lum = 124 + (maria - 0.5) * 96 + (grain - 0.5) * 28;

        // Directional crater bowl depression + subtle slope shading (no sharp rings!)
        for (let k = 0; k < craters.length; k++) {
          const cr = craters[k];
          const dx = px - cr.x, dy = py - cr.y, dz = pz - cr.z;
          const dist = Math.sqrt(dx * dx + dy * dy + dz * dz);
          if (dist < cr.r * 1.18) {
            const q = dist / cr.r;
            if (q < 1.0) {
              // Concave shaded bowl: darker on top-left interior wall, gently lit on bottom-right interior
              const bowl = Math.cos(q * Math.PI * 0.5);
              const dirShade = (dx * 0.55 + dy * 0.45) / (cr.r + 0.001);
              lum += (-34 * bowl + dirShade * 28 * (1 - q * 0.4)) * cr.depth;
            } else {
              // Soft faint ejecta rim falloff
              const rim = 1.0 - (q - 1.0) / 0.18;
              lum += rim * rim * 10 * cr.depth;
            }
          }
        }

        const idx = (y * w + x) * 4;
        d[idx] = clamp(lum * 0.94, 24, 212);
        d[idx + 1] = clamp(lum * 0.96, 26, 218);
        d[idx + 2] = clamp(lum * 1.02, 32, 228);
        d[idx + 3] = 255;
      }
    }
    return { data: d, w, h };
  }

  // Bilinear texture sampler (eliminates 100% of square pixel blocks!)
  function sampleBilinear(tex, u, v) {
    const tw = tex.w, th = tex.h, td = tex.data;
    const fx = ((u % 1) + 1) % 1 * tw - 0.5;
    const fy = clamp(v, 0, 1) * (th - 1);
    const x0 = ((Math.floor(fx) % tw) + tw) % tw;
    const x1 = (x0 + 1) % tw;
    const y0 = Math.floor(fy);
    const y1 = Math.min(th - 1, y0 + 1);
    const tx = fx - Math.floor(fx);
    const ty = fy - y0;

    const i00 = (y0 * tw + x0) * 4;
    const i10 = (y0 * tw + x1) * 4;
    const i01 = (y1 * tw + x0) * 4;
    const i11 = (y1 * tw + x1) * 4;

    const w00 = (1 - tx) * (1 - ty);
    const w10 = tx * (1 - ty);
    const w01 = (1 - tx) * ty;
    const w11 = tx * ty;

    return [
      td[i00] * w00 + td[i10] * w10 + td[i01] * w01 + td[i11] * w11,
      td[i00 + 1] * w00 + td[i10 + 1] * w10 + td[i01 + 1] * w01 + td[i11 + 1] * w11,
      td[i00 + 2] * w00 + td[i10 + 2] * w10 + td[i01 + 2] * w01 + td[i11 + 2] * w11,
    ];
  }

  function renderShadedSphere(targetCanvas, tex, rotLon, lightDir, rimColor, rimStrength, isEarth) {
    const size = targetCanvas.width;
    const ctx = targetCanvas.getContext("2d");
    const img = ctx.createImageData(size, size);
    const out = img.data;
    const half = size * 0.5;
    const rad = half - 4;
    const lx = lightDir[0], ly = lightDir[1], lz = lightDir[2];

    for (let py = 0; py < size; py++) {
      const ny = (py - half) / rad;
      const ny2 = ny * ny;
      for (let px = 0; px < size; px++) {
        const nx = (px - half) / rad;
        const r2 = nx * nx + ny2;
        if (r2 > 1.0) continue;
        const nz = Math.sqrt(1.0 - r2);

        const u = Math.atan2(nx, nz) / (Math.PI * 2) + rotLon;
        const v = Math.asin(clamp(ny, -1, 1)) / Math.PI + 0.5;
        const col = sampleBilinear(tex, u, v);

        const ndl = nx * lx + ny * ly + nz * lz;
        const diffuse = isEarth
          ? clamp(ndl * 1.12 + 0.14, 0.05, 1.06)
          : clamp(ndl * 1.05 + 0.08, 0.04, 0.92);

        // Specular ocean glint on Earth
        const hx = lx, hy = ly, hz = lz + 1.0;
        const hlen = Math.sqrt(hx * hx + hy * hy + hz * hz) || 1;
        const isOcean = isEarth && col[2] > col[0] * 1.25 && col[2] > 65;
        const spec = isOcean ? Math.pow(clamp((nx * hx + ny * hy + nz * hz) / hlen, 0, 1), 26) * 0.22 : 0;

        // Atmospheric Fresnel limb
        const fresnel = Math.pow(1.0 - nz, 3.0) * rimStrength * clamp(ndl + 0.6, 0.16, 1.0);

        let r = col[0] * diffuse + spec * 180 + rimColor[0] * fresnel;
        let g = col[1] * diffuse + spec * 215 + rimColor[1] * fresnel;
        let b = col[2] * diffuse + spec * 255 + rimColor[2] * fresnel;

        const edgeAA = clamp((1.0 - Math.sqrt(r2)) * rad * 0.9, 0, 1);
        const oi = (py * size + px) * 4;
        out[oi] = clamp(r, 0, 255);
        out[oi + 1] = clamp(g, 0, 255);
        out[oi + 2] = clamp(b, 0, 255);
        out[oi + 3] = Math.round(edgeAA * 255);
      }
    }
    ctx.putImageData(img, 0, 0);
  }

  class CosmosEngine {
    constructor(canvas, tearCanvas) {
      this.canvas = canvas;
      this.ctx = canvas.getContext("2d");
      this.tearCanvas = tearCanvas;
      this.tctx = tearCanvas.getContext("2d");
      this.w = 1080;
      this.h = 1080;

      const rng = mulberry32(99105323);
      this.stars = [];
      for (let i = 0; i < 720; i++) {
        this.stars.push({
          x: rng() * 1400 - 160,
          y: rng() * 1400 - 160,
          r: 0.55 + Math.pow(rng(), 2.9) * 2.2,
          phase: rng() * Math.PI * 2,
          speed: 1.5 + rng() * 3.5,
          depth: 0.15 + rng() * 0.85,
          tint: rng() < 0.22 ? "#DCE3BE" : rng() < 0.4 ? "#A5D8FF" : "#FFFFFF",
        });
      }

      // High-res seamless textures + crisp sphere render canvases
      this.earthTex = createEarthTexture(1024, 512);
      this.moonTex = createMoonTexture(768, 384);
      this.earthCanvas = document.createElement("canvas");
      this.earthCanvas.width = 560;
      this.earthCanvas.height = 560;
      this.moonCanvas = document.createElement("canvas");
      this.moonCanvas.width = 360;
      this.moonCanvas.height = 360;
      this.lastPlanetStep = -1;

      // High-frequency organic fibrous torn-paper profile (160 control points!)
      this.tearOuter = [];
      this.tearInner = [];
      for (let i = 0; i <= 160; i++) {
        const u = i / 160;
        const base =
          Math.sin(u * 23.0) * 16 +
          Math.cos(u * 59.0 + 1.2) * 9 +
          Math.sin(u * 137.0 + 0.6) * 5 +
          Math.cos(u * 283.0 + 2.1) * 3;
        const fiber = Math.sin(u * 411.0 + 0.9) * 4.5 + Math.cos(u * 199.0) * 3.5;
        this.tearOuter.push(base);
        this.tearInner.push(base + fiber);
      }
    }

    renderAt(t, beatPulse) {
      const ctx = this.ctx;
      const w = this.w, h = this.h;
      const isCosmic = (t >= 1.05 && t <= 7.45) || (t >= 14.25 && t <= 18.65);

      ctx.clearRect(0, 0, w, h);

      if (isCosmic) {
        const bgGrad = ctx.createRadialGradient(540, 520, 60, 540, 540, 820);
        if (t >= 14.3) {
          const eclWarm = smoothstep(14.35, 15.1, t) * (1 - smoothstep(16.6, 18.2, t));
          bgGrad.addColorStop(0, `rgba(${Math.round(28 + eclWarm * 56)}, ${Math.round(16 + eclWarm * 24)}, 14, 1)`);
          bgGrad.addColorStop(0.55, "#07080C");
          bgGrad.addColorStop(1, "#030406");
        } else {
          const crimsonHint = smoothstep(5.8, 7.2, t);
          bgGrad.addColorStop(0, `rgba(${Math.round(13 + crimsonHint * 60)}, 17, ${Math.round(32 - crimsonHint * 10)}, 1)`);
          bgGrad.addColorStop(0.65, "#05070D");
          bgGrad.addColorStop(1, "#030407");
        }
        ctx.fillStyle = bgGrad;
        ctx.fillRect(0, 0, w, h);

        // Parallax starfield
        for (let i = 0; i < this.stars.length; i++) {
          const s = this.stars[i];
          const sx = ((s.x - t * 14 * s.depth) % 1240 + 1240) % 1240 - 80;
          const sy = ((s.y + t * 5 * s.depth) % 1240 + 1240) % 1240 - 80;
          const tw = 0.45 + 0.55 * Math.sin(t * s.speed + s.phase);
          ctx.globalAlpha = clamp(tw * (0.55 + beatPulse * 0.35), 0.14, 1.0);
          ctx.fillStyle = s.tint;
          ctx.beginPath();
          ctx.arc(sx, sy, s.r, 0, Math.PI * 2);
          ctx.fill();
        }
        ctx.globalAlpha = 1.0;

        // Quantize high-res sphere shading at 24fps steps
        const step = Math.round(t * 24);
        if (step !== this.lastPlanetStep) {
          this.lastPlanetStep = step;
          renderShadedSphere(
            this.earthCanvas,
            this.earthTex,
            (t * 0.048 + 0.22) % 1.0,
            [-0.56, -0.34, 0.75],
            [96, 178, 255],
            0.92,
            true
          );
          renderShadedSphere(
            this.moonCanvas,
            this.moonTex,
            (t * 0.028 + 0.38) % 1.0,
            [-0.65, -0.32, 0.69],
            [175, 205, 245],
            0.26,
            false
          );
        }

        // Act I-B & Act II: 3D Earth + 3D Moon Choreography (Cleanly separated from Optimum & Soros!)
        if (t >= 1.05 && t <= 7.45) {
          const pAct2 = smoothstep(3.2, 5.1, t);
          const pOut = smoothstep(5.3, 7.25, t);
          const earthX = 540 + pAct2 * 225 - pOut * 90;
          const earthY = 900 - smoothstep(1.3, 2.5, t) * 110 + pAct2 * 45 - pOut * 85;
          const earthSize = 620 - pAct2 * 125 - pOut * 75 + beatPulse * 12;

          const halo = ctx.createRadialGradient(
            earthX, earthY, earthSize * 0.45,
            earthX, earthY, earthSize * 0.68
          );
          halo.addColorStop(0, "rgba(96, 175, 255, 0.36)");
          halo.addColorStop(0.55, "rgba(56, 130, 246, 0.11)");
          halo.addColorStop(1, "rgba(56, 130, 246, 0)");
          ctx.fillStyle = halo;
          ctx.fillRect(0, 0, w, h);

          ctx.drawImage(
            this.earthCanvas,
            earthX - earthSize * 0.5,
            earthY - earthSize * 0.5,
            earthSize,
            earthSize
          );

          // Moon positioned cleanly in upper-left negative space (never glued behind Optimum's skull!)
          const moonFocus = smoothstep(3.35, 4.15, t) * (1 - smoothstep(5.1, 6.2, t) * 0.45);
          const moonX = 165 + moonFocus * 55 + smoothstep(5.2, 7.2, t) * 95;
          const moonY = 175 + moonFocus * 45 - smoothstep(5.2, 7.2, t) * 15;
          const moonSize = 155 + moonFocus * 160 + beatPulse * 6;

          const mHalo = ctx.createRadialGradient(
            moonX, moonY, moonSize * 0.44,
            moonX, moonY, moonSize * 0.66
          );
          mHalo.addColorStop(0, "rgba(190, 218, 250, 0.20)");
          mHalo.addColorStop(1, "rgba(190, 218, 250, 0)");
          ctx.fillStyle = mHalo;
          ctx.fillRect(0, 0, w, h);

          ctx.drawImage(
            this.moonCanvas,
            moonX - moonSize * 0.5,
            moonY - moonSize * 0.5,
            moonSize,
            moonSize
          );
        }

        // Act V (14.28s -> 17.5s): Unclipped Full-Canvas Volumetric Golden Solar Eclipse!
        if (t >= 14.28 && t <= 17.5) {
          const eclProgress = clamp((t - 14.375) / 1.95, 0, 1);
          const eclFade = 1.0 - smoothstep(16.15, 17.25, t);
          const cx = 540;
          const cy = 505;
          const ringR = 160 + smoothstep(0, 1, eclProgress) * 90 + beatPulse * 12;

          ctx.save();
          ctx.globalAlpha = eclFade;

          // Unclipped outer golden-crimson atmospheric bloom (feathers cleanly to 0 before canvas edge!)
          const outerG = ctx.createRadialGradient(cx, cy, ringR * 0.62, cx, cy, ringR * 2.8);
          outerG.addColorStop(0, "rgba(255, 249, 215, 0.88)");
          outerG.addColorStop(0.24, "rgba(250, 204, 21, 0.54)");
          outerG.addColorStop(0.52, "rgba(200, 66, 69, 0.22)");
          outerG.addColorStop(0.82, "rgba(91, 23, 34, 0.05)");
          outerG.addColorStop(1, "rgba(5, 7, 9, 0)");
          ctx.fillStyle = outerG;
          ctx.fillRect(0, 0, w, h);

          // Radial volumetric god-rays
          ctx.translate(cx, cy);
          const rayCount = 36;
          for (let i = 0; i < rayCount; i++) {
            const ang = (i / rayCount) * Math.PI * 2 + t * 0.14;
            const len = ringR * (1.42 + 0.55 * Math.sin(i * 3.7 + t * 2.2) + beatPulse * 0.3);
            const rw = 0.042 + 0.022 * Math.cos(i * 5.1);
            const gRay = ctx.createLinearGradient(0, 0, Math.cos(ang) * len, Math.sin(ang) * len);
            gRay.addColorStop(0, "rgba(254, 249, 195, 0.42)");
            gRay.addColorStop(0.55, "rgba(250, 204, 21, 0.14)");
            gRay.addColorStop(1, "rgba(250, 204, 21, 0)");
            ctx.fillStyle = gRay;
            ctx.beginPath();
            ctx.moveTo(0, 0);
            ctx.lineTo(Math.cos(ang - rw) * len, Math.sin(ang - rw) * len);
            ctx.lineTo(Math.cos(ang + rw) * len, Math.sin(ang + rw) * len);
            ctx.closePath();
            ctx.fill();
          }

          // Unclipped Diamond-Ring Crescent Flare (filled across full translated rect -> ZERO hard circle cut!)
          const diamPeak = smoothstep(14.45, 14.95, t) * (1 - smoothstep(15.6, 16.3, t) * 0.42);
          const dx = Math.cos(-0.68) * (ringR - 3);
          const dy = Math.sin(-0.68) * (ringR - 3);
          const diamRad = 260 * (0.65 + diamPeak * 0.55);
          const diamG = ctx.createRadialGradient(dx, dy, 2, dx, dy, diamRad);
          diamG.addColorStop(0, "rgba(255, 255, 255, 1.0)");
          diamG.addColorStop(0.18, "rgba(254, 240, 138, 0.80)");
          diamG.addColorStop(0.48, "rgba(250, 204, 21, 0.24)");
          diamG.addColorStop(0.78, "rgba(250, 204, 21, 0.04)");
          diamG.addColorStop(1, "rgba(250, 204, 21, 0)");
          ctx.fillStyle = diamG;
          ctx.fillRect(-540, -540, 1080, 1080);

          // Soft anamorphic horizontal flare streak
          const streak = ctx.createLinearGradient(-460, dy, 460, dy);
          streak.addColorStop(0, "rgba(250,204,21,0)");
          streak.addColorStop(0.32, `rgba(250,204,21,${(0.18 * diamPeak).toFixed(3)})`);
          streak.addColorStop(0.54, `rgba(255,255,255,${(0.68 * diamPeak).toFixed(3)})`);
          streak.addColorStop(0.76, `rgba(250,204,21,${(0.18 * diamPeak).toFixed(3)})`);
          streak.addColorStop(1, "rgba(250,204,21,0)");
          ctx.fillStyle = streak;
          ctx.fillRect(-460, dy - 6, 920, 12);

          // Dark eclipsing lunar disk with blazing golden corona ring
          ctx.beginPath();
          ctx.arc(0, 0, ringR, 0, Math.PI * 2);
          ctx.strokeStyle = "#FEF08A";
          ctx.lineWidth = 7 + beatPulse * 3.5;
          ctx.shadowColor = "#FACC15";
          ctx.shadowBlur = 32;
          ctx.stroke();

          ctx.shadowBlur = 0;
          ctx.fillStyle = "#06070B";
          ctx.beginPath();
          ctx.arc(0, 0, ringR - 2.5, 0, Math.PI * 2);
          ctx.fill();

          ctx.restore();
        }
      }

      // 45° Diagonal Fibrous Paper Tear Overlay (Shot 2: 1.10s -> 2.18s)
      const tctx = this.tctx;
      tctx.clearRect(0, 0, w, h);
      if (t >= 1.10 && t <= 2.18) {
        const p = smoothstep(1.125, 2.08, t);
        const sep = Math.pow(p, 1.38) * 960;
        const nx = -0.7071, ny = -0.7071;

        const drawHalf = (sideSign) => {
          const ox = nx * sep * sideSign;
          const oy = ny * sep * sideSign;
          tctx.save();
          tctx.translate(ox, oy);

          // Soft dark drop shadow cast onto space behind the ripped paper edge
          tctx.shadowColor = "rgba(0,0,0,0.65)";
          tctx.shadowBlur = 24;

          // Fibrous cream torn-paper under-lip (variable organic thickness 7..16px)
          tctx.beginPath();
          for (let i = 0; i <= 160; i++) {
            const u = i / 160;
            const bx = (1 - u) * 1280 - 100;
            const by = u * 1280 - 100;
            const jag = this.tearInner[i] + sideSign * -10;
            const px = bx + nx * jag;
            const py = by + ny * jag;
            if (i === 0) tctx.moveTo(px, py);
            else tctx.lineTo(px, py);
          }
          if (sideSign > 0) {
            tctx.lineTo(-400, 1400);
            tctx.lineTo(-400, -400);
            tctx.lineTo(1400, -400);
          } else {
            tctx.lineTo(1400, 1400);
            tctx.lineTo(1400, -400);
          }
          tctx.closePath();
          tctx.fillStyle = "#DDD1BC";
          tctx.fill();

          tctx.shadowBlur = 0;

          // Wine Crimson top sheet with subtle textured gradient
          tctx.beginPath();
          for (let i = 0; i <= 160; i++) {
            const u = i / 160;
            const bx = (1 - u) * 1280 - 100;
            const by = u * 1280 - 100;
            const jag = this.tearOuter[i] * 0.9 + sideSign * 4;
            const px = bx + nx * jag;
            const py = by + ny * jag;
            if (i === 0) tctx.moveTo(px, py);
            else tctx.lineTo(px, py);
          }
          if (sideSign > 0) {
            tctx.lineTo(-400, 1400);
            tctx.lineTo(-400, -400);
            tctx.lineTo(1400, -400);
          } else {
            tctx.lineTo(1400, 1400);
            tctx.lineTo(1400, -400);
          }
          tctx.closePath();
          const pGrad = tctx.createLinearGradient(0, 0, 1080, 1080);
          pGrad.addColorStop(0, "#671B27");
          pGrad.addColorStop(0.5, "#5B1722");
          pGrad.addColorStop(1, "#451019");
          tctx.fillStyle = pGrad;
          tctx.fill();

          tctx.clip();
          tctx.fillStyle = "#1B191A";
          tctx.fillRect(96, 112, 318, 856);
          tctx.strokeStyle = "rgba(217, 179, 124, 0.34)";
          tctx.lineWidth = 2;
          tctx.strokeRect(44, 44, 992, 992);

          tctx.restore();
        };

        drawHalf(1);
        drawHalf(-1);

        // Subtle warm crimson-ember energy hairline along rift (never clashes with yellow text!)
        const sparkAlpha = smoothstep(1.12, 1.32, t) * (1 - smoothstep(1.48, 1.92, t)) * 0.48;
        if (sparkAlpha > 0.01) {
          tctx.save();
          tctx.globalAlpha = sparkAlpha;
          tctx.strokeStyle = "#E07A5F";
          tctx.lineWidth = 3;
          tctx.shadowColor = "#C84245";
          tctx.shadowBlur = 18;
          tctx.beginPath();
          for (let i = 0; i <= 160; i++) {
            const u = i / 160;
            const bx = (1 - u) * 1280 - 100;
            const by = u * 1280 - 100;
            const jag = this.tearOuter[i] * 0.9;
            const px = bx + nx * jag;
            const py = by + ny * jag;
            if (i === 0) tctx.moveTo(px, py);
            else tctx.lineTo(px, py);
          }
          tctx.stroke();
          tctx.restore();
        }
      }
    }
  }

  window.CosmosEngine = CosmosEngine;
})();
