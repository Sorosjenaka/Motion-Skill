---
videomd: 1
part: remake
tokens: 4189
---

## Remake plan

### Step by step

This is a 3D / animation. Do the steps in this order; the detail for each is in the matching subsection below.

1. **Write the content**: write yours in the same 14 steps as the original (narrative line under “Content and structure”)
2. **Collect material**: the real material in the picture (live footage, screen recording) needs the original files, listed under “What to prepare”; one reference image per character, the same one in every shot: Bin Liu
3. **AI shots**: 10 shots (24 s) to make with a video model. Pick the model first: tell the agent which one and it plans the stretches, inputs and prompts for it (`rea-video plan <folder> --model <model>`)
4. **Live shots**: 6 shots to film yourself; camera and light under “Shoot” below
5. **Motion graphics**: have the agent run `rea-video code-remake` for an editable first version and change the text and pictures on top of it rather than starting from scratch; the first version is only a start, where it differs from the original is under “Code build”
6. **Stills with moves**: swap in your images; `rea-video remake` moves them the way the original does
7. **Voice**: the original is TTS voice-over; record it yourself or use TTS
8. **Edit**: follow the order and lengths in the shot list; the original has 21 shots at 2.0s each; 5 transitions under “Edit”
9. **Subtitles and styled text**: import `packaging/subtitles.srt` and replace the words; timing and style under “Packaging layer”
10. **Music**: find a track at the same tempo and mood (source: to confirm, about 126 BPM, F major)
11. **Sound effects**: 9; place similar ones from a library at the times under “Sound”
12. **Put it together and compare**: hand the shots you made to the agent; `rea-video remake` places them on the original timeline, keeps the original where yours are missing, and renders a side-by-side comparison with the original

**7 3D render shots + 3 AI video shots → 3 generation units, 3 Seedance 2.0 calls; live action 6 shots → 1 scene, 3 camera setups; code render / screen capture 4 shots → 1 code project (3 parts); still-image move / static frame 1 shot → rebuilt locally**

### Generation units

- Grouping: consecutive shots share a call where they fit, ≤15s per call; a long stretch is cut at a scene change first
- Inputs: the source stretch, subtitles erased, is the reference video; the model follows its shots, camera and pacing
- Audio: the model can generate action sound effects and ambience along with the picture; voice-over is better done as separate TTS and mixed in, so copy and timing stay editable
- Packaging: the text label, subtitle, styled text, counter on the generated shots is post-production packaging: keep it out of the prompts (erased from source references) and lay it back on from the packaging timeline after generation

| Unit | Shots | Time | Length | Feed | Prompt |
|---|---|---|---|---|---|
| G1 | #1 | 0.0–3.2s | 3.2s | reference video | draft |
| G2 | #8–#10, #12 | 13.8–17.6s, 18.8–21.1s | 6.0s | reference video | draft |
| G3 | #17–#21 | 26.5–41.3s | 14.8s | reference video | draft |

**G1 · shots #1 · 3.2s · remix of the source**

| Input | Needed | From | Why |
|---|---|---|---|
| text prompt | yes | see the prompt below | final version in this model's format (remake/prompts.json) |
| reference video | yes | `@视频1` source 0.0–3.2s (subtitles and stickers erased) | the model copies its cuts, camera and action and makes the stretch in one go |

Draft prompt (generic; rewrite it in Seedance 2.0's format into remake/prompts.json before generating):

```text
@视频1 is the source: follow its shots (count, length, size, camera, movement, action and cutting rhythm) and change only what is written below. Horizontal 16:9; soft frontal light (flat light), soft light (almost no lit / shadow edge), neutral (about 5000K), background clearly blurred (shallow depth of field / portrait mode). No subtitles, captions or watermarks in the picture.
Overhead bird-eye live/studio cutout of Bin Liu on off-white studio cyclorama with diagonal red kinetic HyperFrames typography streaming behind subject.
```

**G2 · shots #8–#10, #12 · 6.0s · remix of the source**

| Input | Needed | From | Why |
|---|---|---|---|
| text prompt | yes | see the prompt below | final version in this model's format (remake/prompts.json) |
| reference video | yes | `@视频1` source 13.8–17.6s, 18.8–21.1s (subtitles and stickers erased) | the model copies its cuts, camera and action and makes the stretch in one go |

- these shots are separated by inserts in the cut: generate them together and put the inserts back in the edit

Draft prompt (generic; rewrite it in Seedance 2.0's format into remake/prompts.json before generating):

```text
@视频1 is the source: follow its shots (count, length, size, camera, movement, action and cutting rhythm) and change only what is written below. Horizontal 16:9; soft frontal light (flat light), soft light (almost no lit / shadow edge), neutral (about 5000K), background clearly blurred (shallow depth of field / portrait mode). No subtitles, captions or watermarks in the picture.
Shot 1: Same rooftop shot with giant mint TIME rising behind subject, rotating smoothly into a 180-degree camera roll.
Shot 2: Upside-down blue-sky shot continuing the 180-degree flip with giant mint TREND behind inverted subject.
Shot 3: Sunlit vintage paper November 2026 desk calendar with animated hand-drawn red marker circling date 17 + mustard condensed DEADLINE text.
Shot 4: Backlit industrial loft window silhouette seated on chair with curved mint arc text and behind-subject MARKETER.
```

**G3 · shots #17–#21 · 14.8s · remix of the source**

| Input | Needed | From | Why |
|---|---|---|---|
| text prompt | yes | see the prompt below | final version in this model's format (remake/prompts.json) |
| reference video | yes | `@视频1` source 26.5–41.3s (subtitles and stickers erased) | the model copies its cuts, camera and action and makes the stretch in one go |

Draft prompt (generic; rewrite it in Seedance 2.0's format into remake/prompts.json before generating):

```text
@视频1 is the source: follow its shots (count, length, size, camera, movement, action and cutting rhythm) and change only what is written below. Horizontal 16:9; soft frontal light (flat light), soft light (almost no lit / shadow edge), neutral (about 5000K), background clearly blurred (shallow depth of field / portrait mode). No subtitles, captions or watermarks in the picture.
Shot 1: Zoomed monitor UI showing live Slack conversation with Framy spotting a trend (+340% on X), sparkline chart, Start button click, and video preview card.
Shot 2: Warm studio talking-head shot with curved circular-arc mint/white kinetic text (writes SCRIPTS, edits VIDEOS, writes posts) framing shoulders.
Shot 3: Backlit glass window shot as creator stands up with giant mint TIME PROBLEM behind subject.
Shot 4: Creator walks out of frame right revealing glowing green Framy wordmark behind silhouette.
Shot 5: Sunny blue-sky clouds shot; smiling creator checks phone cleanly, camera tilts up into open sky for curved white/mint CTA (Comment Framy for early access).
```

### Shooting scenes

Shoot every shot of one scene before moving to the next; within a scene, shoot the wider sizes first and the close-ups last so the lighting is set only once. Leave about 1s of handle at both ends of every take.

**S1**: shots #3, #5–#7, #13, #14 (9.48s on screen); Graphic yellow/mint silhouette studio & cozy home vignettes, high-contrast silhouettes, Persian rug, cyan apartment, rooftop & clouds
- Lighting: night / low-light ambient, no dedicated fill, key light frame right, three-quarter front, neutral (about 5000K)
- Setup medium shot · moving camera (gimbal / handheld pan) · push-in: shots #7, 0.4s on screen, shoot about 2.4s
- Setup medium close-up · moving camera (gimbal / handheld pan) · push-in: shots #3, #6, 2.68s on screen, shoot about 6.7s
- Setup close-up · moving camera (gimbal / handheld pan) · pull-out/push-in: shots #5, #13, #14, 6.4s on screen, shoot about 12.4s

### Code composition

Rebuild it as one project in an HTML video framework (such as HyperFrames or Remotion): cuts, transitions and each shot's key frames from "Rhythm and key frames", layout, colours and elements from the scenes below. Text and UI are 100% controllable, changing copy is a data change, and an AI coding assistant can write the project.

`rea-video code-remake <breakdown folder>` only makes a quick draft: it renders `code/remake.mp4` from each scene's sampled points / cut-out, motion and background glow and scores it. Particles, point clouds and data visualisations on a dark ground come close; an illustrated character's acting and morph transitions do not.

- Part 1: shots #2 (3.2–4.6s)
- Part 2: shots #4 (5.4–8.0s)
- Part 3: shots #15, #16 (24.0–26.5s)

Remake assets (all in the report folder; hand them over together with the data below to whoever writes the code, or to an LLM):
- `shots/shot_XXX_first.jpg` / `_last.jpg`: first / last frame of each shot at full size, for layout, type size and margins
- `shots/shot_XXX_strip.jpg`: key frames about every 0.5 s, to follow the animation
- `shots/shot_XXX_elements.jpg` and `_el_NN.jpg` / `_st_NN.jpg` / `_ly_NN.jpg`: full-size crop of every element once settled, numbered as in the motion timeline; redraw shapes from them, cut out icons, logos and illustrations that cannot be redrawn
- `packaging/overlays.ass`, `packaging/timeline.json`: timing, position and colour of the text

How to build the pictures (by the measured picture type):
- particles / point cloud: Three.js particle system (points sampled on the target shape, morph between shapes, bloom), rendered frame by frame with @remotion/three
- kinetic type: Word-by-word spring() entrances (offset + scale + opacity), highlight boxes on key words; match font, size and leading from the frame
- data chart: SVG / D3 scales for axes and marks, numbers counted up with interpolate(), bars / lines grown with spring()

Particle shots: what shape the particles form in each shot and how it moves decides whether the remake works; chapter cards, labels and counters go in an HTML layer on top. Build shot by shot from the table below, not one shared background.

| Shot | Time | Build | Picture | Camera | Colours | On-screen text |
|---|---|---|---|---|---|---|
| #2 | 3.2–4.6s | particles / point cloud | Crimson velvet backdrop with angled dark smartphone UI animated counter (2,871->2,914) and stacked notification cards + tilted white kinetic text. | push in 2%/s | ground #2e0204 · #5b040d #45020a #100407 #27262d · drawn #5e4e53 #680413 #faf3f4 #b4989d | BinLiu xHyperFrames / Bin Liu x HyperFrames / BinLiuxHyperFrames / 2,895 / 2,914 |
| #4 | 5.4–8.0s | kinetic type | High-contrast graphic silhouette of subject holding phone on solid mustard yellow, transitioning via retro pixel-mosaic wipe to mint green with bold condensed kinetic type. | static frame, elements move inside it | ground #3ad191 · #3ddb97 #020504 #37ad7a #2a845e · drawn #060605 #35411c | NEVER / HAVE / NOT / BECAUSE / JECAUSE / BECASE |
| #15 | 24.0–24.8s | kinetic type | Graphic kinetic impact frame: cutout spinning smartphone flying across giant mint PHONE AWAY typography over blurred living room. | push in 1%/s | ground #170f16 · #4af6ac #392e36 #544f53 #adaeaf · drawn #4bf7ac #a3a9a5 #67625f #f3f6f6 | AWAY. / Be sure to take breaks from your phone. / Practice your craft. |
| #16 | 24.8–26.5s | data chart | Warm moody desk with brass lamp and monitor showing Slack workspace opening Framy agent. | picture drifts right | white, orange | Framy / Bin's Studio /  Framy E Hyperframes agent / Channel / #general / Bin'sStudio |

**Picture scenes** (a new scene whenever what is drawn moves or changes shape as a whole inside a shot. `frames/` holds first / middle / last full-size frames per scene, `scene_XX_layer.png` the drawn layer of the middle frame (background and text removed, alpha by how strongly it stands out), `frames/points/scene_XX.json` samples of that layer, one `x y r g b a` per row with x, y in 0–1. Place particles, trace lines or redraw shapes from these instead of guessing from a description. `track` in `frames/scenes.json` follows the layer's centre and spread over time)

| Scene | Shot | Time | Ground | Background glow | Drawn colours | Pieces | Area (x0 y0 x1 y1) | Motion |
|---|---|---|---|---|---|---|---|---|
| scene_01 | #2 | 3.2–4.6s | #240002 | #610f17, centre (0.49, 0.39), radius 0.26 | #60010c #6b0210 #610716 | 8 | 0.80 0.04 0.87 0.12 | zoom in 5%/s, pans (+0.2%, -1.0%)/s |
| scene_02 | #4 | 5.4–8.0s | #3cd08e | #0d2c1d, centre (0.21, 0.67), radius 0.13 | #020903 #24764f #103e25 | 5 | 0.00 0.07 0.07 1.00 | zoom in 3%/s, pans (-0.7%, +0.2%)/s |

When built, score it with `rea-video compare original remake --scenes frames/scenes.json -o dir` (each side's drawn layer is taken against its own ground, so a new ground colour still compares) and fix the lowest-scoring scenes first, from `compare_worst.jpg`.

Per-shot motion timeline (measured: positions in % of frame width / height, colours sampled once the element settles; read together with the key-frame strip)

**Motion #2 3.2–4.6s · 1 events**

- Ground #2e0204; other main colours #5b040d #45020a #100407 #27262d; drawn layer #5e4e53 #680413 #faf3f4 #b4989d
Element crops (numbers match the motion list below; L = the continuously moving layer mid-shot and at the end, S = elements that never move), full-size files in `shots/`:

- [crop L1](shots/shot_002_ly_01.jpg) [crop L2](shots/shot_002_ly_02.jpg) · Continuous layer: 82% of the frame moves through the whole shot (x 0%–100%, y 0%–100%), e.g. drifting gradients, particle flow, breathing glow
1. 4.03–4.29s · middle (x 42%–49%, y 48%–60%) · appears, slides downward, ease-in · #f6dee0 · text “will” · [crop](shots/shot_002_el_01.jpg)

**Motion #4 5.4–8.0s (blur in) · 0 events**

- Ground #3ad191; other main colours #3ddb97 #020504 #37ad7a #2a845e; drawn layer #060605 #35411c
Element crops (numbers match the motion list below; L = the continuously moving layer mid-shot and at the end, S = elements that never move), full-size files in `shots/`:

- [crop L1](shots/shot_004_ly_01.jpg) [crop L2](shots/shot_004_ly_02.jpg) · Continuous layer: 100% of the frame moves through the whole shot (x 0%–100%, y 0%–100%), e.g. drifting gradients, particle flow, breathing glow

**Motion #15 24.0–24.8s (wipe in) · 0 events**

- Ground #170f16; other main colours #4af6ac #392e36 #544f53 #adaeaf; drawn layer #4bf7ac #a3a9a5 #67625f #f3f6f6
Element crops (numbers match the motion list below; L = the continuously moving layer mid-shot and at the end, S = elements that never move), full-size files in `shots/`:

- S1. never moves: shape / text block · x 0%–21%, y 0%–56% · #0d080f · text “Ithrew” · [crop](shots/shot_015_st_01.jpg)
- S2. never moves: shape / text block · x 48%–100%, y 0%–20% · #534650 · text “Be sure to take breaks from your phone. / Practice your craft.” · [crop](shots/shot_015_st_02.jpg)
- S3. never moves: shape / text block · x 0%–21%, y 57%–100% · #050405 · [crop](shots/shot_015_st_03.jpg)
- S4. never moves: shape / text block · x 29%–47%, y 68%–85% · #030205 · [crop](shots/shot_015_st_04.jpg)
- S5. never moves: shape / text block · x 94%–100%, y 74%–85% · #070408 · [crop](shots/shot_015_st_05.jpg)
- S6. never moves: shape / text block · x 44%–49%, y 81%–88% · #968d95 · [crop](shots/shot_015_st_06.jpg)
- S7. never moves: shape / text block · x 24%–35%, y 88%–100% · #6c6066 · [crop](shots/shot_015_st_07.jpg)
- S8. never moves: shape / text block · x 52%–67%, y 92%–100% · #4f3635 · [crop](shots/shot_015_st_08.jpg)
- Continuous layer: 2% of the frame moves through the whole shot (x 20%–80%, y 40%–84%), e.g. drifting gradients, particle flow, breathing glow

**Motion #16 24.8–26.5s · 0 events**

- No element motion measured (still picture or only slight changes)

### Local rebuild

- #11 still image + pan/zoom 1.3s: one image + the measured zoom / pan parameters, rendered straight from ffmpeg

### Real material in the picture (the original files are needed)

7 shots, 12.24s (30%) contain real material (screen recordings, screenshots, photos, embedded video); a model cannot stand in for them:

- **live footage** (whole frame): shots #3, #5–#7, #13, #14, 9.5s in all
- **screen recording** (part of the frame x4% y0% w87% h93%): shots #17, 2.8s in all
