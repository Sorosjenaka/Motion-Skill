---
videomd: 1
name: media-1796287882218-ed688732
description: 'Made with (inferred): AI-generated video 47%, live action 22%, 3D render 18%, code / template render 14%'
source:
  file: media_1796287882218_ed688732.mp4
  sha256: 3d2a796aa69119eec366121c7dfdea63ec743e3ea5b3b3b710e3a901e178bbbb
  duration: 21.125
  size: 960x720
  fps: 24.0
  aspect: '4:3'
shots: 26
lang: en
made_mix:
  ai_video: 0.4674
  live_action: 0.219
  cg_3d: 0.1775
  code_render: 0.1361
confidence: 0.532
readers:
- tools
open_questions: 22
generator:
  name: rea-video
  version: 0.1.0
---

# media_1796287882218_ed688732.mp4

**Verdict** (inferred): Mixed production: AI-generated video 47% + live action 22% + 3D render 18% + code / template render 14%; overlays: animated sticker / GIF, styled text, text labels, static graphics, subtitles, title (composited in code / an editor); real material used: live footage (own footage or a film / drama clip, confirm by looking) (3.1s), live footage (1.5s); audio: voice + music 114.8BPM (to confirm, leaning stock library music) + 6 sound effects; packaging: styled text ×4, text labels ×172, stickers / GIFs ×1, 3 sound effects land on text / sticker pops
**Made with** (inferred, by duration): AI-generated video 47%, live action 22%, 3D render 18%, code / template render 14%
**Remake**: 6 3D render shots + 13 AI video shots → 7 generation units, 7 Seedance 2.0 calls; live action 6 shots → 2 scenes, 2 camera setups; code render / screen capture 1 shot → 1 code project
**Real material to collect**: 6 shots (22% of the duration), list in `video/remake.md`

## Next steps

- No VLM ran: if you can see images, review first: `rea-video review <this dir>` → fill `review_answers.json` → `rea-video apply-review <this dir>`
- Remake: `rea-video remake <this dir>` does what can be done automatically and keeps the original elsewhere; `remake/status.md` says per shot what is left. Add incoming clips to `remake/mine.json` and run it again
- Code-rendered shots are best rebuilt in an HTML video framework (such as HyperFrames) from the rhythm and key frames in `video/rhythm.md`; `rea-video code-remake <this dir>` only makes a quick draft for particles / data-visualisation pictures
- AI shots: prompts are in the generation units of `video/remake.md`; for automatic generation run `rea-video remake-plan` + `remake-run --dry-run` (paid: ask the user first)

## Open questions

- The VLM did not run (No VLM; live action / AI / 3D are told apart from pixel statistics only, so confidence is limited. An agent that can see images: run rea-vi…
- Shot #1 (0.0–0.8s): 3D render at only 34% confidence, runner-up ai_video
- Shot #2 (0.8–1.4s): AI-generated video at only 35% confidence, runner-up cg_3d
- Shot #3 (1.4–1.6s): AI-generated video at only 45% confidence, runner-up live_action
- Shot #4 (1.6–2.2s): AI-generated video at only 46% confidence, runner-up live_action
- Shot #5 (2.2–2.6s): live action at only 45% confidence, runner-up cg_3d
- Shot #6 (2.6–3.0s): 3D render at only 47% confidence, runner-up code_render
- Shot #8 (3.8–5.3s): AI or live action, to confirm: only a sharpness rhythm, no duplicate frames (re-encodes leave it too) and no AIGC label, needs an image read…
- 14 more, see the `flag` lines in `video/timeline.md`

## Map

Read this page first; for detail, open only the file you need. Each line is `path | ~tokens | what is in it · when to read it`; paths are relative to this directory.

```videomd-map
video/timeline.md | 1516 | Timeline: one line per shot · what a stretch says, which shots need review, how a shot was made
video/content.md | 87 | Content and structure · what it says, the narrative line, structure, the script
video/cast.md | 32 | Cast, scenes and props · reference images for characters, first-frame prompts
video/sound.md | 723 | Sound · voice, music, sound effects, beats and sources
video/rhythm.md | 573 | Rhythm and key frames · when cuts and transitions happen, shot lengths, the change curve, key frames of each shot
video/look.md | 729 | Camera, lighting and editing · for filmed shots: framing, camera, lighting, kit
video/packaging.md | 4272 | Packaging · subtitles, styled text, stickers, picture-in-picture: timing and style
video/remake.md | 3677 | Remake plan · generation units, shoots, code builds, real material to collect, acting and emotion
video/shots/*.md | 428 | Per-shot detail, tokens per file on average · checking one shot: what is seen, the inference and its basis, prompts, frames
breakdown.json | 115775 | Full raw data · for programs; a model rarely needs it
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
