# Multi-Engine Implementation Guide (Remotion/Three.js, EffectCraft/FilmCraft & Python)

Use this blueprint to build any subset (or all 50) of the effects in `editorial-code-driven-motion-fx-50` cleanly with zero visual artifacts.

---

## 1. Engine Selection Matrix (Pick the Best Tool per Effect Group)

| Effect Group | Best Primary Engine | Alternative Engine |
| :--- | :--- | :--- |
| **UI Chrome & Editorial Layouts** (`Checklist HUD`, `Prompt bar`, `Comment drop`, `Comment CTA`, `Jiggle delete`, `NLE timeline`, `File drop`, `Predict keys`, `Video card`, `Screenplay page`, `Press front`) | **Remotion (React + CSS/SVG)** or HTML/Canvas frame render | EffectCraft (`effectcraft-cli`) + high-DPI SVG/PNG plates |
| **Depth Behind-Subject Typography & Plates** (`Magazine cover`, `Serif stamp`, `Kinetic hook`, `Gravity drop`, `Day dial`, `Post wall`, `Sketch words`, `Clone row`, `Rack focus`, `Dolly zoom`, `Live cursor`) | **Remotion + Pre-rendered Subject Alpha WebM/ProRes** OR **EffectCraft (`Track Matte / Alpha Cutout`)** | Python/OpenCV compositing with `RVM` / `SAM2` alpha matte |
| **2D Rigid Physics** (`Keycaps`, `Head stack`, `Icon strike`) | **Remotion + Matter.js / Deterministic Verlet Physics** | Python `pymunk` / deterministic gravity equations (`y = y0 + v0*t + 0.5*g*t²`) |
| **True 3D & Particle Systems** (`Orbit ring`, `Layer explode`, `Blow away`) | **Three.js / React-Three-Fiber (WebGL / Headless Chromium)** or **CSS `preserve-3d`** (`Layer explode`) | Python/NumPy particle integrator (`Blow away`) + EffectCraft 3D layers |
| **Live Shaders & Optical VFX** (`Code body`, `Banknote`, `Impact frame`, `Grade slider`, `Eyedropper grade`, `Film look`, `Blade slice`, `Paper tear`, `Letter dive`) | **GLSL Fragment Shader (Three.js / WebGL)** or **Python OpenCV + NumPy** | EffectCraft native effects + custom alpha masks |
| **Final Assembly, Audio Peak-Sync & Export** | **FilmCraft (`filmcraft-cli --gpu-rendering off`)** or **Remotion Render (`--concurrency=4`)** | Python `scipy.io.wavfile` peak-aligned mixer + FFmpeg `-threads 4` |

---

## 2. Step 0 — Mandatory Segmentation & Clean-Plate Prep

Never fake behind-subject effects (`#01`, `#15`, `#21`, `#22`, `#31–#33`, `#35–#37`, `#39–#40`, `#43`, `#47`, `#50`) by placing graphics on top of the face or cutting sloppy rectangular masks!

1. **Clean Plate (`clean_plate.png`)**: Capture 2 seconds of the empty room/chair before sitting down (or run LaMa / generative inpainting on frame 0 to erase the speaker cleanly).
2. **Temporal-Stable Subject Alpha Matte (`subject_matte.mp4`)**:
   - Prefer **Robust Video Matting (RVM)** or **SAM2 Video Predictor** over single-frame thresholding so hair/cap edges never chatter between frames.
   - Apply **1px edge feather + color decontamination (spill suppression)** on the foreground edge so dark room pixels never leave a black halo on bright cream backgrounds (`Screenplay`, `Sketch words`, `Day dial`).
3. **Word-Level Transcript (`words.json`)**: Run Whisper with word timestamps so `Screenplay page` highlighters, `Prompt bar` typing, `Checklist HUD` switches, and `Voice note` EQ cuts land frame-accurately (`±1 frame`) on spoken trigger words.

---

## 3. Code Blueprints for High-Impact Signature Effects

### A. True 3D Z-Wrap (`#35 Orbit ring`) — Deterministic Per-Frame Split
```tsx
// Remotion / Canvas / Three.js deterministic 3D orbital text split by Z-depth
const chars = "ORBIT RING · ORBIT RING · ".split("");
const renderHalf = (pass: "back" | "front") =>
  chars.map((ch, i) => {
    const theta = (i / chars.length) * Math.PI * 2 + frame * 0.09;
    const z = Math.sin(theta);
    if ((pass === "back" && z >= 0) || (pass === "front" && z < 0)) return null;
    const x = Math.cos(theta) * radiusX;
    const y = Math.sin(theta) * radiusY * Math.sin(tiltRad);
    const persp = 1 / (1 - z * 0.28);
    return (
      <span key={i} style={{
        position: "absolute",
        transform: `translate(${cx + x * persp}px, ${cy + y * persp}px) scale(${persp})`,
        opacity: z < 0 ? 0.42 : 0.98,
        fontFamily: "'Instrument Serif', serif",
        color: "#FBFDFB",
      }}>{ch}</span>
    );
  });
// Composite order: <BaseVideo /> -> {renderHalf("back")} -> <RotoscopedSpeaker /> -> {renderHalf("front")}
```

### B. 3D Isometric Stack (`#39 Layer explode`) — CSS 3D / Three.js
```tsx
// Smoothly animate progress p in [0..1] (hold -> explode -> snap back)
const rotY = -32 * p; // degrees
const rotX = 5 * p;
// Place each layer inside a `transformStyle: 'preserve-3d'` stage with `perspective: 1100px`:
// Plane 1 (BG):       translateZ(${-240 * p}px)
// Plane 2 (Title):    translateZ(${-120 * p}px)
// Plane 3 (Subject):  translateZ(0px)
// Plane 4 (HUD):      translateZ(${+140 * p}px)
// Wireframe border:   rgba(255, 255, 255, 0.28 * p)
```

### C. Anime Sakuga Impact Frame (`#46 Impact frame`) — OpenCV / GLSL Recipe
```python
def render_impact_frame(frame_bgr, local_f_idx: int):
    # Verified 24-frame inversion schedule: 2f INV, 2f POS, 2f INV, 8f POS, 2f INV, 8f POS
    inverted = local_f_idx in (0, 1, 4, 5, 14, 15)
    gray = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2GRAY)
    # Crisp 1-bit manga ink via adaptive threshold + bold Sobel edge ink
    ink = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                                cv2.THRESH_BINARY, 15, 6)
    # Re-seed radial manga beta-flash speed lines every 2 frames (15fps boil)
    seed = local_f_idx // 2
    canvas = draw_radial_beta_flash(ink, seed=seed)
    draw_bold_bottom_text(canvas, "IMPACT")
    return (255 - canvas) if inverted else canvas
```

### D. Wind Particle Disintegration (`#50 Blow away`) — Deterministic CPU-Safe Particle Integrator
```python
# Per-frame deterministic particle sweep across subject alpha matte:
# 1. Define diagonal dissolve frontier: d(x, y) = 0.72 * (x / W) + 0.68 * (1 - y / H) + 0.14 * perlin_noise(x, y)
# 2. Alive subject pixels: alpha_mask & (d > sweep_progress)
# 3. Newly dissolved band (sweep_progress - band < d <= sweep_progress): spawn particles with (x, y, rgb)
# 4. Step all particles:
#    vx += wind_ax + curl_x(x, y, t)   # strong right-upward wind (+vx, -vy)
#    vy += wind_ay + curl_y(x, y, t)
#    alpha *= 0.90
# 5. Composite: clean_plate_empty_chair -> surviving_subject -> drifting_particles
```

### E. Diagonal Shear Cut (`#41 Blade slice`)
- Define diagonal cut line `y = m * x + b` (`angle ≈ -16°` passing across bridge of nose/eyes).
- Create `mask_top = (Y < m*X + b)` and `mask_bot = ~mask_top`.
- Ease displacement `s(t)` (`0 → 34px → 0`): shift `top_half` by `(+s*cos θ, -s*sin θ)` and `bottom_half` by `(-s*cos θ, +s*sin θ)` over a dark `#090C0A` seam background, and stroke a `1.5px` `#FBFDFB` blade hairline during frames `0..2`.

### F. Voice Note Audio Filter (`#45 Voice note`)
```bash
# FFmpeg / SciPy bandpass EQ applied strictly to [t_start, t_end] on voice track:
-af "highpass=f=320:poles=2,lowpass=f=3400:poles=2,equalizer=f=1400:t=q:w=1.5:g=4,acompressor=threshold=-18dB:ratio=6:attack=5:release=60"
```

---

## 4. EffectCraft + FilmCraft Headless CPU-Safe Pipeline Notes

When executing in Windows using portable **EffectCraft** (`effectcraft-cli.exe`) and **FilmCraft** (`filmcraft-cli.exe`):
1. **CPU-Safe Strict Mode**: Run `effectcraft-cli.exe` **WITHOUT `--gpu`**, and `filmcraft-cli.exe export` **WITH `--gpu-rendering off`**. Never launch desktop GUI windows (`effectcraft.exe` / `filmcraft.exe`).
2. **EffectCraft CLI Syntax**:
   - `effectcraft-cli --project scene.ecproj render --out clip.mp4 --format h264`
   - `effectcraft-cli --project scene.ecproj render-frame --time 1.25 --out preview.png`
3. **FilmCraft JSONL Assembly Syntax** (write UTF-8 without BOM, one JSON object per line using `"id"`):
   ```jsonl
   {"id":"file.import","params":{"paths":["C:/path/clip1.mp4","C:/path/master_audio.wav"]}}
   {"id":"file.newSequence","params":{"name":"Master_30fps","width":1080,"height":1920,"fps":30.0,"sampleRate":44100}}
   {"id":"playhead.start","params":{}}
   {"id":"clip.automateToSequence","params":{"items":[1],"method":"overwrite","overlapFrames":0,"videoTransition":false,"audioTransition":false,"ignoreAudio":true}}
   {"id":"playhead.start","params":{}}
   {"id":"clip.automateToSequence","params":{"items":[2],"method":"overwrite","overlapFrames":0,"videoTransition":false,"audioTransition":false}}
   ```
   Export positional output path:
   `filmcraft-cli --project master.fcproj export "C:/path/FINAL.mp4" --format h264 --gpu-rendering off`
