# Catalog 03 — Video 3 (`#31–#50`): Segmentation, 3D Space, Shaders, Anime & Particles

Source analyzed: `VID_20261119_053511.mp4` (`30.000fps`, `781 frames`, `26.033s`, inner video canvas isolated per Rule #16).
These 20 effects represent the **advanced VFX tier**: nearly all rely on **real-time foreground person segmentation (`RVM`/`SAM2`) + static clean-plate background** so the speaker can be dragged, cloned, wrapped in 3D text, transformed into live code/engraving/manga ink, sheared apart, and disintegrated into drifting wind particles!

---

## `#31` Live cursor (`00.00s – 01.25s` | `f000 – f038`)
> *Creator's own caption in Press Front: "A cursor named Claude moves the man."*
- **Prerequisites**: Rotoscoped foreground speaker layer + static empty-room clean plate behind him.
- **Choreography**:
  1. `00.05s–00.40s`: A white macOS/Figma pointer cursor with an attached forest-green name pill (**`Claude`**) glides in and marquee-drags a thin brass-cream selection bounding box (`#BDAB6A`) around the speaker, showing a live floating dimension pill at top center (`299 × 457`) and 8 tiny white square transform handles on the corners/edges.
  2. `00.55s–1.10s`: Cursor grabs the speaker inside the box and physically **drags him left and right across the static room**! A razor-thin **Figma magenta vertical center snap guide (`#D946EF`)** flashes when he crosses canvas center, before releasing him cleanly into place.
- **SFX**: Mouse click-down (`pop-soft`), gentle hover slide, magnetic snap click, and mouse-up release.

## `#32` Clone row (`01.50s – 02.35s` | `f045 – f071`)
> *Creator's caption: "Six more, all talking."*
- **Choreography**:
  - Foreground speaker cutout duplicates symmetrically behind himself in **3 staggered depth waves** (`2 clones` @ `01.50s` → `4 clones` @ `01.75s` → `6 clones` @ `02.00s`), fanned outward along a receding perspective V-line (`left` and `right`).
  - **Depth Realism**: Each receding clone pair decreases smoothly in scale (`82% → 68% → 56%`), shifts slightly upward to match eye-level perspective horizon, and receives progressive atmospheric shadow dimming (`brightness 80% → 62% → 48%`) so the front hero speaker stays razor-prominent! All 7 versions keep talking in sync (or with a `1–2f` micro-echo delay).
- **SFX**: 3 staggered escalating pop/whoosh hits as each clone pair bursts outward.

## `#33` Day dial (`02.50s – 03.50s` | `f075 – f105`)
> *Creator's caption: "The head is the hub, the room a printed clock face."*
- **Layer Stack**: Clean background -> Giant radial printed cream rotary wheel (`#F2EADD`, fine black radial divider spokes, bold serif numbers `1..12`, curved italic `day` labels + subtle halftone/paper texture) centered directly behind the speaker's head -> Foreground rotoscoped speaker cutout!
- **Motion**:
  - `02.50s–02.95s`: The clock dial reveals via an animated **clockwise radial clock-wipe mask (`0° → 360°`)** sweeping around the speaker's head!
  - `02.95s–03.40s`: The entire printed dial rotates continuously behind him (`~45°/sec`) with mechanical escapement ticks before radial-wiping out cleanly.
- **SFX**: Crisp clockwork ratchet/tick burst (`gear-turn`).

## `#34` Predict keys (`03.75s – 04.55s` | `f112 – f137`)
> *Creator's caption: "A keyboard types the name..."*
- **UI Anatomy**: Floating bottom-overlay **dark forest-green & cream iOS/mobile predictive keyboard** (`border-radius: 14px`):
  - **Input Bar**: `Predict |` → `Predict key` → `Predict keys` (newly accepted predictive word highlights briefly in Brass Gold `#BDAB6A`) + circular cream `↑` send button.
  - **Predictive Suggestion Strip** (3 rounded cream pills): dynamically updates word candidates live (`the | your | what` → `key | keys | keyboard` → `· | orbit | ·`)—even foreshadowing the NEXT effect (`orbit`)!
  - **QWERTY Key Rows**: Cream rounded keycaps (`q w e r t y u i o p`...) where each tapped key flashes inverted dark-green/gold for `2f`!
- **SFX**: Rapid iPhone keyboard tap clicks (`nf-typing`) + soft predictive-select pop.

## `#35` Orbit ring (`04.75s – 05.55s` | `f142 – f167`)
- **True 3D Z-Depth Text Wrap**:
  - A circular ring of tracked uppercase editorial serif text (`ORBIT RING · ORBIT RING ·`) orbits smoothly around the speaker's neck/head along a tilted 3D ellipse (`tiltX ~14°`, `radiusX ~260px`, `radiusZ ~220px`).
  - **Occlusion Split (CRITICAL)**: Split the 3D ring into two render passes using each character's instantaneous `z = sin(angle)` coordinate:
    - **Back Half (`z < 0`)**: Drawn *behind* the rotoscoped speaker cutout, slightly smaller (`perspective scale`) and dimmed (`opacity: 0.45`).
    - **Front Half (`z >= 0`)**: Drawn *in front of* the rotoscoped speaker cutout, bright crisp cream-white (`#FBFDFB`) and larger (`scale 1.0 → 1.2`).
- **SFX**: Subtle Doppler stereo orbital whoosh panning left-to-right.

## `#36` Code body (`05.75s – 06.70s` | `f172 – f201`)
- **Two-Stage Live Code-Portrait Shader**:
  - **Stage A (`05.75s–06.10s`)**: Real scrolling syntax-highlighted monospace source code (literally the project's SFX/motion config code!) renders **clipped strictly inside the speaker's alpha silhouette**, with a soft horizontal phosphor glow scanning down his body.
  - **Stage B (`06.15s–06.65s`)**: Instant snap into a **real-time colorized ASCII-art mosaic portrait**! Every `6×8 px` cell inside the speaker's silhouette samples the live frame's luminance + RGB hue and draws a corresponding density character (`@ # % & * + = : .`), tinted cream on hat/face and rich crimson/burgundy on hoodie, updating live at `15–30fps` while he talks!
- **SFX**: Digital telemetry burst + matrix/terminal data chatter.

## `#37` Post wall (`06.75s – 07.55s` | `f202 – f227`)
- **Background Contribution Heatmap Wall**:
  - Mounted *behind* the rotoscoped speaker (`Z < 0`) across the dark background wall: a massive GitHub-style square grid (`~24 columns × 10 rows`, subtle dark borders).
  - Starts at `06.75s` empty/dark with tiny muted monospace label `□ NO DATA`.
  - From `07.00s–07.50s`, square tiles cascade rapidly into glowing **archival cream (`#F2EADD`), brass gold (`#BDAB6A`), olive, and emerald green** heatmap cells sweeping top-to-bottom across the entire background wall behind his moving silhouette!
- **SFX**: Rapid sparkling marimba/UI tick cascade.

## `#38` Letter dive (`07.75s – 08.55s` | `f232 – f257`)
- **Inverted Track-Matte Portal Zoom**:
  1. `07.75s`: Hard flash to solid warm archival cream (`#F2EADD`).
  2. `07.95s`: Gigantic crisp lowercase serif word **`dive.`** fills the entire frame width—acting as an **Alpha Knockout Window** so the live talking video plays *inside* the letter shapes!
  3. `08.15s–08.50s`: Camera rockets exponentially (`exponential ease-in`, `scale 1.0 → 16.0`) straight into the vertical stem of the letter **`i`** (aligned directly over the speaker's eye/face!), bursting seamlessly back into the full-frame live video!
- **SFX**: Dramatic diving sub-whoosh (`whoosh-cinematic`) peaking right as the camera passes through the letter portal!

## `*` Comment drop (`08.75s – 12.75s` | `f262 – f382`)
- Shared mid-roll CTA sequence (same architecture as Catalog 01 `#11`), shown as an unnumbered dot item `• Comment drop` in the right checklist HUD with bold stacked white bottom pills (`Comment EDIT` / `to get access to these` / `+ 40 more effects`).

## `#39` Layer explode (`13.00s – 14.00s` | `f390 – f420`)
> *Creator's caption: "The frame in its real sheets."*
- **True 3D Perspective Layer Stack Breakdown**:
  - Flat 2D video smoothly rotates in 3D camera space (`rotateY: 0° → -32°`, `rotateX: 0° → 5°`, `perspective: 1100px`) over a pure void-black studio backdrop (`#050806`), physically separating the video's constituent layers along the Z-axis with thin crisp translucent wireframe outlines (`1px solid rgba(255,255,255,0.28)`):
    1. **Plane 1 (Rearmost `Z = -240px`)**: Room background plate
    2. **Plane 2 (`Z = -120px`)**: Giant editorial serif title plane **`layer`** / **`explode`**
    3. **Plane 3 (`Z = 0px`)**: Rotoscoped foreground speaker cutout (still talking live!)
    4. **Plane 4 (Frontmost `Z = +140px`)**: Right-hand green `IN THIS VIDEO` Checklist HUD panel
    5. **Floor Plane (Bottom `Y = +260px`)**: Live animated **white & coral-red audio waveform oscilloscope strip** floating in 3D perspective beneath the planes!
  - At `13.85s–14.00s`, all planes snap tightly back to `Z = 0`, `rotateY = 0°` into seamless 2D live video!
- **SFX**: Deep resonant sci-fi mechanical unfold + snap-back whoosh.

## `#40` Sketch words (`14.25s – 15.20s` | `f428 – f456`)
> *Creator's caption: "One word drawn in pencil."*
- **Two-Stage Archival Pencil Reveal Behind Subject**:
  - Background swaps cleanly to warm textured sketch paper (`#F2EADD`) behind the rotoscoped foreground speaker.
  - **Stage 1 (`14.40s–14.65s`)**: Giant uppercase/lowercase editorial serif **`words`** draws its fine **charcoal graphite outline** stroke-by-stroke across the upper canvas behind his cap.
  - **Stage 2 (`14.68s–15.10s`)**: Animated **diagonal crimson-burgundy cross-hatch pencil shading (`#7B313C`)** scribbles rapidly inside the letter contours with boiling pencil grain (`12fps` on-2s texture boil) before snapping back to live room!
- **SFX**: Authentic pencil-on-paper scratch & rapid cross-hatch shading strokes.

## `#41` Blade slice (`15.50s – 16.25s` | `f465 – f488`)
> *Creator's caption: "One white hairline, two halves slide apart, still talking."*
- **Diagonal Shear Cut VFX**:
  1. `15.58s`: A razor-sharp `1.5px` pure-white diagonal slash line (`~16°` upward-right angle across the speaker's bridge of nose/eyes) flashes across the frame (`width 0% → 100%` in `2f`).
  2. `15.62s–15.92s`: Using two complementary diagonal polygon masks (Upper Half vs Lower Half), the **upper half of the frame slides diagonally right-up (`+32px, -9px`)** while the **lower half slides diagonally left-down (`-32px, +9px`)** along the cut angle—revealing a dark gap along the seam while **BOTH halves continue playing live video & talking**!
  3. `15.95s–16.10s`: Both halves snap sharply back into seamless alignment (`spring overshoot 2f`).
- **SFX**: Metallic katana/blade unsheathe slash (`sharp-slice`) peaked exactly on `15.58s` + magnetic snap click on rejoin.

## `#42` Head stack (`16.45s – 17.30s` | `f494 – f519`)
- **Face/Pose-Tracked Rigid Physics Stacking**:
  - Requires live 2D tracking points on **(a) Top of Speaker's Cap** and **(b) Speaker's Right Shoulder**.
  - Cutout cream newspaper/label strips (`Press front`, `Blade slice`, `Orbit ring` on head; `Day dial`, `Dolly zoom`, `Voice note` on right shoulder) drop sequentially from the top edge (`stagger: 4f`) and **bounce/stack directly onto his moving cap and shoulder colliders**!
  - At `17.20s`, as the speaker tilts/gestures, the collider constraint releases and the entire stack topples and tumbles off-screen with motion blur!
- **SFX**: Rapid crisp cardboard/block tap clicks (`pop-soft`) on each landed strip + tumbling scatter.

## `#43` Rack focus (`17.45s – 18.30s` | `f524 – f549`)
- **Post-Production Optical Depth-of-Field Pull**:
  - Splits frame cleanly into **Foreground Subject Matte** and **Clean-Plate Background**.
  - `17.45s–17.75s`: Background holds deep cinema lens bokeh (`Gaussian/Lens Blur radius: 18px`) while speaker is razor-sharp (`0px`).
  - `17.75s–18.05s`: Smooth S-curve focus pull **inverts focal plane**: Foreground speaker blurs heavily (`radius: 0 → 16px`, subtle breathing `scale 1.0 → 1.015` to mimic real focus breathing!) while the background room/framed photo snaps razor-sharp (`radius: 18px → 0px`)!
  - `18.05s–18.30s`: Pulls crisply back to foreground speaker.
- **SFX**: Subtle follow-focus lens motor whirr (`gear-turn` low-passed).

## `#44` Banknote (`18.45s – 19.35s` | `f554 – f581`)
- **Full-Screen Intaglio Currency Engraving Transformation**:
  - Full-frame vintage US-Treasury sage-green & cream engraved banknote plate (`#DCE1D4` paper + `#3A4C3E` dark-green guilloché geometric border lathe lines, ornate side rosettes, and circular seal `AI VIDEO EDITING MASTER · HUNDRED`).
  - **Center Oval Cameo**: The **live talking speaker** is processed in real time through a **monochrome engraved intaglio line-art shader** (horizontal/contour engraving lines + high-contrast stipple ink in `#223026`) so his live moving face looks genuinely printed on currency!
  - **Bottom Live Odometer**: Crisp condensed serif serial/value counter rolls rapidly upward inside the bottom scroll box (`17` → `174.95` → `174.953.`)!
- **SFX**: Crisp paper bill snap + mechanical cash-register / odometer clicking roll.

## `#45` Voice note (`19.55s – 20.25s` | `f587 – f608`)
- **Minimal Visual Pill + Live Telephone/Voice-Memo Audio Transform**:
  - **Visual**: Clean warm-cream floating pill badge (`Voice note`) slides cleanly across the top edge of the frame (`x: right → center-left`, `border-radius: 10px`, crisp dark ink text) while subtly dimming/framing the top margin.
  - **Audio (THE STAR OF THIS EFFECT)**: For the exact `0.70s` window (`19.55s–20.25s`), the speaker's studio microphone voiceover switches instantaneously to an **authentic iPhone Voice Memo / Lo-Fi Radio Bandpass EQ**:
    - High-Pass Filter `320 Hz` (`18 dB/oct`), Low-Pass Filter `3400 Hz` (`18 dB/oct`), slight mid-nasal bump `+4 dB @ 1.4 kHz`, light tape/compression crunch (`ratio 6:1`), then hard-cuts right back to full-bandwidth studio voice!
- **SFX**: iOS Voice Memo record-start beep (`pop-soft` sine ping `1050 Hz`) at entry.

## `#46` Impact frame (`20.30s – 21.10s` | `f609 – f633`)
- **Authentic Anime Sakuga High-Contrast Impact Frame** *(Frame-exact measured cadence: `24 frames` @ `30fps`)*:
  - **Visual Shader**:
    1. Live speaker converted to **1-bit crisp manga ink silhouette** (adaptive local edge ink + high-contrast threshold, zero grey midtones).
    2. **Radial Manga Beta-Flash Speed Lines** radiating from behind the speaker's head—re-seeded/rotated every `2 frames` (`15fps` hand-drawn boil!).
    3. Gigantic bold condensed **`IMPACT`** slammed tight along the bottom edge (partially cropped at baseline for maximum kinetic weight).
  - **Exact Verified Inversion Flicker Cadence** (measured from pixel luminance):
    - `f00–f01` (`2f`): **NEGATIVE INVERT** (Pure black bg `#000`, stark white chalk ink & white speed lines)
    - `f02–f03` (`2f`): **POSITIVE** (Pure white bg `#FFF`, stark black ink & black speed lines)
    - `f04–f05` (`2f`): **NEGATIVE INVERT**
    - `f06–f13` (`8f`): **POSITIVE** hold with 2-frame speed-line boil
    - `f14–f15` (`2f`): **NEGATIVE INVERT** flash
    - `f16–f23` (`8f`): **POSITIVE** climax hold → **HARD CUT** to full-color live video!
- **SFX**: Massive anime bass-drop sub distortion (`hf-impact-bass-1` + crunchy high-end crack).

## `#47` Dolly zoom (`21.45s – 22.55s` | `f644 – f677`)
- **Post-Production Hitchcock / Vertigo Counter-Zoom**:
  - Requires **Clean-Plate Background** + **Foreground Rotoscoped Speaker** split.
  - **Counter-Scale Formula**:
    - Background Room Layer: Smoothly scales **UP** aggressively (`scale: 1.00 → 1.48`, subtle `ease-in-out-cubic`), pulling the framed wall art & lamp dramatically closer.
    - Foreground Speaker Layer: Simultaneously scales **DOWN** gently (`scale: 1.00 → 0.91`), keeping the speaker's head visually anchored in place while the room warps spatially around him!
- **SFX**: Tension-building low bass riser swell (`whoosh-cinematic` pitched low).

## `#48` Press front (`22.75s – 23.75s` | `f682 – f712`)
- **Full-Screen Vintage Broadsheet Newspaper Front Page**:
  - Archival newsprint canvas (`#F2EADD` with warm aged paper grain & subtle center fold crease).
  - **Masthead**: Massive tall condensed serif **`20 VIDEO EFFECTS`** + italic serif deck **`in 20 seconds, built by Claude.`** separated by double editorial hairline rules (`2px` + `1px`).
  - **3-Column Layout**:
    - Left & Right Columns: Authentic justified micro-editorial serif copy (`The List BY JUSTYN BERKOVITS`, `The ask`, `The rest`) with drop caps and crisp column divider hairlines.
    - **Center Live Halftone Photo**: Rectangular framed black-and-white **halftone-dot newsprint shader** displaying the LIVE talking speaker inside the front-page photo box!
- **SFX**: Crisp newspaper snap/unfold sound (`shutter-click` + paper rustle).

## `#49` Paper tear (`23.75s – 24.25s` | `f712 – f728`)
- **Tactile Center Rip Transition**:
  - Directly tears the `Press front` newspaper straight down the center vertical seam!
  - **Realism Details (Zero Flat-Cut Look)**:
    - Procedurally generated **jagged irregular vertical rip path** (never a straight geometric line!).
    - **White Fibrous Torn-Paper Edge Bevel (`6–10px` irregular deckled inner rim)** exposed along BOTH torn inner edges.
    - **Dynamic Cast Drop Shadow (`rgba(0,0,0,0.45)`, `blur 14px`)** falling onto the full-color live speaker video revealed directly beneath the parting paper halves!
    - Left & right torn halves rotate slightly outward (`-4°` / `+4°`) and accelerate apart horizontally (`ease-in-cubic`) in `~12 frames` (`0.40s`)!
- **SFX**: Visceral tactile thick-paper rip (`sharp-slice` + crisp paper-tear foley).

## `#50` Blow away (`24.55s – 26.03s` | `f737 – f781`) — *Ultimate Finale Exit*
- **Directional Wind Particle Disintegration (Revealing Empty Chair Clean Plate)**:
  - **Prerequisites**: Rotoscoped foreground speaker + completely empty chair/room clean plate underneath.
  - **Disintegration Sweep (`24.65s–25.45s`, `24 frames`)**:
    1. A soft-edged noise-modulated **dissolve wipe mask** sweeps diagonally across the speaker's alpha matte from **lower-left torso/hands → chest → shoulders → face & cap (top-right)**.
    2. Along the active dissolve frontier, sample pixel colors directly from the speaker's hoodie, skin, and cap and emit **15,000–40,000 micro-ash/dust particles (`1px–3px`)**!
    3. Every emitted particle inherits a **curling directional wind force (`vx > 0`, `vy < 0`, Perlin curl-noise turbulence)** with gradual opacity fade (`life: 0.35s–0.65s`), sweeping the entire speaker away off the upper-right edge!
  - **Final Hold (`25.50s–26.03s`)**: Pure **empty leather chair in the silent green room** (`clean_plate`), holding cleanly for `0.5s` as the mic drops!
- **SFX**: Ethereal wind-gust sand/ash disintegration swoosh (`wind-dissolve`) fading smoothly into clean room silence.
