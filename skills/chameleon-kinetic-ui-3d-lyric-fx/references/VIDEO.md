---
videomd: 1
name: media-1796287882181-af7c8b48
description: 'Made with (inferred): code / template render 56%, 3D render 37%, AI-generated video 7%'
source:
  file: media_1796287882181_af7c8b48.mp4
  sha256: 2de080086a57cda96f97968d640f70682a342123e55e3cd8f4c1658761643422
  duration: 23.05
  size: 576x576
  fps: 20.0
  aspect: '1:1'
shots: 18
lang: en
made_mix:
  code_render: 0.5597
  cg_3d: 0.3731
  ai_video: 0.0672
confidence: 0.583
readers:
- tools
open_questions: 14
generator:
  name: rea-video
  version: 0.1.0
---

# media_1796287882181_af7c8b48.mp4

**Verdict** (inferred): Mixed production: code / template render 56% + 3D render 37% + AI-generated video 7%; overlays: styled text, text labels, static graphics, subtitles (composited in code / an editor); audio: voice + music 117.5BPM (to confirm, leaning stock library music); packaging: styled text ×2, text labels ×19
**Made with** (inferred, by duration): code / template render 56%, 3D render 37%, AI-generated video 7%
**Remake**: 7 3D render shots + 2 AI video shots → 1 generation unit, 1 Seedance 2.0 call; code render / screen capture 9 shots → 1 code project (4 parts)

## Next steps

- No VLM ran: if you can see images, review first: `rea-video review <this dir>` → fill `review_answers.json` → `rea-video apply-review <this dir>`
- Remake: `rea-video remake <this dir>` does what can be done automatically and keeps the original elsewhere; `remake/status.md` says per shot what is left. Add incoming clips to `remake/mine.json` and run it again
- Code-rendered shots are best rebuilt in an HTML video framework (such as HyperFrames) from the rhythm and key frames in `video/rhythm.md`; `rea-video code-remake <this dir>` only makes a quick draft for particles / data-visualisation pictures
- AI shots: prompts are in the generation units of `video/remake.md`; for automatic generation run `rea-video remake-plan` + `remake-run --dry-run` (paid: ask the user first)

## Open questions

- The VLM did not run (No VLM; live action / AI / 3D are told apart from pixel statistics only, so confidence is limited. An agent that can see images: run rea-vi…
- Shot #1 (0.0–1.4s): 3D render at only 48% confidence, runner-up code_render
- Shot #2 (1.4–2.4s): 3D render at only 58% confidence, runner-up code_render
- Shot #4 (2.8–4.5s): code / template render at only 47% confidence, runner-up cg_3d
- Shot #5 (4.5–6.2s): 3D render at only 53% confidence, runner-up ai_video
- Shot #7 (7.2–8.7s): 3D render at only 52% confidence, runner-up code_render
- Shot #8 (8.7–10.3s): code / template render at only 47% confidence, runner-up cg_3d
- Shot #9 (10.3–11.2s): AI or live action, to confirm: no 24fps-source duplicate frames and no AIGC / generator label, so the AI call rests on a clean picture wit…
- 6 more, see the `flag` lines in `video/timeline.md`

## Map

Read this page first; for detail, open only the file you need. Each line is `path | ~tokens | what is in it · when to read it`; paths are relative to this directory.

```videomd-map
video/timeline.md | 1082 | Timeline: one line per shot · what a stretch says, which shots need review, how a shot was made
video/content.md | 87 | Content and structure · what it says, the narrative line, structure, the script
video/cast.md | 32 | Cast, scenes and props · reference images for characters, first-frame prompts
video/sound.md | 598 | Sound · voice, music, sound effects, beats and sources
video/rhythm.md | 411 | Rhythm and key frames · when cuts and transitions happen, shot lengths, the change curve, key frames of each shot
video/look.md | 481 | Camera, lighting and editing · for filmed shots: framing, camera, lighting, kit
video/packaging.md | 940 | Packaging · subtitles, styled text, stickers, picture-in-picture: timing and style
video/remake.md | 4935 | Remake plan · generation units, shoots, code builds, real material to collect, acting and emotion
video/shots/*.md | 402 | Per-shot detail, tokens per file on average · checking one shot: what is seen, the inference and its basis, prompts, frames
breakdown.json | 65280 | Full raw data · for programs; a model rarely needs it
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
