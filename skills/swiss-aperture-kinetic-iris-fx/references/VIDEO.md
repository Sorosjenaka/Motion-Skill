---
videomd: 1
name: media-1796287882213-757c53e9
description: 'Made with (inferred): code / template render 54%, 3D render 44%, AI-generated video 2%'
source:
  file: media_1796287882213_757c53e9.mp4
  sha256: 351e05a0a0a921f7850a341f2e710562555f2daa9077117a83f5ffa79f642448
  duration: 23.967
  size: 1280x720
  fps: 30.0
  aspect: '16:9'
shots: 15
lang: en
made_mix:
  code_render: 0.5355
  cg_3d: 0.445
  ai_video: 0.0195
confidence: 0.546
readers:
- tools
open_questions: 13
generator:
  name: rea-video
  version: 0.1.0
---

# media_1796287882213_757c53e9.mp4

**Verdict** (inferred): Mixed production: code / template render 54% + 3D render 45% + AI-generated video 2%; overlays: styled text, text labels, static graphics, subtitles, title (composited in code / an editor); cuts land on the music beat; audio: music 136.0BPM (to confirm, leaning stock library music) + 1 sound effects; packaging: styled text ×1, text labels ×50
**Made with** (inferred, by duration): code / template render 54%, 3D render 44%, AI-generated video 2%
**Remake**: 9 3D render shots + 1 AI video shot → 1 generation unit, 1 Seedance 2.0 call; code render / screen capture 5 shots → 1 code project (3 parts)

## Next steps

- No VLM ran: if you can see images, review first: `rea-video review <this dir>` → fill `review_answers.json` → `rea-video apply-review <this dir>`
- Remake: `rea-video remake <this dir>` does what can be done automatically and keeps the original elsewhere; `remake/status.md` says per shot what is left. Add incoming clips to `remake/mine.json` and run it again
- Code-rendered shots are best rebuilt in an HTML video framework (such as HyperFrames) from the rhythm and key frames in `video/rhythm.md`; `rea-video code-remake <this dir>` only makes a quick draft for particles / data-visualisation pictures
- AI shots: prompts are in the generation units of `video/remake.md`; for automatic generation run `rea-video remake-plan` + `remake-run --dry-run` (paid: ask the user first)

## Open questions

- The VLM did not run (No VLM; live action / AI / 3D are told apart from pixel statistics only, so confidence is limited. An agent that can see images: run rea-vi…
- Shot #1 (0.0–7.0s): code / template render at only 57% confidence, runner-up cg_3d
- Shot #3 (8.0–9.2s): 3D render at only 46% confidence, runner-up code_render
- Shot #5 (9.7–13.6s): code / template render at only 60% confidence, runner-up cg_3d
- Shot #6 (13.6–15.0s): code / template render at only 40% confidence, runner-up screen_capture
- Shot #7 (15.0–16.8s): 3D render at only 50% confidence, runner-up code_render
- Shot #9 (18.5–20.7s): 3D render at only 48% confidence, runner-up code_render
- Shot #10 (20.7–20.9s): code / template render at only 53% confidence, runner-up cg_3d
- 5 more, see the `flag` lines in `video/timeline.md`

## Map

Read this page first; for detail, open only the file you need. Each line is `path | ~tokens | what is in it · when to read it`; paths are relative to this directory.

```videomd-map
video/timeline.md | 958 | Timeline: one line per shot · what a stretch says, which shots need review, how a shot was made
video/content.md | 87 | Content and structure · what it says, the narrative line, structure, the script
video/cast.md | 49 | Cast, scenes and props · reference images for characters, first-frame prompts
video/sound.md | 548 | Sound · voice, music, sound effects, beats and sources
video/rhythm.md | 518 | Rhythm and key frames · when cuts and transitions happen, shot lengths, the change curve, key frames of each shot
video/look.md | 444 | Camera, lighting and editing · for filmed shots: framing, camera, lighting, kit
video/packaging.md | 1753 | Packaging · subtitles, styled text, stickers, picture-in-picture: timing and style
video/remake.md | 4337 | Remake plan · generation units, shoots, code builds, real material to collect, acting and emotion
video/shots/*.md | 431 | Per-shot detail, tokens per file on average · checking one shot: what is seen, the inference and its basis, prompts, frames
breakdown.json | 68158 | Full raw data · for programs; a model rarely needs it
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
