---
videomd: 1
name: media-1796282626573-8711d4ca
description: 'Made with (inferred): code / template render 71%, live action 29%'
source:
  file: media_1796282626573_8711d4ca.mp4
  sha256: 6dbc5bf6a32b699ebcfb023cf9695fee2dec33ac45bd8f81e9105d4c9bbc3f51
  duration: 15.0
  size: 1024x576
  fps: 30.0
  aspect: '16:9'
shots: 6
lang: en
made_mix:
  code_render: 0.7111
  live_action: 0.2889
confidence: 0.736
readers:
- tools
- agent
open_questions: 3
generator:
  name: rea-video
  version: 0.1.0
---

# media_1796282626573_8711d4ca.mp4

**Verdict** (inferred): Mixed production: code / template render 71% + live action 29%; overlays: text labels, subtitles (composited in code / an editor); real material used: live footage (4.3s); audio: voice + music 99.4BPM (to confirm, leaning stock library music) + 5 sound effects; packaging: text labels ×60, 1 sound effects land on text / sticker pops
**Narrative**: #01 grab attention → #02 turn → #03 add information → #04 show evidence → #05 deliver the conclusion → #06 call to action
**Made with** (inferred, by duration): code / template render 71%, live action 29%
**Remake**: live action 1 shot → 1 scene, 1 camera setup; code render / screen capture 5 shots → 1 code project (2 parts)
**Real material to collect**: 1 shots (29% of the duration), list in `video/remake.md`

## Next steps

- Remake: `rea-video remake <this dir>` does what can be done automatically and keeps the original elsewhere; `remake/status.md` says per shot what is left. Add incoming clips to `remake/mine.json` and run it again
- Code-rendered shots are best rebuilt in an HTML video framework (such as HyperFrames) from the rhythm and key frames in `video/rhythm.md`; `rea-video code-remake <this dir>` only makes a quick draft for particles / data-visualisation pictures

## Open questions

- Shot #4 (8.2–12.5s): Tools say live action, the image review says code / template render; on the AI / live-action axis the fusion follows the tools (eval-calibr…
- No AI listened to the soundtrack (the review covered the picture only): real voice versus TTS is inferred from the waveform; the effects were found on the separ…
- music source to confirm: most likely stock library music (52%); how to check is under “Sound”

## Map

Read this page first; for detail, open only the file you need. Each line is `path | ~tokens | what is in it · when to read it`; paths are relative to this directory.

```videomd-map
video/timeline.md | 655 | Timeline: one line per shot · what a stretch says, which shots need review, how a shot was made
video/content.md | 280 | Content and structure · what it says, the narrative line, structure, the script
video/cast.md | 295 | Cast, scenes and props · reference images for characters, first-frame prompts
video/sound.md | 716 | Sound · voice, music, sound effects, beats and sources
video/rhythm.md | 306 | Rhythm and key frames · when cuts and transitions happen, shot lengths, the change curve, key frames of each shot
video/look.md | 1020 | Camera, lighting and editing · for filmed shots: framing, camera, lighting, kit
video/packaging.md | 2303 | Packaging · subtitles, styled text, stickers, picture-in-picture: timing and style
video/remake.md | 2950 | Remake plan · generation units, shoots, code builds, real material to collect, acting and emotion
video/shots/*.md | 591 | Per-shot detail, tokens per file on average · checking one shot: what is seen, the inference and its basis, prompts, frames
breakdown.json | 51609 | Full raw data · for programs; a model rarely needs it
shots/ | - | contact sheet, first and last frame of each shot · checking by eye
storyboard.jpg | - | storyboard of the whole video · the whole video at a glance
stems/ | - | voice, music and effects stems · listening, remaking the sound
sfx/ | - | a clip of each sound effect · finding matching effects
packaging/ | - | subtitle files, packaging timeline, sticker frames · remaking subtitles and packaging
audio.png | - | waveform and beat chart · seeing the rhythm
```

## How to read

- One shot per line: `#<n> start-end (s) | key value | …`. A key ending in `~` is the tools' inference; keys without it are visible on screen or measured directly.
- `story` job in the story and the point · `seen` what is on screen · `act` acting (emotion, strength, face) · `camera` camera move · `overlay` overlays · `made~` how it was made (inferred) · `material~` where the material came from (inferred) · `remake` remake route · `flag` needs a second look
- Full detail for a shot is in `video/shots/<n>.md` (e.g. `video/shots/07.md`).
- What is “seen” can be checked against the frames; what is “inferred” is the tools' and image readers' judgement, with the basis in each shot file. When they disagree, trust the frames.
