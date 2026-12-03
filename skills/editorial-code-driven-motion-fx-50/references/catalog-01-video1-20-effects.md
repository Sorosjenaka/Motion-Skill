# Catalog 01 — Video 1 (`#01–#20`): Editorial, Darkroom, UI & Film Craft

Source analyzed: `Justyn_The_AI_Guy_video_no_watermark_(1).mp4` (`576×1024`, `30.000fps`, `696 frames`, `23.200s`).

---

## `#01` Magazine cover (`00.00s – 01.00s` | `f000 – f030`)
- **Layer Stack (Back to Front)**:
  1. Live talking video base.
  2. Giant white serif masthead **`COVER`** spanning width across upper-mid frame (`font-size: ~14%` canvas height, crisp Roman serif).
  3. Foreground rotoscoped speaker cutout (speaker's hat/head occludes the center letters `V` and `E` of `COVER`!).
  4. Editorial chrome frame: thin `1px` cream inset border (`#E8E2D5`, `margin: 18px`), top tracked header `OCTOBER 2026 — THE EFFECTS ISSUE`, top-left deck (`ON THE COVER` tiny caps + `Magazine` bold sans + `cover.` serif italic), bottom-left barcode block (`OCT 2026`).
  5. At `00.70s` (`f021`): circular brass-gold seal stamp (`#BDAB6A`, `SHOT IN one TAKE`) pops in at top-right (`scale 1.4 -> 1.0`, `4f` spring).
- **SFX**: Deep sub-impact (`hf-impact-bass-1`) at `0.00s` + crisp stamp thud (`pop-soft`) on gold seal at `0.70s`.

## `#02` Knockout captions (`01.00s – 02.00s` | `f030 – f060`)
- **Two-Stage Typography Flip**:
  - **Stage A (`01.00s–01.65s`)**: Dark forest-green (`#1A3628`) solid rectangular blocks snap behind/above the speaker's head as words are spoken: Box 1 (`knockout`, white editorial serif) -> Box 2 (`captions.`, oversized white serif underneath).
  - **Stage B (`01.68s–01.95s`)**: Hard invert flip to a centered archival cream editorial poster card (`#F2EADD`, sharp `4px` radius, subtle drop shadow) with top italic `captions.` and gigantic stacked thin serif **`KNOCK`** / **`OUT`** in deep ink `#0E1411`.
- **SFX**: Double crisp shutter/pop hits (`shutter-click`) on box reveal & poster card flip.

## `#03` Live markup (`02.00s – 03.00s` | `f060 – f090`)
- **Color Shift**: Live footage instantaneously desaturates to crisp high-contrast monochrome B&W (`saturation: 0`, contrast `+12%`).
- **Animated SVG Grease-Pencil Strokes** (`stroke: #BA637C`, rough brush texture / displacement jitter, `stroke-linecap: round`):
  1. `02.08s–02.35s`: Double-loop imperfect hand-drawn circle draws (`stroke-dashoffset: 100% -> 0%`) tightly around speaker's face.
  2. `02.35s–02.65s`: Handwritten cursive **`markup`** writes out stroke-by-stroke at upper-left.
  3. `02.65s–02.85s`: Curved pointer arrow draws down from `markup` pointing directly onto the face circle.
- **SFX**: Dry marker/chalk scribble sound synchronized with stroke draw speed (`02.10s–02.80s`).

## `#04` Film look (`03.00s – 04.00s` | `f090 – f120`)
- **Optical Color Emulation**: Smooth `4f` cut from B&W into warm 35mm cinema stock grade:
  - Lifted shadow floor (`black point +6%` tinted warm olive-charcoal), rich midtone skin warmth, subtle red-orange highlight halation glow (`radius 12px`, `screen 18%`), and animated 35mm monochrome film grain overlay (`overlay 10%`, re-seeded every frame).
- **Exit Transition (`03.75s`)**: Razor-sharp `1px` pure-white horizontal scan/shutter wipe sweeps cleanly across mid-frame as next effect triggers.
- **SFX**: Subtle film-projector click + warm low whoosh (`whoosh-cinematic`).

## `#05` Jiggle delete (`04.00s – 05.00s` | `f120 – f150`)
- **UI Card Anatomy**: Warm cream rounded dock modal (`#F1EBE1`, `border-radius: 18px`, floating in lower-third):
  - Top bar: left muted uppercase `EDIT MODE`, right dynamic counter (`4 apps` -> `3 apps` -> `2 apps` -> `1 app` -> `0 apps`).
  - Content row: 4 authentic rounded-square mobile/NLE app icons (`CapCut`, `Edits`, `InShot`, `Premiere`) with caption labels underneath and tiny dark `-` minus badges on top-left corner.
- **Motion Choreography**:
  - Continuous iOS uninstall wobble (`rotate: sin(t * 28 + phase_i) * 2.5deg`).
  - Every `4–5 frames`, leftmost icon pops (`scale 1.0 -> 1.15 -> 0.0` in `3f`), remaining icons smoothly spring-slide left (`flex layout spring`), and app count decrements down to `0 apps` leaving an empty cream modal!
- **SFX**: Rapid ascending soft bubble-pops (`pop-soft` × 4) locked to each deleted app.

## `#06` Screenplay page (`05.00s – 06.00s` | `f150 – f180`)
- **Full-Screen Editorial Takeover**: Warm archival paper background (`#F2EADD`) with faint paper grain; Courier Prime 12pt dark charcoal ink (`#2A2622`), classic Hollywood industry margins:
  - Left-aligned slugline: `INT. GREEN ROOM - DAY`
  - Centered uppercase character: `JUSTYN` + parenthetical `(to camera)`
  - Dialogue block: `Film look. Jiggle delete. Screenplay page. Grid collapse.`
  - Right-aligned transition: `CUT TO:`
- **Voice-Synced Highlight**: Translucent brass-gold marker bar (`rgba(189, 171, 106, 0.55)`, `multiply` blend) sweeps smoothly left-to-right (`width: 0% -> 100%`) directly over the exact spoken phrase (`Screenplay page.`), while subtle slow camera push-in (`scale 1.00 -> 1.04`) keeps the page alive.
- **SFX**: Soft highlighter felt-tip swipe + crisp typewriter carriage click.

## `#07` Grid collapse (`06.00s – 07.00s` | `f180 – f210`)
- **3×3 Video Wall Architecture**: Full-screen deep forest-green canvas (`#162E24`) holding a `3×3` grid of 9 vertical `9:16` video tiles (`gap: 10px`, `border-radius: 10px`).
- **CRITICAL MATCH**: The **center cell (Row 2, Col 2)** is the ACTUAL LIVE SPEAKER VIDEO playing seamlessly without jumping!
- **Motion**:
  - `06.00s–06.25s`: Center live frame rapidly scales down (`1.0 -> 0.32`) revealing the surrounding 8 vibrant creator reel thumbnails snapping in radially.
  - `06.55s–07.00s`: Outer 8 cards scale/collapse outward/inward with staggered `2f` offsets while the center tile rockets back to `scale 1.0` full-screen!
- **SFX**: Layered kinetic whoosh (`whoosh-cinematic`) on zoom-out and snap-back.

## `#08` Prompt bar (`07.00s – 08.00s` | `f210 – f240`)
- **UI Chrome**: Floating warm-cream AI prompt pill (`#F8F6F0`, `border-radius: 22px`, width `~62%` anchored upper-left to avoid right Checklist HUD):
  - Top micro-label: `PROMPT` (`9px` tracked uppercase muted grey) -> switches to green `✓ SENT` (Video 1) or `✓ DONE` (Video 2) upon submit!
  - Input text: Typewriter character reveal (`prom|` -> `prompt ba|` -> `prompt bar`) with blinking `1.5px` vertical caret.
  - Right action button: Circular forest-green button (`#1A3628`) with crisp white `↑` arrow that depresses (`scale 0.88 -> 1.0`) and switches to `✓` checkmark on completion.
- **SFX**: Tactile mechanical keystroke burst (`nf-typing`) + crisp chime (`neon-ding`) on submit press.

## `#09` Contact sheet hook (`08.00s – 09.00s` | `f240 – f270`)
- **Full-Screen Darkroom Board**: Solid deep forest green (`#1B3528`), centered header `CONTACT SHEET` (tracked clean serif caps).
- **4×5 Numbered Film Grid**: 20 subtle dark-green bordered slots numbered `01` to `20` in muted sage monospace.
- **Rapid Fill Choreography**: Starting at `08.15s`, live/varied speaker thumbnails snap into slots `01` through `20` sequentially (`~1.5 frames` per thumbnail, left-to-right row by row) with miniature white film-frame registration marks!
- **Climax (`08.85s–09.00s`)**: Giant italic brass-gold serif **`HOOK`** (`#BDAB6A`) stamps right beneath `CONTACT SHEET` as slot `20` lands!
- **SFX**: Machine-gun rapid camera motor-drive shutter clicks (`shutter-click` repeated every `2f`) ending on a bold bass punch (`hf-impact-bass-1`).

## `#10` Keycaps (`09.25s – 10.00s` | `f278 – f300`)
- **2D Rigid-Body Physics Overlay**: Over live talking video, 12–15 isometric/3D beveled ivory mechanical keycaps (`#F2EEE5`, thick `#C8C2B6` bottom edge bevel, dark forest legends) spawn above top edge with randomized horizontal positions & angular velocities:
  - Authentic NLE editing legends: `J REVERSE`, `K STOP`, `L PLAY`, `space PLAY`, `⌘K CUT`, `⌘B BLADE`, `⌘Z UNDO`, `Q RIPPLE`, `B RAZOR`, `⌥ OPTION`, `⇧ SHIFT`, `=`.
  - Physics: Gravity acceleration (`~2400 px/s²`), inter-keycap collisions (Matter.js / Box2D / Verlet), bouncing off each other as they rain across the upper frame and clear past the bottom edge!
- **SFX**: Cascading mechanical keyboard clatter (`nf-typing` layered dense pops).

## `#11` Comment drop (`10.25s – 13.50s` | `f308 – f405`) — *Signature Mid-Roll CTA*
- **3-Phase Choreographed Social Interaction**:
  - **Phase 1 (`10.25s–10.65s`)**: Giant bold white uppercase **`EDIT`** types/slams above a clean white Instagram-style comment input bar (`[avatar] Add a comment... [Post]`).
  - **Phase 2 (`10.65s–11.20s`)**: The giant letters **`E D I T`** physically **shrink & drop straight into the input box**, completing the sentence `EDIT to get access to all of these and more`, while `Post` button shifts from muted grey to dark forest green (`#1A3628`) and triggers!
  - **Phase 3 (`11.25s–13.50s`)**: Input bar morphs into a published comment notification card (`justyn.ai now | EDIT to get access to all of these and more`) sliding to top-left, a **rose-pink heart (`#BA637C`)** pulses as the live like counter ticks rapidly (`1 → 2 → 3 → 4 → 6 → 8 → 9`), a second user reply card (`you now | EDIT`) pops below it, and crisp stacked white rounded pill captions appear over lower-third (`Comment EDIT` / `to get access to all of these`).
- **SFX**: Heavy drop thud + typing ticks + crisp UI post ding (`neon-ding`) + rapid soft heart-pop ticks.

## `#12` Picture dive (`13.75s – 14.50s` | `f412 – f435`)
- **Recursive Droste Portal**: Tracks/masks the rectangular framed picture hanging on the wall behind the speaker!
  - The framed artwork morphs into a live playing video of the speaker himself (with an even smaller copy inside *its* wall frame).
  - A crisp white thin border highlights the wall frame as the virtual camera zooms smoothly inward (`scale` + `position` eased toward the frame center), creating an optical tunnel/portal sensation before cutting cleanly to the next effect.
- **SFX**: Rising spatial zoom whoosh (`whoosh-cinematic`).

## `#13` NLE timeline (`14.50s – 15.50s` | `f435 – f465`)
- **Floating Editor UI Card**: Translucent deep forest-green NLE panel (`#152920`, `border-radius: 12px`) hovering cleanly across lower-third (`width: 88%`):
  - Header bar: `Timeline` on left, live running SMPTE timecode (`00:00:08:00` → `00:00:23:06`) centered.
  - 4 Track Lanes:
    - `V2`: Warm cream caption/overlay clip blocks (`Morning Take`)
    - `V1`: Rapidly snapping sliced video clip thumbnails (`01, 02, 03 ... 20`) cascading left-to-right across the track (`~1f` per cut block!)
    - `A1` & `A2`: Live animated golden-olive audio waveform bars (`#BDAB6A` / `#7C9888`)
  - Bright white vertical playhead needle with top triangle cap sweeping smoothly left-to-right across all tracks!
- **SFX**: Rapid tick-tick-tick timeline snap clicks as clip blocks cascade into `V1`.

## `#14` Playing grid (`15.75s – 16.50s` | `f472 – f495`)
- **Upper-Frame Live Mosaic**: While speaker remains visible in lower half, a `3×2` (6-tile) mosaic of **6 independently playing vertical reels** springs into the upper-left area (`border-radius: 8px`, `1.5px solid #F1EBE1`, subtle drop shadow) with staggered `2f` entry pops (`scale 0.6 -> 1.0`, `opacity 0 -> 1`).
- **Anti-Collision Rule**: Grid strictly stays left of the right-hand Checklist HUD (`x < 68%`) and above the speaker's eye line (`y < 36%`)!
- **SFX**: Staggered subtle whoosh/pop cluster.

## `#15` Serif stamp (`16.75s – 17.50s` | `f502 – f525`)
- **Depth-Occluded Editorial Typography**:
  - **Behind Subject (`Z < 0`)**: Lowercase italic brass-gold/sage `serif` appears first (`16.75s`), followed immediately by gigantic tall condensed white serif **`S T A M P`** stamping in letter-by-letter (`ST` -> `STAMP`, `2f` per letter, subtle scale punch `1.12 -> 1.0`).
  - **Foreground Subject (`Z = 0`)**: Rotoscoped speaker's cap and head cleanly overlap the lower half of `AMP`, creating effortless magazine-editorial 3D depth!
- **SFX**: Rhythmic stamp thuds (`hf-impact-bass-1` light taps) on letter reveals.

## `#16` Icon strike (`17.75s – 18.75s` | `f532 – f562`)
- **3-Beat Rejection Animation**:
  1. `17.75s–18.00s`: Two rounded-square app icons (`CapCut`, `Edits`) pop into upper-left with tiny labels underneath.
  2. `18.15s–18.30s`: Animated **rose-pink hand-drawn diagonal strike/X (`#BA637C`)** slashes fiercely across both icons.
  3. `18.35s–18.75s`: Editorial italic white **`strike.`** appears in the cleared space while the slashed icons **detach from their positions and tumble downward with gravity + spin** (`rotation ±35°`, parabolic drop) right past the speaker's chest and off the bottom edge!
- **SFX**: Crisp blade/marker slash (`sharp-slice`) + falling whistle/pop.

## `#17` Grease pencil sheet (`19.00s – 19.75s` | `f570 – f592`)
- **35mm Film Contact Card**: Floating archival cream sheet (`#F2EADD`, sharp corners, subtle paper shadow) centered in upper 60% of frame:
  - Contains 3 horizontal black 35mm film strips with authentic white square sprocket perforations top & bottom, each holding 4 live/still frames of the speaker.
  - Bottom micro-metadata bar: `2026-10-19 14:24:19.MOV` (left) | `RAW TAKE 0:45 31.3 MB` (right).
- **Live Editorial Markup**: Rose-pink grease pencil (`#BA637C`) animates rapidly across the sheet:
  - Circles frame 1 & frame 2 on row 1, writes cursive `dead air` above row 1, draws bold `X` over rejected frames on row 1 & row 3, writes cursive `cut` above row 3!
- **SFX**: Fast marker squeak/scratch + film paper snap.

## `#18` Lens ring (`20.00s – 20.75s` | `f600 – f622`)
- **Dual Camera-Hardware UI**:
  - **Top Hardware Dial**: Semi-transparent dark-green frosted lens barrel (`rgba(26,54,40,0.82)`, `border-radius: 12px`) featuring fine white focal-length millimeter ruler ticks and scrolling numbers (`105 | 70 | 50 | 35 | 24`) sliding left-to-right under a fixed brass-gold center indicator needle (`24` turns `#BDAB6A` when centered!).
  - **Subtle Optical Sync**: As focal length scrolls from `70mm -> 24mm`, the main video subtly eases FOV/scale slightly to sell the physical lens rotation.
  - **Bottom Lower-Third Pill**: Matching dark-green frosted bar with top tick ruler + two-tone editorial serif (`lens` bold white + `ring.` italic gold `#BDAB6A`) revealing cleanly.
- **SFX**: Tactile mechanical aperture/lens gear clicks (`gear-turn` micro-ticks every tick mark).

## `#19` Reel cascade (`21.00s – 21.75s` | `f630 – f652`)
- **2×4 Staggered Vertical Card Fan**: 8 rounded vertical video preview thumbnails (`aspect 9:16`, thin `#F1EBE1` border) cascade rapidly into a clean 2-row × 4-column grid in the upper half of the screen:
  - Entry wave cascades center-outward / top-to-bottom (`1.5f` stagger per card, `scale 0.7 -> 1.0`, `translateY -20px -> 0`).
  - Subtle micro-scale breathing keeps all 8 cards feeling alive before snapping out.
- **SFX**: Rapid soft playing-card riffle/flutter (`shutter-click` soft ticks).

## `#20` Video card (`22.25s – 23.20s` | `f668 – f696`)
- **Floating Interactive Chapter Player**: Sleek two-zone dark forest-green showcase card (`#1A3628`, `border-radius: 14px`) hovering in upper half:
  - **Top Video Zone**: Rounded live split-screen preview video window with circular white play icon (`▶`) that pulses and disappears as playback scrubs across a thin progress bar at the video's bottom edge.
  - **Bottom Info Bar**: Crisp white serif title **`Video card`** + animated chapter metadata line that transitions cleanly: `WALKTHROUGH · 2 chapters` → `01 The raw take` → `02 The finished reel` (synced with the preview window switching from raw take to finished reel!).
  - **End CTA Payoff (`22.50s–23.20s`)**: Simultaneously, the bottom footer of the right-hand Checklist HUD (`40+ total effects`) illuminates in solid **Brass Gold `#BDAB6A`**!
- **SFX**: Soft UI card pop + chapter switch click + warm closing chord tail.
