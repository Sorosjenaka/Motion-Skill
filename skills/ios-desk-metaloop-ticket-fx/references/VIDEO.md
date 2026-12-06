---
videomd: 1
name: media-1796287882181-9aaf7ee3
description: 'Made with (inferred): 3D render 67%, code / template render 28%, AI-generated video 5%'
source:
  file: media_1796287882181_9aaf7ee3.mp4
  sha256: 3eaefa1fbb6781be6575c8bfe75ac6dd32999071df5d7e081483d67bb975dac9
  duration: 19.042
  size: 576x720
  fps: 24.0
  aspect: 576:720
shots: 14
lang: en
made_mix:
  cg_3d: 0.6696
  code_render: 0.2801
  ai_video: 0.0503
confidence: 0.606
readers:
- tools
open_questions: 12
generator:
  name: rea-video
  version: 0.1.0
---

# media_1796287882181_9aaf7ee3.mp4

**Verdict** (inferred): Mixed production: 3D render 67% + code / template render 28% + AI-generated video 5%; overlays: styled text, text labels, subtitles, title (composited in code / an editor); audio: voice + music 110.0BPM (AI-generated music); packaging: styled text ×3, text labels ×50
**Made with** (inferred, by duration): 3D render 67%, code / template render 28%, AI-generated video 5%
**Remake**: 9 3D render shots + 1 AI video shot → 1 generation unit, 1 Seedance 2.0 call; code render / screen capture 4 shots → 1 code project (2 parts)

## Next steps

- No VLM ran: if you can see images, review first: `rea-video review <this dir>` → fill `review_answers.json` → `rea-video apply-review <this dir>`
- Remake: `rea-video remake <this dir>` does what can be done automatically and keeps the original elsewhere; `remake/status.md` says per shot what is left. Add incoming clips to `remake/mine.json` and run it again
- Code-rendered shots are best rebuilt in an HTML video framework (such as HyperFrames) from the rhythm and key frames in `video/rhythm.md`; `rea-video code-remake <this dir>` only makes a quick draft for particles / data-visualisation pictures
- AI shots: prompts are in the generation units of `video/remake.md`; for automatic generation run `rea-video remake-plan` + `remake-run --dry-run` (paid: ask the user first)

## Open questions

- The VLM did not run (No VLM; live action / AI / 3D are told apart from pixel statistics only, so confidence is limited. An agent that can see images: run rea-vi…
- Shot #2 (2.1–2.6s): code / template render at only 56% confidence, runner-up cg_3d
- Shot #3 (2.6–3.7s): code / template render at only 58% confidence, runner-up cg_3d
- Shot #4 (3.7–4.2s): 3D render at only 54% confidence, runner-up code_render
- Shot #5 (4.2–4.8s): 3D render at only 45% confidence, runner-up ai_video
- Shot #6 (4.8–7.0s): 3D render at only 57% confidence, runner-up code_render
- Shot #7 (7.0–8.2s): 3D render at only 56% confidence, runner-up code_render
- Shot #8 (8.2–9.1s): AI-generated video at only 45% confidence, runner-up cg_3d
- 4 more, see the `flag` lines in `video/timeline.md`

## Map

Read this page first; for detail, open only the file you need. Each line is `path | ~tokens | what is in it · when to read it`; paths are relative to this directory.

```videomd-map
video/timeline.md | 876 | Timeline: one line per shot · what a stretch says, which shots need review, how a shot was made
video/content.md | 87 | Content and structure · what it says, the narrative line, structure, the script
video/cast.md | 32 | Cast, scenes and props · reference images for characters, first-frame prompts
video/sound.md | 554 | Sound · voice, music, sound effects, beats and sources
video/rhythm.md | 477 | Rhythm and key frames · when cuts and transitions happen, shot lengths, the change curve, key frames of each shot
video/look.md | 429 | Camera, lighting and editing · for filmed shots: framing, camera, lighting, kit
video/packaging.md | 1881 | Packaging · subtitles, styled text, stickers, picture-in-picture: timing and style
video/remake.md | 3346 | Remake plan · generation units, shoots, code builds, real material to collect, acting and emotion
video/shots/*.md | 411 | Per-shot detail, tokens per file on average · checking one shot: what is seen, the inference and its basis, prompts, frames
breakdown.json | 60305 | Full raw data · for programs; a model rarely needs it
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
