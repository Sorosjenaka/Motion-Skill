# V3 Production-Hardened Recipe — `amber-punk-scrapbook-hiphop-fx` (1920×1080 @ 60fps)

Distilled directly from the verified Zero-Defect V3 master (`Optimum_AmberPunk_4Squad_16x9_60fps_MASTER.mp4`, `1920×1080`, `60.0 fps`, `1,005 frames`, `16.750s`, `-15.1 dB` mean / `-1.3 dB` peak, `SHA256: DBB210B9EAD22C267B81470587668DA753183A6106DE8C1CECE96D9D6C0DC9F7`).

## 1. Verified Reference Source Modules (Remotion)
- **Timeline Config**: `D:\Video Experiment\shortform-9x16-studio\src\config\amberPunkSquadTimeline.ts`
- **Core Visual Modules**: `D:\Video Experiment\shortform-9x16-studio\src\components\amber\AmberPunkModules.tsx`
- **Master Composition**: `D:\Video Experiment\shortform-9x16-studio\src\compositions\OptimumAmberPunk4Squad16x9.tsx`
- **60fps AE Camera Rig**: `D:\Video Experiment\shortform-9x16-studio\src\components\ios\IosCameraAndKineticRig.tsx` (`useIosCamera`)

## 2. Exact Anti-Defect Geometry & Camera Formulas

### A. Organic Intro Brush Wipe (`SprayPaintSweep variant="introWipe"`)
- **Bug prevented**: Moving a fixed-width polygon left-to-right leaves a straight vertical left edge cutting 63% of the frame at `f15` / `f420`.
- **Verified Fix**: Draw the wavy organic paint edge on the **LEFT** (`x = -120..+130`) and extend the right fill to `x = 2400`, then translate `edgeX` from `-120` to `2120` over `12` frames (`0.20s`).

### B. Beat 2 & 9 Mugshot Centerpiece (`Beat2Mugshot`)
- **Bug prevented**: Floating bottom thigh crop & head occluding secondary sub-word.
- **Verified Fix**:
  - Anchor mugshot container strictly at `bottom: -36`, `transformOrigin: '50% 100%'`, clamping vertical bounce to `Math.max(0, interpolate(heroPop, [0, 1], [180, 0]))`.
  - Place secondary sub-word (`MUMP2P` / `GALOIS`) as an unoccluded tilted black-on-chalk ribbon at `bottom: 34, zIndex: 42` cleanly beneath the mugshot placard (`OPT-01` / `FLSH-99`).

### C. Beat 3→4 & 10→11 Continuous Torn-Paper Artboard (`Beat3And4TornArtboard`)
- **Bug prevented**: Left-edge clipping of skewed maroon blocks (`SWAGGING` → `GGING`) & low-contrast dark header over the dark torn right panel.
- **Verified Fix**:
  - Artboard: `width: 2880`, `left: -480` (viewport `[0..1920]` = artboard `[480 - cam.x .. 2400 - cam.x]`).
  - Skewed blocks stack at `left: 715, top: 200` (`fontSize: 124 / 122 / 148`).
  - Jagged vertical chalk-white torn seam (`TornPaperVerticalSeam`) at `xOffset: 1530`; full-height hero at `left: 2015, height: 895`.
  - Camera keyframes: `f0: x=230` → `f22: x=165` → `f54: x=95` → `f74: x=-135` → `f112: x=-155` (`artboard 635..2555` → left blocks start at `+80px` inside viewport!).
  - Pass `rightLight={localFrame >= 52}` to `MicroEditorialHeader` so top-right telemetry switches to crisp chalk-white over the charcoal right panel.

### D. Beat 5 & 12 Duo → Giant Black Serif Wall (`Beat5DuoToSerifWall`)
- **Bug prevented**: Next-wall black band peeking 8–10% into right edge before pan AND duo character arm/head sliced on left edge after pan.
- **Verified Fix**:
  - Artboard: **`width: 4200`, `left: -1140`**.
  - Zone A (Duo Sticker): centered at artboard `x = 1040` (`left = 810` & `1275`), viewed at `cam.x = +1060` (viewport shows `80..2000`; Zone B starts at `2200` → **0px peek**).
  - Zone B (Giant Black Serif Wall + Black Band + Doodles): spans artboard `2200..4120` (`width: 1920`), viewed at `cam.x = -1055 → -1075` (viewport shows `2195..4115`; Zone A ends at `~1650` → **0px sliced character**).
  - Dynamic serif sizing: `serifWord.length > 7 ? 248 : serifWord.length > 5 ? 295 : 355`.

### E. Beat 6 & 13 Black 3-Row Tilted Filmstrip (`Beat6BlackFilmstrip`)
- **Bug prevented**: Top-edge slicing of stencil badge and character hat tip at `1.08×` zoom.
- **Verified Fix**: Cap settle zoom at `1.05×`, place stencil badge at `left: 108, top: 146`, size popping foreground hero to `height: 770` (solo) or `690 / 770` (duo) at `bottom: 26–34`.

### F. Beat 7 & 14 Reticle Void Slam (`ReticleVoidWordSlam`)
- **Bug prevented**: Empty frame 0 brackets (`textOpacity = 0`) and bottom-left micro-text colliding with bottom-left corner bracket (`bracketPad = 135`).
- **Verified Fix**: Set `textOpacity = 1` from `localFrame = 0`, dynamic display font `word.length > 7 ? 228 : word.length > 6 ? 258 : 310`, place micro-lines safely inside reticle at `left: 166, bottom: 154`.

### G. Outro `#15` (`AmberBlackoutSignOff`)
- **Timing**: `0..6f` (`0.10s`) dramatic blackout breath → `6..136f` (`2.17s`) glowing amber 3D emblem (NO square box!) + wide-tracked wordmark with glyph-clipped AE CC Light Sweep (`WebkitBackgroundClip: 'text'`) + official URL → `136..168f` smooth fade → `168..183f` (`0.25s`) closing breath.

## 3. Zero-Meta Copy Enforcement Checklist (Pre-Render Grep)
Before running a final render, grep all composition & module `.tsx` files to guarantee **0 matches** in rendered JSX for:
`60FPS|SCRAPBOOK|139\.7|BPM|ISSUE|CYCLE 0|BEAT 0|STATIC|EDITION|ZINE|REMIX|FINAL SLAM|35MM`

## 4. Subprocess-Isolated Windows Neural Matting Pattern
Always isolate `birefnet-general-lite` to 1 image per short-lived Python subprocess on Windows CPU:
```python
sess_opts = ort.SessionOptions()
sess_opts.intra_op_num_threads = 2
sess_opts.inter_op_num_threads = 1
sess_opts.enable_mem_pattern = False
sess_opts.enable_cpu_mem_arena = False
```
Resize inputs to `max(w, h) <= 1200`, run `rembg.remove`, erode ultra-thin studio gray halo (`0.35 * MinFilter(3) + 0.65 * alpha`), un-premultiply RGB edge pixels against studio `#EAEAEA`, and crop tightly with `2%` clean padding.

## 5. Audio Mix Standard (`139.7 BPM` F Major)
- 8 bars (`0.00–13.70s`) of Fmaj7 → Dm7 → Bbmaj7 → C9sus hip-hop swagger with tuned 808 glides, crisp swung 16th hats, trap bar-turn rolls, and frame-locked SFX:
  - Spray burst (`0.00s, 5.15s, 6.80s, 12.00s`)
  - 35mm camera mugshot flash (`0.90s, 7.75s`)
  - Paper tear rips (`1.65s, 2.65s, 8.50s, 9.50s`)
  - Whip whoosh (`3.50s, 10.30s`)
  - Reticle lock + 808 impact (`6.15s, 13.00s`)
  - Resonant sub-decay + warm chord chime (`13.70s, 14.00s`), smooth fade-out `15.10–16.60s`.
- Loudness target: **`-15.0 dB` mean / `-1.2 dB` true-peak ceiling** (`0` clipping).
