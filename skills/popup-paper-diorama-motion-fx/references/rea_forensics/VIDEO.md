---
videomd: 1
name: media-1795453207284-ff0342e8
description: 'Made with (inferred): 3D render 100%'
source:
  file: media_1795453207284_ff0342e8.mp4
  sha256: a7a22abe4e07a94d104a2e208d1e0ff55ee020e06967ee736adf407155bbd08e
  duration: 43.033
  size: 1280x720
  fps: 30.0
  aspect: '16:9'
shots: 3
lang: en
made_mix:
  cg_3d: 1.0
confidence: 0.703
readers:
- tools
- agent
open_questions: 2
generator:
  name: rea-video
  version: 0.1.0
---

# media_1795453207284_ff0342e8.mp4

**Verdict** (inferred): Mixed production: 3D render 100%; overlays: text labels, subtitles, title (composited in code / an editor); references to prepare for the remake: logo / brand reference (1 shots); audio: voice + music 149.8BPM (to confirm, leaning stock library music) + 16 sound effects; packaging: 11 subtitle lines, 3 sound effects land on text / sticker pops
**Narrative**: #01 grab attention → #02 turn → #03 call to action
**Made with** (inferred, by duration): 3D render 100%
**Remake**: 3 3D render shots → 3 generation units, 4 Seedance 2.0 calls

## Next steps

- Remake: `rea-video remake <this dir>` does what can be done automatically and keeps the original elsewhere; `remake/status.md` says per shot what is left. Add incoming clips to `remake/mine.json` and run it again
- AI shots: prompts are in the generation units of `video/remake.md`; for automatic generation run `rea-video remake-plan` + `remake-run --dry-run` (paid: ask the user first)

## Open questions

- No AI listened to the soundtrack (the review covered the picture only): real voice versus TTS is inferred from the waveform; the effects were found on the separ…
- music source to confirm: most likely stock library music (52%); how to check is under “Sound”

## Map

Read this page first; for detail, open only the file you need. Each line is `path | ~tokens | what is in it · when to read it`; paths are relative to this directory.

```videomd-map
video/timeline.md | 416 | Timeline: one line per shot · what a stretch says, which shots need review, how a shot was made
video/content.md | 244 | Content and structure · what it says, the narrative line, structure, the script
video/cast.md | 645 | Cast, scenes and props · reference images for characters, first-frame prompts
video/sound.md | 831 | Sound · voice, music, sound effects, beats and sources
video/rhythm.md | 256 | Rhythm and key frames · when cuts and transitions happen, shot lengths, the change curve, key frames of each shot
video/look.md | 1039 | Camera, lighting and editing · for filmed shots: framing, camera, lighting, kit
video/packaging.md | 653 | Packaging · subtitles, styled text, stickers, picture-in-picture: timing and style
video/remake.md | 1611 | Remake plan · generation units, shoots, code builds, real material to collect, acting and emotion
video/shots/*.md | 1082 | Per-shot detail, tokens per file on average · checking one shot: what is seen, the inference and its basis, prompts, frames
breakdown.json | 49856 | Full raw data · for programs; a model rarely needs it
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
