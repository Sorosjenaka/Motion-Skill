---
videomd: 1
name: media-1795180177977-3d172d6f
description: 'Made with (inferred): 3D render 34%, AI-generated video 24%, live action 23%, code / template render 16%, still image + pan/zoom 3%'
source:
  file: media_1795180177977_3d172d6f.mp4
  sha256: 66d86e57cbb2cce386c6ae88bf7d645c14743e6f8df970ddfc05ebd1339849a8
  duration: 41.32
  size: 1920x1080
  fps: 25.0
  aspect: '16:9'
shots: 21
lang: en
made_mix:
  cg_3d: 0.3427
  ai_video: 0.2381
  live_action: 0.2294
  code_render: 0.1588
  still_motion: 0.031
confidence: 0.583
readers:
- tools
- agent
open_questions: 15
generator:
  name: rea-video
  version: 0.1.0
---

# media_1795180177977_3d172d6f.mp4

**Verdict** (inferred): Mixed production: 3D render 34% + AI-generated video 24% + live action 23% + code / template render 16% + still image + pan/zoom 3%; overlays: styled text, text labels, static graphics, subtitles, title (composited in code / an editor); real material used: live footage (9.5s), screen recording (2.8s); audio: voice + music 126.0BPM (to confirm, leaning stock library music) + 9 sound effects; packaging: 18 subtitle lines, styled text ×16, text labels ×140, 3 sound effects land on text / sticker pops
**Narrative**: #01 grab attention → #02-07 set the scene → #08 Dramatizes how f… → #09 Completes the gr… → #10-11 set the scene → #12 Emotional nadir:… → #13 set the scene → #14 Action pivot: de… → #15 Visual climax se… → #16 Introduces the s… → #17 Concrete product… → #18 Summarizes full … → #19-20 deliver the conclusion → #21 call to action
**Made with** (inferred, by duration): 3D render 34%, AI-generated video 24%, live action 23%, code / template render 16%, still image + pan/zoom 3%
**Remake**: 7 3D render shots + 3 AI video shots → 3 generation units, 3 Seedance 2.0 calls; live action 6 shots → 1 scene, 3 camera setups; code render / screen capture 4 shots → 1 code project (3 parts); still-image move / static frame 1 shot → rebuilt locally
**Real material to collect**: 7 shots (30% of the duration), list in `video/remake.md`

## Next steps

- Remake: `rea-video remake <this dir>` does what can be done automatically and keeps the original elsewhere; `remake/status.md` says per shot what is left. Add incoming clips to `remake/mine.json` and run it again
- Code-rendered shots are best rebuilt in an HTML video framework (such as HyperFrames) from the rhythm and key frames in `video/rhythm.md`; `rea-video code-remake <this dir>` only makes a quick draft for particles / data-visualisation pictures
- AI shots: prompts are in the generation units of `video/remake.md`; for automatic generation run `rea-video remake-plan` + `remake-run --dry-run` (paid: ask the user first)

## Open questions

- Shot #1 (0.0–3.2s): Tools say 3D render, the image review says live action; on the AI / live-action axis the fusion follows the tools (eval-calibrated): check t…
- Shot #3 (4.6–5.4s): live action at only 53% confidence, runner-up ai_video
- Shot #5 (8.0–11.5s): live action at only 51% confidence, runner-up ai_video
- Shot #6 (11.5–13.4s): live action at only 52% confidence, runner-up code_render
- Shot #8 (13.8–14.7s): Tools say 3D render, the image review says live action; on the AI / live-action axis the fusion follows the tools (eval-calibrated): check…
- Shot #9 (14.7–16.2s): Tools say AI-generated video, the image review says live action; on the AI / live-action axis the fusion follows the tools (eval-calibrate…
- Shot #11 (17.6–18.8s): photo / image: real material or generated, to confirm
- Shot #12 (18.8–21.1s): Tools say 3D render, the image review says live action; on the AI / live-action axis the fusion follows the tools (eval-calibrated): chec…
- 7 more, see the `flag` lines in `video/timeline.md`

## Map

Read this page first; for detail, open only the file you need. Each line is `path | ~tokens | what is in it · when to read it`; paths are relative to this directory.

```videomd-map
video/timeline.md | 1977 | Timeline: one line per shot · what a stretch says, which shots need review, how a shot was made
video/content.md | 520 | Content and structure · what it says, the narrative line, structure, the script
video/cast.md | 302 | Cast, scenes and props · reference images for characters, first-frame prompts
video/sound.md | 739 | Sound · voice, music, sound effects, beats and sources
video/rhythm.md | 883 | Rhythm and key frames · when cuts and transitions happen, shot lengths, the change curve, key frames of each shot
video/look.md | 773 | Camera, lighting and editing · for filmed shots: framing, camera, lighting, kit
video/packaging.md | 4763 | Packaging · subtitles, styled text, stickers, picture-in-picture: timing and style
video/remake.md | 4200 | Remake plan · generation units, shoots, code builds, real material to collect, acting and emotion
video/shots/*.md | 545 | Per-shot detail, tokens per file on average · checking one shot: what is seen, the inference and its basis, prompts, frames
breakdown.json | 160794 | Full raw data · for programs; a model rarely needs it
shots/ | - | contact sheet, first and last frame of each shot · checking by eye
storyboard.jpg | - | storyboard of the whole video · the whole video at a glance
stems/ | - | voice, music and effects stems · listening, remaking the sound
sfx/ | - | a clip of each sound effect · finding matching effects
packaging/ | - | subtitle files, packaging timeline, sticker frames · remaking subtitles and packaging
frames/ | - | picture scenes: full-size frames, the drawn layer cut out and sampled, measurements · remaking rendered pictures
audio.png | - | waveform and beat chart · seeing the rhythm
```

## How to read

- One shot per line: `#<n> start-end (s) | key value | …`. A key ending in `~` is the tools' inference; keys without it are visible on screen or measured directly.
- `story` job in the story and the point · `seen` what is on screen · `act` acting (emotion, strength, face) · `camera` camera move · `overlay` overlays · `made~` how it was made (inferred) · `material~` where the material came from (inferred) · `remake` remake route · `flag` needs a second look
- Full detail for a shot is in `video/shots/<n>.md` (e.g. `video/shots/07.md`).
- What is “seen” can be checked against the frames; what is “inferred” is the tools' and image readers' judgement, with the basis in each shot file. When they disagree, trust the frames.
