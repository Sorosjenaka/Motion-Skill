---
videomd: 1
name: media-1795164674914-4e19dd41
description: 'Made with (inferred): code / template render 93%, AI-generated video 7%'
source:
  file: media_1795164674914_4e19dd41.mp4
  sha256: a655c448f67606d0154dadc5b68ee9219af2a9616950402a2424d9645b7b1552
  duration: 19.0
  size: 1024x576
  fps: 30.0
  aspect: '16:9'
shots: 10
lang: en
made_mix:
  code_render: 0.9281
  ai_video: 0.0719
confidence: 0.898
readers:
- tools
- agent
open_questions: 3
generator:
  name: rea-video
  version: 0.1.0
---

# media_1795164674914_4e19dd41.mp4

**Verdict** (inferred): Mixed production: code / template render 93% + AI-generated video 7%; overlays: subtitles (composited in code / an editor); real material used: logo / brand mark (2.0s); audio: music 114.8BPM (to confirm, leaning stock library music); packaging: text labels ×2
**Narrative**: #01 grab attention → #02 set the scene → #03-05 add information → #06 set the mood → #07 turn → #08 deliver the conclusion → #09-10 call to action
**Made with** (inferred, by duration): code / template render 93%, AI-generated video 7%
**Remake**: 1 AI video shot → 1 generation unit, 1 Seedance 2.0 call; code render / screen capture 9 shots → 1 code project (2 parts)
**Real material to collect**: 1 shots (11% of the duration), list in `video/remake.md`

## Next steps

- Remake: `rea-video remake <this dir>` does what can be done automatically and keeps the original elsewhere; `remake/status.md` says per shot what is left. Add incoming clips to `remake/mine.json` and run it again
- Code-rendered shots are best rebuilt in an HTML video framework (such as HyperFrames) from the rhythm and key frames in `video/rhythm.md`; `rea-video code-remake <this dir>` only makes a quick draft for particles / data-visualisation pictures
- AI shots: prompts are in the generation units of `video/remake.md`; for automatic generation run `rea-video remake-plan` + `remake-run --dry-run` (paid: ask the user first)

## Open questions

- Shot #3 (2.1–3.4s): AI or live action, to confirm: only a sharpness rhythm, no duplicate frames (re-encodes leave it too) and no AIGC label, needs an image read…
- No AI listened to the soundtrack (the review covered the picture only): real voice versus TTS is inferred from the waveform; the effects were found on the separ…
- music source to confirm: most likely stock library music (63%); how to check is under “Sound”

## Map

Read this page first; for detail, open only the file you need. Each line is `path | ~tokens | what is in it · when to read it`; paths are relative to this directory.

```videomd-map
video/timeline.md | 961 | Timeline: one line per shot · what a stretch says, which shots need review, how a shot was made
video/content.md | 443 | Content and structure · what it says, the narrative line, structure, the script
video/cast.md | 226 | Cast, scenes and props · reference images for characters, first-frame prompts
video/sound.md | 467 | Sound · voice, music, sound effects, beats and sources
video/rhythm.md | 407 | Rhythm and key frames · when cuts and transitions happen, shot lengths, the change curve, key frames of each shot
video/look.md | 673 | Camera, lighting and editing · for filmed shots: framing, camera, lighting, kit
video/packaging.md | 258 | Packaging · subtitles, styled text, stickers, picture-in-picture: timing and style
video/remake.md | 4504 | Remake plan · generation units, shoots, code builds, real material to collect, acting and emotion
video/shots/*.md | 543 | Per-shot detail, tokens per file on average · checking one shot: what is seen, the inference and its basis, prompts, frames
breakdown.json | 54682 | Full raw data · for programs; a model rarely needs it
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
