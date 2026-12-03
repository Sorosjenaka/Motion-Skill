# Catalog 02 — Video 2 (`#21–#30` + 8 Shared Upgrades): Kinetic Hooks, Color Grading & Social

Source analyzed: `Justyn_The_AI_Guy_video_no_watermark.mp4` (`576×1024`, `30.000fps`, `615 frames`, `20.500s`).
Contains **10 brand-new unique effects (`#21–#30`)** plus **8 refined variants** of modular effects from Catalog 01 (`Prompt bar`, `Icon strike`, `NLE timeline`, `Jiggle delete`, `Film look`, `Playing grid`, `Video card`, `Comment drop`).

---

## `#21` Kinetic hook (`00.00s – 01.00s` | `f000 – f030`)
- **Opener-to-Depth Transition**:
  - `00.00s–00.20s`: Opening headline `18 effects.` / `20 seconds.` (editorial serif) smoothly shrinks & floats upward (`scale 1.0 -> 0.55`, `y: 12% -> 4%`) to become a subtle top header.
  - `00.25s–00.85s`: Ultra-bold heavy uppercase geometric sans-serif **`KINETIC`** / **`HOOK`** (pure white `#FBFDFB`, tight `-0.04em` tracking) stamps in **BEHIND the rotoscoped speaker's head** (`K.` -> `KINETIC / HOOK`) with punchy overshoot (`scale 1.15 -> 1.0`).
- **SFX**: Heavy sub-hit (`hf-impact-bass-1`) + fast kinetic whip (`whoosh-cinematic`).

## `#22` Gravity drop (`01.00s – 02.00s` | `f030 – f060`)
- **Two-Part Depth Typography + Gravitational Exit**:
  - **Entry (`01.20s–01.60s`)**: Small italic brass-gold serif `gravity` fades in above center; underneath it (placed **behind speaker's head via depth matte**), giant tall editorial serif letters **`D`**, **`R`**, **`O`**, **`P`** drop down individually from top edge (`stagger: 2f`), landing with realistic elastic floor bounce (`damping: 14`).
  - **Exit (`01.85s–02.05s`)**: The invisible floor releases—individual letters (`D`, `R`, `O`, `P`) detach sequentially with slight tilt (`±6°`) and accelerate straight down out of frame under gravity (`y += 0.5 * g * t²`)!
- **SFX**: Descending boing/thud bounces on entry + crisp drop whoosh on plunge.

## `#23` Giant captions (`02.25s – 03.00s` | `f068 – f090`)
- **Stacked Oversized Two-Tone Pill Blocks**:
  - **Block 1 (`02.25s`)**: Deep forest-green sharp-cornered pill (`#183227`) housing gigantic heavy white sans **`GIANT`** pops in behind/above the speaker's cap (`scale 0.7 -> 1.04 -> 1.0`).
  - **Block 2 (`02.50s–02.75s`)**: `GIANT` shifts smoothly upward as Block 2 (`#183227` container, giant italic brass-gold serif **`captions.`** `#BDAB6A`) expands directly beneath it, locking into a balanced high-contrast editorial caption header!
- **SFX**: Twin punchy bass/pop hits synced to `GIANT` and `captions.`.

## `#24` Storyboard deck (`04.25s – 05.25s` | `f128 – f158`)
- **Horizontal Fan / Card Carousel Sweep**:
  - Floating across the mid-lower torso of the speaker (`y: 48%–66%`), a horizontal fanned row of **6 framed cards** sweeps swiftly right-to-left (`ease-out-expo`):
    - Card 1 (leftmost): White script/outline document preview card (`text lines + dark green header`)
    - Cards 2–6: Crisp `9:16` vertical video storyboard stills (`HUGE`, talking frames, `I DIDN'T EDIT`) framed inside clean `#F2EADD` Polaroid-style thin borders with subtle drop shadows and `2–3°` micro-fanning tilt!
- **SFX**: Tactile playing-card fan sweep (`whoosh-cinematic` short + soft paper flutter).

## `#25` File drop (`06.75s – 07.55s` | `f202 – f227`)
- **3-Step OS Drag-and-Drop Animation**:
  1. `06.75s`: Translucent deep forest-green dropzone card (`rgba(26,54,40,0.82)`, `border: 2px dashed rgba(242,234,221,0.55)`, `border-radius: 16px`) pops in upper-left displaying a `↓` download icon + `Drop raw footage`.
  2. `07.00s`: A realistic macOS Finder file drag-chip (`[thumb] D81E379D-F82D-4071-AAF2-C6E58FE3350D.MP4 | 0:21 · 25.9 MB · 1080×1920`, pure white pill with soft shadow) glides from off-screen onto the dropzone and releases!
  3. `07.25s–07.55s`: On release, the dashed outline turns solid cream, and the dropzone **morphs smoothly into a live playing vertical video preview window** stamped with a dark `RAW` pill badge at top-right and a clean white pill caption `0:21 of raw footage` anchored on the bottom edge!
- **SFX**: Drag slide whoosh + satisfying macOS drop-confirm chime (`neon-ding`).

## `#26` Grade slider (`10.25s – 11.00s` | `f308 – f330`)
- **Interactive Before / After Split-Screen Color Wipe**:
  - Splits the entire full-screen frame vertically along an animated `x(t)` coordinate:
    - **Left Side (`BEFORE`)**: Flat, low-contrast, slightly desaturated S-Log / raw camera footage (`contrast -22%`, `saturation -35%`, lifted shadows).
    - **Right Side (`AFTER`)**: Rich warm filmic color grade (deep contrast, warm golden skin tones, crisp highlights).
  - **Divider UI**: Full-height crisp `2px` white line (`#FBFDFB`) with a centered circular dark-green handle (`#1A3628`, `< >` chevron arrows) flanked by crisp dark-green pill labels `BEFORE` (left) and `AFTER` (right).
  - **Motion**: Slider glides organically across the speaker's face (`x: 50% -> 58% -> 35% -> 100%`) so the viewer unmistakably sees the instant color transformation sweeping across skin & background!
- **SFX**: Smooth sliding fader whoosh.

## `#27` Eyedropper grade (`11.25s – 12.25s` | `f338 – f368`)
- **Live Color-Sampling & Dynamic LUT Shift**:
  - **Floating Palette Bar**: Warm cream horizontal rounded bar (`#F1EBE1`, `border-radius: 10px`) pops across lower-mid frame (`SAMPLED` tiny uppercase header on left | `GRADE ●●●` status dots on right).
  - **Animated Pipette Cursor**: A crisp white-bordered eyedropper cursor glides across 5 distinct zones of the live video (dark wall, cap, shirt, skin, jacket shadows), clicking (`scale 0.85 -> 1.0`) every `3–4 frames`!
  - **Live Swatch Population & Grade Morph**: Each click appends a rounded color square + exact monospace HEX code (`#171713`, `#B8A392`, `#CC8D8A` → `#899C8C`, `#788183`, `#949898`, `#91989F`, `#60656D`) into the bar—and simultaneously **crossfades the entire video's color grade** from warm cream into a moody cool cinematic steel-teal LUT matching the sampled swatches!
- **SFX**: 5 crisp ascending glass/UI tap pops (`pop-soft` pitched slightly upward on each sample) + subtle synth swell on grade shift.

## `#28` Title card (`13.75s – 14.75s` | `f412 – f442`)
- **Full-Screen Interstitial → Floating Framed Player Morph**:
  1. `13.75s–14.15s`: Full-screen deep forest-green matte (`#162E24`) cuts in cleanly with muted monospace timecode (`00:00:14:12` ticking live to `00:00:14:21`) centered above gigantic classic Roman editorial serif **`TITLE`**.
  2. `14.20s–14.75s`: Hard morph reveals the live speaker video **shrinking smoothly into a floating vertical phone/player window card** (`border: 6px solid #F2EADD`, `border-radius: 28px`, subtle elevation shadow, live playback scrubber `0:15 / 0:21` along its bottom) hovering over the deep forest-green matte, pausing briefly (`14.50s`), then expanding smoothly back to full-screen (`14.75s–15.00s`)!
- **SFX**: Deep cinema hit (`hf-impact-bass-1`) on title card cut + clean elastic zoom whoosh on frame shrink/expand.

## `#29` Reel feed (`16.25s – 16.75s` | `f488 – f503`)
- **Social Feed Vertical Whip-Scroll**:
  - `16.20s–16.38s`: Ultra-fast **vertical directional motion-blur whip-scroll** (`directional blur angle: 90°`, `length: 140px`, rapid vertical Y-translation cycling through 4–5 blurred reel frames in `5 frames`).
  - `16.40s–16.75s`: Hard-snaps (`overshoot bounce 2f`) onto authentic full-screen Instagram Reels UI frames—complete with top-right search icon, right-side vertical engagement stack (`Heart 9,340`, `Comment 8,923`, `Repost 135`, `Share 4,652`, `Bookmark 8,007`), bottom-left creator handle + `Follow` button, then snaps back to the live speaker!
- **SFX**: High-speed vertical thumb-swipe whoosh + snappy UI lock click.

## `#30` Comment CTA (`18.50s – 19.65s` | `f555 – f590`)
- **Compact Auto-DM Conversion Widget**:
  - **Phase 1 (`18.50s–19.05s`)**: Sleek top-anchored white rounded pill bar (`[avatar] ED|` → `EDIT` + circular green `↑` send button) types live as the speaker says *"Comment CTA"*, while clean two-line white caption pills appear at bottom (`Get all 40+ effects` / `comment EDIT below`).
  - **Phase 2 (`19.15s–19.65s`)**: On submit press, the top pill morphs into a live **two-tier DM automation thread**:
    - Top bubble: `you now | EDIT` + animated rose-pink heart pop (`#BA637C`)
    - Indented reply bubble underneath: `justyn.ai now | Sent. Check your DMs.`
- **SFX**: Crisp keystroke clicks (`nf-typing`) + bright notification chime (`neon-ding`) when `Sent. Check your DMs.` pops in!

---

## Notable Video 2 Shared-Effect Upgrades
- **`Prompt bar` (`03.50s–04.10s`)**: Adds explicit `✓ DONE` micro-label + circular checkmark morph state after submission.
- **`Comment drop` (`19.75s–20.50s`)**: Used seamlessly as a **loopable outro hook** right after `Comment CTA` so the video ends right as the giant `EDIT` drops into the comment box and the checklist footer `40+ total effects` illuminates in solid **Brass Gold `#BDAB6A`**!
