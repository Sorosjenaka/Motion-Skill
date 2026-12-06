---
videomd: 1
name: media-1796287882241-ee15faa9
description: 'Made with (inferred): 3D render 69%, live action 14%, code / template render 12%, still image + pan/zoom 5%'
source:
  file: media_1796287882241_ee15faa9.mp4
  sha256: 4507c9c0db4feef7c31258e90a4fae93c78dbf89e8458e1103d2124a3607b60e
  duration: 18.167
  size: 1080x1080
  fps: 24.0
  aspect: '1:1'
shots: 14
lang: en
made_mix:
  cg_3d: 0.6881
  live_action: 0.1399
  code_render: 0.1238
  still_motion: 0.0482
confidence: 0.596
readers:
- tools
open_questions: 11
generator:
  name: rea-video
  version: 0.1.0
---

# media_1796287882241_ee15faa9.mp4

**Verdict** (inferred): Mixed production: 3D render 69% + live action 14% + code / template render 12% + still image + pan/zoom 5%; overlays: styled text, text labels, subtitles, title (composited in code / an editor); real material used: live footage (own footage or a film / drama clip, confirm by looking) (2.5s); audio: voice + music 126.0BPM (AI-generated music); packaging: styled text ×3, text labels ×23
**Made with** (inferred, by duration): 3D render 69%, live action 14%, code / template render 12%, still image + pan/zoom 5%
**Remake**: 10 3D render shots → 2 generation units, 2 Seedance 2.0 calls; live action 1 shot → 1 scene, 1 camera setup; code render / screen capture 2 shots → 1 code project (2 parts); still-image move / static frame 1 shot → rebuilt locally
**Real material to collect**: 1 shots (14% of the duration), list in `video/remake.md`

## Next steps

- No VLM ran: if you can see images, review first: `rea-video review <this dir>` → fill `review_answers.json` → `rea-video apply-review <this dir>`
- Remake: `rea-video remake <this dir>` does what can be done automatically and keeps the original elsewhere; `remake/status.md` says per shot what is left. Add incoming clips to `remake/mine.json` and run it again
- Code-rendered shots are best rebuilt in an HTML video framework (such as HyperFrames) from the rhythm and key frames in `video/rhythm.md`; `rea-video code-remake <this dir>` only makes a quick draft for particles / data-visualisation pictures
- AI shots: prompts are in the generation units of `video/remake.md`; for automatic generation run `rea-video remake-plan` + `remake-run --dry-run` (paid: ask the user first)

## Open questions

- The VLM did not run (No VLM; live action / AI / 3D are told apart from pixel statistics only, so confidence is limited. An agent that can see images: run rea-vi…
- Shot #1 (0.0–1.1s): 3D render at only 52% confidence, runner-up code_render
- Shot #5 (5.0–5.6s): 3D render at only 45% confidence, runner-up ai_video
- Shot #6 (5.6–6.4s): 3D render at only 39% confidence, runner-up ai_video
- Shot #7 (6.4–7.5s): 3D render at only 55% confidence, runner-up code_render
- Shot #8 (7.5–8.8s): 3D render at only 45% confidence, runner-up ai_video
- Shot #9 (8.8–11.3s): live action at only 45% confidence, runner-up ai_video
- Shot #11 (12.5–13.9s): 3D render at only 60% confidence, runner-up ai_video
- 3 more, see the `flag` lines in `video/timeline.md`

## Map

Read this page first; for detail, open only the file you need. Each line is `path | ~tokens | what is in it · when to read it`; paths are relative to this directory.

```videomd-map
video/timeline.md | 912 | Timeline: one line per shot · what a stretch says, which shots need review, how a shot was made
video/content.md | 87 | Content and structure · what it says, the narrative line, structure, the script
video/cast.md | 49 | Cast, scenes and props · reference images for characters, first-frame prompts
video/sound.md | 552 | Sound · voice, music, sound effects, beats and sources
video/rhythm.md | 385 | Rhythm and key frames · when cuts and transitions happen, shot lengths, the change curve, key frames of each shot
video/look.md | 625 | Camera, lighting and editing · for filmed shots: framing, camera, lighting, kit
video/packaging.md | 1176 | Packaging · subtitles, styled text, stickers, picture-in-picture: timing and style
video/remake.md | 2478 | Remake plan · generation units, shoots, code builds, real material to collect, acting and emotion
video/shots/*.md | 402 | Per-shot detail, tokens per file on average · checking one shot: what is seen, the inference and its basis, prompts, frames
breakdown.json | 44755 | Full raw data · for programs; a model rarely needs it
shots/ | - | contact sheet, first and last frame of each shot · checking by eye
storyboard.jpg | - | storyboard of the whole video · the whole video at a glance
stems/ | - | voice, music and effects stems · listening, remaking the sound
packaging/ | - | subtitle files, packaging timeline, sticker frames · remaking subtitles and packaging
frames/ | - | picture scenes: full-size frames, the drawn layer cut out and sampled, measurements · remaking rendered pictures
audio.png | - | waveform and beat chart · seeing the rhythm
```

## How to read

- One shot per line: `#<n> start-end (s) | key value | …`. A key ending in `~` is the tools' inference; keys without it are visible on screen or measured directly.
- `story` job in the story and the point · `seen` what is on screen · `act` acting (emotion, strength, face) · `camera` camera move · `overlay` overlays · `made~` how it was made (inferred) · `material~` where the material came from (inferred) · `remake` remake route · `flag` needs a second look
- Full detail for a shot is in `video/shots/<n>.md` (e.g. `video/shots/07.md`).
- What is “seen” can be checked against the frames; what is “inferred” is the tools' and image readers' judgement, with the basis in each shot file. When they disagree, trust the frames.
