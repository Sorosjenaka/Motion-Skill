---
videomd: 1
name: media-1795090651745-a4281ce8
description: 'Made with (inferred): AI-generated video 59%, code / template render 41%'
source:
  file: media_1795090651745_a4281ce8.mp4
  sha256: 5cae657cb413538931005637b421e6c9968a99aa8ede59478e22708be76d7712
  duration: 14.6
  size: 920x1080
  fps: 60.0
  aspect: '6:7'
shots: 5
lang: en
made_mix:
  ai_video: 0.5879
  code_render: 0.4121
confidence: 0.678
readers:
- tools
- agent
open_questions: 4
generator:
  name: rea-video
  version: 0.1.0
---

# media_1795090651745_a4281ce8.mp4

**Verdict** (inferred): Mixed production: AI-generated video 59% + code / template render 41% (59% of the duration lacks evidence for live action vs AI, to confirm); overlays: static sticker, subtitles, title (composited in code / an editor); audio: music 129.2BPM (to confirm, leaning stock library music) + 5 possible sound effects (unconfirmed signal candidates); packaging: 6 subtitle lines, title ×2, text labels ×6, stickers / GIFs ×1, 3 possible sound effects at text / sticker pops (unconfirmed)
**Narrative**: #01 grab attention → #02 turn → #03 set the mood → #04 deliver the conclusion → #05 call to action
**Made with** (inferred, by duration): AI-generated video 59%, code / template render 41%
**Remake**: 2 AI video shots → 1 generation unit, 1 Seedance 2.0 call; code render / screen capture 3 shots → 1 code project (3 parts)

## Next steps

- Remake: `rea-video remake <this dir>` does what can be done automatically and keeps the original elsewhere; `remake/status.md` says per shot what is left. Add incoming clips to `remake/mine.json` and run it again
- Code-rendered shots are best rebuilt in an HTML video framework (such as HyperFrames) from the rhythm and key frames in `video/rhythm.md`; `rea-video code-remake <this dir>` only makes a quick draft for particles / data-visualisation pictures
- AI shots: prompts are in the generation units of `video/remake.md`; for automatic generation run `rea-video remake-plan` + `remake-run --dry-run` (paid: ask the user first)

## Open questions

- Shot #2 (1.1–3.2s): AI or live action, to confirm: only a sharpness rhythm, no duplicate frames (re-encodes leave it too) and no AIGC label, needs an image read…
- Shot #4 (3.8–10.3s): AI or live action, to confirm: only a sharpness rhythm, no duplicate frames (re-encodes leave it too) and no AIGC label, needs an image rea…
- No AI listened to the soundtrack (the review covered the picture only): real voice versus TTS is inferred from the waveform; the effects were picked off the mix…
- music source to confirm: most likely stock library music (60%); how to check is under “Sound”

## Map

Read this page first; for detail, open only the file you need. Each line is `path | ~tokens | what is in it · when to read it`; paths are relative to this directory.

```videomd-map
video/timeline.md | 586 | Timeline: one line per shot · what a stretch says, which shots need review, how a shot was made
video/content.md | 317 | Content and structure · what it says, the narrative line, structure, the script
video/cast.md | 260 | Cast, scenes and props · reference images for characters, first-frame prompts
video/sound.md | 705 | Sound · voice, music, sound effects, beats and sources
video/rhythm.md | 253 | Rhythm and key frames · when cuts and transitions happen, shot lengths, the change curve, key frames of each shot
video/look.md | 678 | Camera, lighting and editing · for filmed shots: framing, camera, lighting, kit
video/packaging.md | 807 | Packaging · subtitles, styled text, stickers, picture-in-picture: timing and style
video/remake.md | 3101 | Remake plan · generation units, shoots, code builds, real material to collect, acting and emotion
video/shots/*.md | 637 | Per-shot detail, tokens per file on average · checking one shot: what is seen, the inference and its basis, prompts, frames
breakdown.json | 34565 | Full raw data · for programs; a model rarely needs it
shots/ | - | contact sheet, first and last frame of each shot · checking by eye
storyboard.jpg | - | storyboard of the whole video · the whole video at a glance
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
