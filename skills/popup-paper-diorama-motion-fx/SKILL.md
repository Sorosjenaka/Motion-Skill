---
name: popup-paper-diorama-motion-fx
description: Tabletop 3D/2.5D Pop-Up Paper Diorama & Torn-Paper Map Motion-Graphics Editing System reverse-engineered via rea-video from Nz1WxHnFZk8we02T.mp4 ("Emperor Journals" by Nxrskyz, 1280x720 @ 30fps, 43.05s, 7 seamless paper biomes, 149.8 BPM). Use this skill whenever the user wants to create a tactile miniature board-game / pop-up storybook diorama video (16:9 preview or 9:16 Reels/TikTok/Shorts master, 30fps) featuring continuous lateral tabletop camera glides across jagged torn-paper terrain seams, a continuous torn-paper path/river, 90-degree hinged die-cut cardboard titles and characters, stepped 8-12fps cutout wobble over smooth 30fps camera motion, wooden-peg miniature signboards, tilt-shift depth-of-field, animated strikethrough checklists, confetti bursts, and 100% original Storytold Craft Suite + Remotion CPU-safe rendering (including Style B Diorama adaptations for AGY-Mancing Bang Ipul vs Ucup).
---

# Pop-Up Paper Diorama Motion FX (`30fps` Tabletop Storybook System)

Reverse-engineered via **`rea-video`** + independent frame-by-frame visual & audio stem inspection from `Nz1WxHnFZk8we02T.mp4` (**Emperor Journals** by **Nxrskyz**, `1280×720 @ 30.00fps`, `1,291 frames`, `43.05s`, `48 kHz Stereo`, `149.8 BPM` A minor, `mean_volume -16.7 dB` / `max_volume -0.2 dB`).

> **Core Style DNA**: Zero hard cuts. The entire film plays on **one continuous horizontal tabletop paper-map strip** viewed through an isometric-leaning **~30°–35° high-angle tilt-shift virtual camera**. Scenes never jump-cut; instead, the camera glides smoothly across **jagged vertical torn-paper borders** along a **continuous torn-paper footpath ribbon** linking color-coded paper worlds, punctuated by **90° X-axis pop-up storybook hinges**, **steeped 8–12fps stop-motion character wobble**, **wooden-peg signboards**, and tactile wooden/paper foley hits.

---

## 1. Visual Craft & Measured Color System

### Physical Material Grammar
1. **7 Paper Terrain Biomes**: Never use flat solid hex fills—every zone uses subtle printed stationery paper patterns (ruled notebook lines, diagonal circus stripes, square millimeter grid, textured kraft paper, subtle gold celestial rings, stone courtyard pavers).
2. **Vertical Torn-Paper Biome Seams**: Adjacent biomes overlap slightly (`2–4px` drop shadow cast onto the lower sheet) with realistic jagged deckle-torn paper fibers separating zones cleanly during horizontal whip-pans.
3. **Continuous Foreground Anchor Ribbon**: A `~75–95px`-tall torn-paper path/stream winds horizontally through the lower third across *every* biome (shifting seamlessly from cream leaf-speckled paper `#E8DFC7` to deep indigo `#363255` in night zones) so the viewer never loses spatial orientation during pans.
4. **Die-Cut Cardboard Standees**: Characters, giant section headlines, trees, and castle props share a **uniform `4–7px` warm cream paper margin (`#EFE4C8`)**, crisp kraft-brown beveled thickness edge (`#8B6239`), and soft **35°–45° warm directional contact shadow** projected down-right onto the terrain.
5. **Wooden-Peg Mini Signboards & Easels**: Supporting explainer sentences sit on thin cream/kraft rectangular planks mounted on two vertical brown wooden pegs pinned directly into the tabletop map.
6. **Shallow Tilt-Shift Optical DoF**: Keep only the middle focal plane (`~Y: 28%..72%`) razor-sharp; softly blur upper distant props and foreground lower corners to sell "miniature tabletop scale".

### Verified Measured HEX Tokens (7 Reference Biomes)
| Biome | Time Window | Paper Ground Pattern | Upper / Terrain HEX | Path Ribbon HEX | Dominant Accent / Prop HEX |
|---|---|---|---|---|---|
| **B1 — Opener Intro** | `0.00–6.25s` | Ruled Cream Notebook | `#DDC79A` / `#D8B989` | `#D3B788` (leaf dots) | `#170F1C` navy, `#C93818` crimson |
| **B2 — Secondary Gold** | `6.25–12.75s` | Diagonal Striped Amber | `#CBA555` / `#C17B38` | `#DDC695` | `#C33F18` striped red, `#B37C35` ochre |
| **B3 — Calendar Grid** | `12.75–19.15s` | Square Grid Sage Green | `#C3B884` / `#C9B981` | `#E3D0A8` | `#2D5027` forest green, `#B85823` red-top tabs |
| **B4 — Field Kraft** | `19.15–25.35s` | Warm Apricot Kraft | `#D9B287` / `#D2905C` | `#E2C6A5` | `#BC351C` terracotta red, `#618E75` teal edge |
| **B5 — Night Polarity** | `25.35–31.65s` | Midnight Indigo Celestial | `#2F2D4E` / `#34304F` | `#363255` | `#7A4A1B` / `#B7A698` gold parchment, `#1B449C` / `#5A2796` / `#186F50` pills |
| **B6 — Landmark Plaza** | `31.65–38.05s` | Pastel Blush Paver Tiles | `#DDBFA8` / `#D8B49F` | `#D7B292` | `#B48574` masonry towers, `#C67D2E` gold frame |
| **B7 — Outro Bookend** | `38.05–43.05s` | Ruled Cream Notebook | `#E2CDA2` / `#DEC99A` | `#E2CEA6` | `#22161B` deep ink, `#B65627` warm trim + cream fade-out |

---

## 2. Signature Motion, Lighting & Audio Grammar

1. **90° Storybook Hinge Pop-Up (`rotateX`)**:
   - Titles, wooden-peg boards, pill badges, and the Hero Brand Easel start flat along the ground (`rotateX = -90°` in stage space) and hinge upright into camera view over `9–14 frames` (`0.30–0.47s`) using spring overshoot (`-90° → +12° → -3° → 0°`).
2. **Hybrid Dual-Cadence Animation (`30fps` Camera + `8–12fps` Standees)**:
   - Drive the **virtual camera (`panX`, `zoom`, `panY`) at full `30.0fps`** with smooth cubic-bezier easing (`~0.6s–0.85s` lateral glide across torn seams) so motion stays silky and completely free of `frozen_runs`.
   - Step character standee idle motion (playful `±6°–10°` tilt rocking + vertical hop) on a quantized **3–4 frame cadence (`~7.5–10 fps`)** to evoke hand-moved cardboard stop-motion charm!
3. **Choreographed Reveals & Micro-Effects**:
   - **Confetti Popper Shower**: Trigger ~25–40 small tumbling colored paper rectangles right above hinged headlines (`1.15s`, `7.05s`, `32.55s`, `38.70s`).
   - **Floating Paper Mail/Tokens**: Soft sinusoidal Y-bobbing props above headlines (`19.15–25.0s`).
   - **Sequential Red Strikethroughs**: Animated left-to-right hand-brush strokes crossing off checklist bullets (`26.8–29.5s`).
   - **Cream-Paper Outro Dissolve**: Close by cross-fading smoothly into matching warm paper (`#E5D9BD`) over `~0.65s` rather than cutting to cold black.
4. **Audio & Foley Architecture (`149.8 BPM` Upbeat Acoustic Groove)**:
   - **Music Bed**: Upbeat acoustic guitar strumming, melodic walking bass, crisp handclaps, and warm wordless vocal harmonies (`mean_volume ≈ -16.7 dB` in ref; master to **`-14 LUFS`, `True Peak <= -1.5 dBTP`** in production). No dense narration VO unless the project explicitly calls for dialogue!
   - **Tactile Paper/Wood Foley**: Layer clean wooden *pop/clack* hits synced to the upright apex frame of every `rotateX` hinge pop-up, crisp paper-rustle slides across biome whip-pans, and soft pen-tick strokes on strikethroughs/markers.

Full per-biome tables, timestamps, and concrete math/code recipes live in:
- [references/biome-shot-map.md](references/biome-shot-map.md)
- [references/motion-lighting-and-craft-recipes.md](references/motion-lighting-and-craft-recipes.md)
- `references/rea_forensics/` (`VIDEO.md`, `timeline.md`, `look.md`, `packaging.md`, `rhythm.md`, `sound.md`, `content.md`, `cast.md`)

---

## 3. Adaptation Rules for Original Projects & `AGY-Mancing` (Style B)

**CRITICAL ORIGINALITY GUARDRAIL**:
- Extract **ONLY** structural choreography, camera physics, torn-paper transitions, tactile cardboard shading, and sound-design mechanics.
- **NEVER** copy any mascot (crowned penguin, bear, monkey, fox kid, sprout), logo, UI text, font pairing, castle plaza, or soundtrack from *Emperor Journals*.

### Mapping to `AGY-Mancing` (Bang Ipul vs Ucup — Diorama Papan Permainan)
- **Canvases**: Support both **16:9 `1280×720 @ 30fps`** (fast planning/preview proof) and **9:16 `1080×1920 @ 30fps`** (publish master with **Universal Safe Box** `X: 72..912 px`, `Y: 240..1450 px`).
- **Torn-Paper Biomes for Fishing Story (`EP001–EP007`)**:
  1. **Zone 1 (Dawn Weigh-In / `04.00` Pin)**: Cool indigo-teal pre-dawn notebook paper (`#1E2E42` / `#2A4058`) -> alarm clock pin `04.00` + blurred-digit scale + original Ipul (`olive/navy`) & Ucup (`mustard/brick-red`) cardboard standees.
  2. **Zone 2 (Pond Map & Casting Arc)**: Torn-paper seam onto warm moss-olive grassy bank & textured aqua pond strip (`#749263` -> `#3C6B73`), showing dotted-line casting trajectories, wooden jetty planks, and tiny floating bobber tokens (keeping tackle scale legible on mobile, never cluttered UI).
  3. **Zone 3 (Strike & Pegged Scoreboard)**: Subtle 15° push-in / pan onto rippled pond water + folded fish-in-sling card + elastic 90° hinge pop of clean post-edit scoreboard plaque (`UCUP 1 · IPUL 0`).

---

## 4. CPU-Safe Production Stack & Zero-Defect Gate (Windows)

1. **Textures (`texturecraft-cli.exe`)**: Generate procedural paper fibers, kraft bevel strips, grassy pond banks, and timber jetty maps (`--resolution 1024`, headless CLI only).
2. **Cutouts & Post-Edit Vector Plaques (`vectorcraft-cli.exe`)**: Export high-DPI transparent die-cut borders, wooden-peg signboards, scoreboards, and rig diagrams cleanly without baking AI gibberish into art.
3. **48 kHz Audio & Foley (`soundcraft-cli.exe` + `ffmpeg -threads 4`)**: Build clean acoustic/perkusi original bed + dialogue ducking + peak-aligned hinge clacks (`-14 LUFS`, `<= -1.5 dBTP`).
4. **Compositor & Export**: Render in **Remotion (`30fps`, `Config.setConcurrency(2)`)** or Python/OpenCV + **EffectCraft CPU-only (no `--gpu`)** -> **FilmCraft (`--gpu-rendering off`)**. Never launch GUI desktop binaries.
5. **Pre-Delivery Zero-Defect Hard Gate**:
   - **Checkpoint 1**: Visually proof all die-cut cutouts & textures for zero halos, zero holes, zero cropped props.
   - **Checkpoint 2**: Inspect still previews inside `ShortformSafeZoneQA` (`Y: 240..1450` in `9:16`, center safe crop in `1280×720`) before full render.
   - **Checkpoint 3 & Final**: Run `qc_frame_crosscheck.py --interval 0.25` (`black_frames: []`, `frozen_runs: []`), extract `0.10s–0.15s` tiles (`rea-video tiles`) across every torn-paper whip-pan and hinge pop-up, inspect sheets + watch/listen to final `.mp4` directly via `read_file`.
